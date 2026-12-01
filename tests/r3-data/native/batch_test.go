package r2native

import (
	"context"
	k "github.com/confluentinc/confluent-kafka-go/v2/kafka"
	"sync/atomic"
	"testing"
	"time"
)

type fakeProducer struct {
	called int
	bad    bool
	lost   bool
}

func (f *fakeProducer) Produce(msg *k.Message, ch chan k.Event) error {
	f.called++
	if !f.lost {
		reply := *msg
		reply.TopicPartition.Offset = 42
		if f.bad {
			reply.TopicPartition.Topic = nil
		}
		ch <- &reply
	}
	return nil
}
func TestBatchDeliveryReportOnly(t *testing.T) {
	p := &fakeProducer{}
	item := batchItem{topic: "kaas-sbx-a-events", key: "k", value: "v", sender: p}
	if deliver(context.Background(), item, time.Second)["offset"] != int64(42) || p.called != 1 {
		t.Fatal("delivery")
	}
	p.bad = true
	if deliver(context.Background(), item, time.Second)["ok"] == true {
		t.Fatal("wrong delivery binding")
	}
	p.bad = false
	p.lost = true
	if deliver(context.Background(), item, time.Millisecond)["ok"] == true {
		t.Fatal("enqueue is not ACK")
	}
}
func TestBatchSharedCollectionWithoutWorkersMapWrites(t *testing.T) {
	items := []batchItem{}
	for i := 0; i < 8; i++ {
		items = append(items, batchItem{index: i, handle: i % 4, key: string(rune('a' + i))})
	}
	var active, peak atomic.Int32
	rows, ok := collectBatch(items, time.Second, func(ctx context.Context, item batchItem) Result {
		n := active.Add(1)
		for {
			p := peak.Load()
			if n <= p || peak.CompareAndSwap(p, n) {
				break
			}
		}
		time.Sleep(5 * time.Millisecond)
		active.Add(-1)
		return Result{"ok": true, "offset": item.index}
	})
	if !ok || len(rows) != 8 || peak.Load() < 2 {
		t.Fatal("not concurrent/complete")
	}
	for i, r := range rows {
		if r["index"] != i {
			t.Fatal("identity")
		}
	}
}
func TestBatchTimeoutCannotReportComplete(t *testing.T) {
	items := []batchItem{{index: 0, handle: 1, key: "a"}, {index: 1, handle: 1, key: "b"}}
	rows, ok := collectBatch(items, time.Millisecond, func(ctx context.Context, item batchItem) Result { <-ctx.Done(); return Result{"ok": false} })
	if ok || len(rows) != 2 || rows[1]["ok"] == true {
		t.Fatal("uncertain outcome lost")
	}
}
