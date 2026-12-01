package r2native

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestJournalNoOverwriteAndDurableAck(t *testing.T) {
	dir := t.TempDir()
	run := "r3-payload-offline"
	j, e := openJournal(dir, run, strings.Repeat("a", 64))
	if e != nil {
		t.Fatal(e)
	}
	raw := `{"id":"r3-payload-offline/x","type":"intent","topic":"kaas-sbx-a-events","elapsed_ms":0,"value_bytes":1000,"checksum":"` + strings.Repeat("a", 64) + `","durable":true}`
	if j.append(raw)["ok"] != true {
		t.Fatal("append")
	}
	if _, e = openJournal(dir, run, strings.Repeat("a", 64)); e == nil {
		t.Fatal("overwrite")
	}
	if j.close()["events"] != 1 {
		t.Fatal("close")
	}
	if j.append(raw)["ok"] == true {
		t.Fatal("sealed")
	}
	st, _ := os.Stat(filepath.Join(dir, run+".jsonl"))
	if st.Mode().Perm() != 0600 {
		t.Fatal("permissions")
	}
}
func TestJournalRejectsSecretFieldsAndCrossRun(t *testing.T) {
	j, e := openJournal(t.TempDir(), "r3-payload-offline", strings.Repeat("a", 64))
	if e != nil {
		t.Fatal(e)
	}
	defer j.close()
	for _, raw := range []string{`{"id":"other/x"}`, `{"id":"r3-payload-offline/x","type":"intent","topic":"kaas-sbx-a-events","password":"synthetic"}`} {
		if j.append(raw)["ok"] == true {
			t.Fatal("admitted")
		}
	}
	if j.count != 0 {
		t.Fatal("bad event written")
	}
}
func TestJournalWriteFailureLatches(t *testing.T) {
	j, e := openJournal(t.TempDir(), "r3-payload-offline", strings.Repeat("a", 64))
	if e != nil {
		t.Fatal(e)
	}
	j.file.Close()
	raw := `{"id":"r3-payload-offline/x","type":"intent","topic":"kaas-sbx-a-events","durable":true}`
	if j.append(raw)["ok"] == true || !j.broken || j.append(raw)["ok"] == true {
		t.Fatal("failure latch")
	}
}
