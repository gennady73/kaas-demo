package r2native

import (
	"context"
	k "github.com/confluentinc/confluent-kafka-go/v2/kafka"
	"sort"
	"time"
)

type producerAPI interface {
	Produce(*k.Message, chan k.Event) error
}
type batchItem struct {
	index, handle     int
	key, value, topic string
	sender            producerAPI
}
type batchReply struct {
	index  int
	result Result
}

// Delivery waiting is independently bounded; no enqueue return is an ACK.
func deliver(ctx context.Context, item batchItem, wait time.Duration) Result {
	if wait <= 0 || ctx.Err() != nil {
		return failure(context.DeadlineExceeded, "produce")
	}
	ch := make(chan k.Event, 1)
	if err := item.sender.Produce(&k.Message{TopicPartition: k.TopicPartition{Topic: &item.topic, Partition: 0}, Key: []byte(item.key), Value: []byte(item.value)}, ch); err != nil {
		return failure(err, "produce")
	}
	timer := time.NewTimer(wait)
	defer timer.Stop()
	select {
	case event := <-ch:
		msg, valid := event.(*k.Message)
		if !valid || msg.TopicPartition.Error != nil {
			if valid {
				return failure(msg.TopicPartition.Error, "produce")
			}
			return bad("produce")
		}
		if msg.TopicPartition.Topic == nil || *msg.TopicPartition.Topic != item.topic || msg.TopicPartition.Partition != 0 || msg.TopicPartition.Offset < 0 {
			return bad("produce")
		}
		return ok(Result{"topic": item.topic, "partition": int32(0), "offset": int64(msg.TopicPartition.Offset), "value_bytes": len(item.value)})
	case <-ctx.Done():
		return failure(context.DeadlineExceeded, "produce")
	case <-timer.C:
		return failure(context.DeadlineExceeded, "produce")
	}
}

// Each producer is sequential; the four topic producers overlap. SDK handles
// and immutable records are the only worker state; Module maps stay on caller.
func collectBatch(items []batchItem, duration time.Duration, send func(context.Context, batchItem) Result) ([]Result, bool) {
	ctx, cancel := context.WithTimeout(context.Background(), duration)
	defer cancel()
	groups := map[int][]batchItem{}
	for _, item := range items {
		groups[item.handle] = append(groups[item.handle], item)
	}
	replies := make(chan batchReply, len(items))
	for _, group := range groups {
		go func(rows []batchItem) {
			for _, item := range rows {
				if ctx.Err() != nil {
					return
				}
				result := send(ctx, item)
				failed := result["ok"] != true // Transfer ownership after the last worker read.
				replies <- batchReply{item.index, result}
				if failed {
					cancel()
					return
				}
			}
		}(group)
	}
	observed := map[int]Result{}
	complete := true
	for len(observed) < len(items) {
		select {
		case r := <-replies:
			observed[r.index] = r.result
			if r.result["ok"] != true {
				complete = false
			}
		case <-ctx.Done():
			complete = false
			goto finished
		}
	}
finished:
	// Include any already-buffered delivery observations before declaring unknowns.
	for {
		select {
		case r := <-replies:
			observed[r.index] = r.result
		default:
			goto drained
		}
	}
drained:
	results := make([]Result, len(items))
	for _, item := range items {
		result, exists := observed[item.index]
		if !exists {
			result = failure(context.DeadlineExceeded, "produce")
			complete = false
		}
		result["id"] = item.key
		result["index"] = item.index
		results[item.index] = result
		if result["ok"] != true {
			complete = false
		}
	}
	if deadline, exists := ctx.Deadline(); exists && !time.Now().Before(deadline) {
		complete = false
	}
	return results, complete
}

