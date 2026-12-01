package r2native

import (
	"encoding/json"
	"strings"
	"testing"
)

func completionFixture(j *journal) map[string]interface{} {
	return map[string]interface{}{
		"schema": "r3-payload-completion/v1", "run_id": j.run, "plan_sha256": j.plan, "binary_sha256": strings.Repeat("a", 64), "source_manifest_sha256": strings.Repeat("b", 64),
		"driver": map[string]interface{}{"status": "INCOMPLETE_STOPPED_NO_RETRY", "attempted": 0, "acknowledged": 0, "received": 0, "committed": 0, "expected_records": 8, "expected_value_bytes": 8392608}, "close_complete": true, "elapsed_ms": 1,
		"journal_seal": map[string]interface{}{"events": j.count, "bytes": j.bytes, "sha256": j.sealedHash}, "runtime_acceptance": "REQUIRES_EXTERNAL_AUDIT"}
}
func TestCompletionRequiresSealedJournalAndCannotOverwrite(t *testing.T) {
	run := "r3-payload-finish"
	plan := strings.Repeat("a", 64)
	j, e := openJournal(t.TempDir(), run, plan)
	if e != nil {
		t.Fatal(e)
	}
	raw, _ := json.Marshal(completionFixture(j))
	if writeCompletion(j, string(raw))["ok"] == true {
		t.Fatal("unsealed")
	}
	if j.close()["ok"] != true {
		t.Fatal("seal")
	}
	raw, _ = json.Marshal(completionFixture(j))
	if writeCompletion(j, string(raw))["durable"] != true {
		t.Fatal("completion")
	}
	if writeCompletion(j, string(raw))["ok"] == true {
		t.Fatal("overwrite")
	}
}
func TestCompletionSecretAndBooleanOrSealMismatchRejected(t *testing.T) {
	for _, mutate := range []func(map[string]interface{}){
		func(v map[string]interface{}) { v["password"] = "synthetic" },
		func(v map[string]interface{}) { v["driver"].(map[string]interface{})["received"] = true },
		func(v map[string]interface{}) { v["driver"].(map[string]interface{})["credential"] = "synthetic" },
		func(v map[string]interface{}) {
			v["journal_seal"].(map[string]interface{})["sha256"] = strings.Repeat("e", 64)
		},
		func(v map[string]interface{}) {
			v["driver"].(map[string]interface{})["status"] = "DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT"
		},
	} {
		j, _ := openJournal(t.TempDir(), "r3-payload-finish", strings.Repeat("a", 64))
		j.close()
		v := completionFixture(j)
		mutate(v)
		raw, _ := json.Marshal(v)
		if writeCompletion(j, string(raw))["ok"] == true {
			t.Fatal("invalid completion admitted")
		}
	}
}

func TestCompleteReceiptRequiresAllThirtyTwoDurableEvents(t *testing.T) {
	j, _ := openJournal(t.TempDir(), "r3-payload-finish", strings.Repeat("a", 64))
	for i := 0; i < 32; i++ {
		raw, _ := json.Marshal(map[string]interface{}{"id": j.run + "/record", "topic": "kaas-sbx-a-events", "type": []string{"intent", "ack", "receipt", "commit"}[i%4], "durable": true})
		if j.append(string(raw))["ok"] != true {
			t.Fatal("append")
		}
	}
	j.close()
	v := completionFixture(j)
	driver := v["driver"].(map[string]interface{})
	driver["status"] = "DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT"
	for _, k := range []string{"attempted", "acknowledged", "received", "committed"} {
		driver[k] = 8
	}
	raw, _ := json.Marshal(v)
	if writeCompletion(j, string(raw))["ok"] != true {
		t.Fatal("full completion")
	}
}
