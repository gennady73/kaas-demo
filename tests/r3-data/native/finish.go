package r2native

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"math"
	"os"
	"path/filepath"
)

// Completion is a separate metadata-only durable receipt; it cannot attest
// external final offsets, Kubernetes termination or independent export custody.
func writeCompletion(j *journal, raw string) Result {
	if j == nil || j.file != nil || j.broken || len(raw) > 16384 {
		return bad("finish")
	}
	var value map[string]interface{}
	if json.Unmarshal([]byte(raw), &value) != nil {
		return bad("finish")
	}
	allowed := map[string]bool{"schema": true, "run_id": true, "plan_sha256": true, "binary_sha256": true, "source_manifest_sha256": true, "driver": true, "close_complete": true, "journal_seal": true, "elapsed_ms": true, "runtime_acceptance": true}
	for key := range value {
		if !allowed[key] {
			return bad("finish")
		}
	}
	if len(value) != len(allowed) {
		return bad("finish")
	}
	if value["schema"] != "r3-payload-completion/v1" || value["run_id"] != j.run || value["plan_sha256"] != j.plan || value["runtime_acceptance"] != "REQUIRES_EXTERNAL_AUDIT" {
		return bad("finish")
	}
	for _, key := range []string{"binary_sha256", "source_manifest_sha256"} {
		s, valid := value[key].(string)
		if !valid || !hexPattern.MatchString(s) {
			return bad("finish")
		}
	}
	integer := func(v interface{}, maximum float64) bool {
		n, valid := v.(float64)
		return valid && n >= 0 && n <= maximum && math.Trunc(n) == n
	}
	if !integer(value["elapsed_ms"], 295000) {
		return bad("finish")
	}
	if _, valid := value["close_complete"].(bool); !valid {
		return bad("finish")
	}
	driver, valid := value["driver"].(map[string]interface{})
	if !valid || len(driver) != 7 || (driver["status"] != "DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT" && driver["status"] != "INCOMPLETE_STOPPED_NO_RETRY") {
		return bad("finish")
	}
	for _, key := range []string{"attempted", "acknowledged", "received", "committed"} {
		if !integer(driver[key], 8) {
			return bad("finish")
		}
		if driver["status"] == "DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT" && driver[key] != float64(8) {
			return bad("finish")
		}
	}
	if driver["expected_records"] != float64(8) || driver["expected_value_bytes"] != float64(8392608) {
		return bad("finish")
	}
	seal, valid := value["journal_seal"].(map[string]interface{})
	if !valid || len(seal) != 3 || !integer(seal["events"], 20000) || !integer(seal["bytes"], 67108864) {
		return bad("finish")
	}
	hash, valid := seal["sha256"].(string)
	if !valid || !hexPattern.MatchString(hash) {
		return bad("finish")
	}
	if seal["events"] != float64(j.count) || seal["bytes"] != float64(j.bytes) || hash != j.sealedHash {
		return bad("finish")
	}
	if driver["status"] == "DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT" && j.count != 32 {
		return bad("finish")
	}
	path := filepath.Join(filepath.Dir(j.path), j.run+".completion.json")
	f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		return bad("finish")
	}
	if n, err := f.Write([]byte(raw)); err != nil || n != len(raw) {
		f.Close()
		return bad("finish")
	}
	if f.Sync() != nil {
		f.Close()
		return bad("finish")
	}
	if f.Close() != nil {
		return bad("finish")
	}
	d, err := os.Open(filepath.Dir(path))
	if err != nil {
		return bad("finish")
	}
	err = d.Sync()
	d.Close()
	if err != nil {
		return bad("finish")
	}
	sum := sha256.Sum256([]byte(raw))
	return ok(Result{"bytes": len(raw), "sha256": hex.EncodeToString(sum[:]), "durable": true})
}
func (m *Module) FinishRun(raw string) Result {
	if !m.started || m.Now() >= 295000 {
		return bad("finish")
	}
	return writeCompletion(m.journal, raw)
}