func (m *Module) ProduceBatch(handles []int, keys, values []string) Result {
	if !m.live() || len(handles) != 8 || len(keys) != 8 || len(values) != 8 || m.Now() >= 240000 {
		return bad("produce")
	}
	items := make([]batchItem, 8)
	seen := map[string]bool{}
	bytes := 0
	counts := map[int]int{}
	for i, id := range handles {
		h := m.handles[id]
		if h == nil || h.p == nil || h.quarantined || len(keys[i]) == 0 || len(keys[i]) > 256 || seen[keys[i]] || m.sent[keys[i]] || len(values[i]) < 1000 || len(values[i]) > 2097152 {
			return bad("produce")
		}
		seen[keys[i]] = true
		bytes += len(values[i])
		counts[id]++
		items[i] = batchItem{index: i, handle: id, key: keys[i], value: values[i], topic: h.topic, sender: h.p}
	}
	if bytes > 10000000-m.sentBytes || len(counts) != 4 || len(m.sent)+8 > 5000 {
		return bad("produce")
	}
	for _, count := range counts {
		if count != 2 {
			return bad("produce")
		}
	}
	// Charge every admitted original before launching any worker, never per worker.
	for i := range items {
		m.sent[items[i].key] = true
	}
	m.sentBytes += bytes
	duration := time.Duration(240000-m.Now()) * time.Millisecond
	if duration > 120*time.Second {
		duration = 120 * time.Second
	}
	results, complete := collectBatch(items, duration, func(ctx context.Context, item batchItem) Result {
		remaining := time.Duration(240000-m.Now()) * time.Millisecond
		if remaining > 95*time.Second {
			remaining = 95 * time.Second
		}
		return deliver(ctx, item, remaining)
	})
	if !complete {
		m.faulted = true
		for id := range counts {
			m.handles[id].quarantined = true
		}
	}
	return ok(Result{"complete": complete, "outcomes": results, "admitted_original_value_bytes": bytes, "application_retries": 0})
}

func (m *Module) CloseAll() Result {
	ids := make([]int, 0, len(m.handles))
	for id := range m.handles {
		ids = append(ids, id)
	}
	sort.Ints(ids)
	type closed struct {
		id     int
		result Result
		timed  bool
	}
	results := make(chan closed, len(ids))
	for _, id := range ids {
		h := m.handles[id]
		go func(id int, h *handle) {
			if h.quarantined {
				results <- closed{id, bad("close"), true}
				return
			}
			r, timed := boundedResult(m.waitLimit(295000*time.Millisecond), "close", func() Result {
				if h.p != nil {
					h.p.Close()
				}
				if h.c != nil {
					if err := h.c.Close(); err != nil {
						return failure(err, "close")
					}
				}
				return ok(nil)
			})
			results <- closed{id, r, timed}
		}(id, h)
	}
	all := true
	rows := []Result{}
	for range ids {
		r := <-results
		rows = append(rows, Result{"handle": r.id, "ok": r.result["ok"], "timed_out": r.timed})
		if r.result["ok"] == true {
			delete(m.handles, r.id)
		} else {
			all = false
			m.handles[r.id].quarantined = true
			m.faulted = true
		}
	}
	return ok(Result{"complete": all, "handles": rows})
}

func (m *Module) Positions(handles []int) Result {
	if !m.live() || len(handles) != 4 {
		return bad("consume")
	}
	seen := map[int]bool{}
	for _, id := range handles {
		h := m.handles[id]
		if seen[id] || h == nil || h.c == nil {
			return bad("consume")
		}
		seen[id] = true
	}
	type row struct {
		id     int
		result Result
	}
	ch := make(chan row, 4)
	for _, id := range handles {
		go func(id int) { ch <- row{id, m.positionWithin(id, 6*time.Second)} }(id)
	}
	results := []Result{}
	all := true
	for range handles {
		r := <-ch
		r.result["handle"] = r.id
		results = append(results, r.result)
		if r.result["ok"] != true {
			all = false
		}
	}
	return ok(Result{"complete": all, "positions": results})
}
func (m *Module) ConsumeAny(handles []int) Result {
	if !m.live() || len(handles) != 4 {
		return bad("consume")
	}
	for _, id := range handles {
		h := m.handles[id]
		if h == nil || h.c == nil || h.quarantined {
			return bad("consume")
		}
		r := m.poll(h, 50)
		if r["ok"] != true {
			return r
		}
		if messages, ok := r["messages"].([]Result); ok && len(messages) > 0 {
			r["handle"] = id
			return r
		}
	}
	return ok(Result{"messages": []Result{}})
}
