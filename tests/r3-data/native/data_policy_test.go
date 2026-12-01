package r2native

import (
	k "github.com/confluentinc/confluent-kafka-go/v2/kafka"
	"strings"
	"testing"
	"time"
)

func TestValueBoundsAndAggregate(t *testing.T) {
	for _, size := range []int{-1, 0, 999, 2097153} {
		m := Module{}
		if m.reserveOriginal("x", size) {
			t.Fatal(size)
		}
	}
	m := Module{}
	if !m.reserveOriginal("a", 1000) || !m.reserveOriginal("b", 2097152) || m.reserveOriginal("b", 1000) {
		t.Fatal("bounds/duplicate")
	}
	if m.reserveOriginal(strings.Repeat("x", 257), 1000) {
		t.Fatal("key")
	}
	m = Module{}
	for i := 0; i < 4; i++ {
		if !m.reserveOriginal(string(rune('a'+i)), 2097152) {
			t.Fatal("budget")
		}
	}
	if m.reserveOriginal("overflow", 2097152) || m.sentBytes != 8388608 {
		t.Fatal("aggregate")
	}
}
func TestBoundedCandidateConfig(t *testing.T) {
	c := producerConfig(k.ConfigMap{})
	if c["message.timeout.ms"] != 90000 || c["message.max.bytes"] != 3145728 || c["acks"] != "all" || c["message.send.max.retries"] != 0 {
		t.Fatal("config")
	}
}
func TestThrottleRedactionAndNoMissingAsZero(t *testing.T) {
	m := Module{born: time.Now()}
	h := &handle{}
	m.captureStats(h, `{"ts":1000000,"time":1796120000,"brokers":{"private-host-with-secret":{"nodeid":1,"throttle":{"avg":12,"max":20,"cnt":2}}}}`)
	if len(h.throttle) != 1 || h.throttle[0]["broker_id"] != 1 || len(h.throttle[0]) != 7 {
		t.Fatal("allowlist")
	}
	h.throttle = nil
	m.captureStats(h, `{"ts":1000000,"time":1796120000,"brokers":{"b":{"nodeid":1}}}`)
	if len(h.throttle) != 0 {
		t.Fatal("missing is not zero")
	}
	m.captureStats(h, `{"ts":1000000,"time":1796120000,"brokers":{"b":{"throttle":{"avg":2,"max":3,"cnt":1}}}}`)
	if len(h.throttle) != 0 {
		t.Fatal("missing broker identity")
	}
	m.captureStats(h, `invalid`)
	if len(h.throttle) != 0 {
		t.Fatal("invalid")
	}
}

func TestThrottleStaysBoundToOriginatingHandle(t *testing.T) {
	m := Module{born: time.Now()}
	a, b := &handle{}, &handle{}
	m.captureStats(a, `{"ts":1000000,"time":1796120000,"brokers":{"b":{"nodeid":1,"throttle":{"avg":2,"max":3,"cnt":1}}}}`)
	if len(a.throttle) != 1 || len(b.throttle) != 0 {
		t.Fatal("cross-client throttle attribution")
	}
	m.captureStats(b, `{"brokers":{"b":{"nodeid":1,"throttle":{"avg":2,"max":3,"cnt":1}}}}`)
	if len(b.throttle) != 0 {
		t.Fatal("missing SDK timestamp is not attributable")
	}
}
