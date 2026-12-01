package r2native

// Separate append-only JSONL evidence file on a future approved PVC mount.
// This does not open or modify either existing sink database.
import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"syscall"
)

type journal struct {
	file                      *os.File
	path, run, plan, previous string
	count, bytes              int
	broken                    bool
	sealedHash                string
}

var runPattern = regexp.MustCompile(`^r3-payload-[A-Za-z0-9_-]{1,40}$`)
var hexPattern = regexp.MustCompile(`^[a-f0-9]{64}$`)

func openJournal(dir, run, plan string) (*journal, error) {
	if !runPattern.MatchString(run) || !hexPattern.MatchString(plan) {
		return nil, errors.New("journal_identity")
	}
	if err := os.MkdirAll(dir, 0750); err != nil {
		return nil, errors.New("journal_directory")
	}
	path := filepath.Join(dir, run+".jsonl")
	f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		return nil, errors.New("journal_open")
	}
	// Persist directory entry before reporting readiness. This is local fsync,
	// not a power-loss or underlying storage durability qualification.
	d, err := os.Open(dir)
	if err != nil {
		f.Close()
		return nil, errors.New("journal_directory")
	}
	err = d.Sync()
	d.Close()
	if err != nil {
		f.Close()
		return nil, errors.New("journal_directory_sync")
	}
	return &journal{file: f, path: path, run: run, plan: plan, previous: strings.Repeat("0", 64)}, nil
}
func (j *journal) append(raw string) Result {
	if j == nil || j.broken || j.file == nil || len(raw) > 4096 || j.count >= 20000 || j.bytes+len(raw)+1024 > 64*1024*1024 {
		return bad("evidence")
	}
	var e map[string]interface{}
	if json.Unmarshal([]byte(raw), &e) != nil {
		return bad("evidence")
	}
	allowed := map[string]bool{"id": true, "type": true, "elapsed_ms": true, "topic": true, "partition": true, "offset": true, "value_bytes": true, "checksum": true, "durable": true}
	for k := range e {
		if !allowed[k] {
			return bad("evidence")
		}
	}
	id, valid := e["id"].(string)
	if !valid || !strings.HasPrefix(id, j.run+"/") || len(id) > 256 {
		return bad("evidence")
	}
	topic, valid := e["topic"].(string)
	if !valid || !topicOK(topic) || e["durable"] != true {
		return bad("evidence")
	}
	kind, valid := e["type"].(string)
	if !valid || (kind != "intent" && kind != "ack" && kind != "receipt" && kind != "commit") {
		return bad("evidence")
	}
	if sum, exists := e["checksum"]; exists {
		v, valid := sum.(string)
		if !valid || !hexPattern.MatchString(v) {
			return bad("evidence")
		}
	}
	digest := sha256.Sum256([]byte(raw))
	h := hex.EncodeToString(digest[:])
	line, err := json.Marshal(map[string]interface{}{"sequence": j.count, "run_id": j.run, "plan_sha256": j.plan, "previous_sha256": j.previous, "event_json": raw, "event_sha256": h})
	if err != nil {
		return bad("evidence")
	}
	line = append(line, '\n')
	if len(line) > 8192 || j.bytes+len(line) > 64*1024*1024 {
		j.broken = true
		return bad("evidence")
	}
	var space syscall.Statfs_t
	if syscall.Fstatfs(int(j.file.Fd()), &space) != nil || space.Bsize <= 0 || uint64(space.Bavail)*uint64(space.Bsize) < uint64(67108864+len(line)) {
		j.broken = true
		return bad("evidence")
	}

	if n, err := j.file.Write(line); err != nil || n != len(line) {
		j.broken = true
		return bad("evidence")
	}
	if j.file.Sync() != nil {
		j.broken = true
		return bad("evidence")
	}
	chain := sha256.Sum256(line)
	j.previous = hex.EncodeToString(chain[:])
	j.bytes += len(line)
	j.count++
	return ok(Result{"durable": true, "event_sha256": h, "sequence": j.count - 1})
}
func (j *journal) close() Result {
	if j == nil || j.file == nil || j.broken {
		return bad("evidence")
	}
	if j.file.Sync() != nil {
		j.broken = true
		return bad("evidence")
	}
	if j.file.Close() != nil {
		j.broken = true
		return bad("evidence")
	}
	j.file = nil
	f, err := os.Open(j.path)
	if err != nil {
		return bad("evidence")
	}
	defer f.Close()
	h := sha256.New()
	n, err := io.Copy(h, f)
	if err != nil {
		return bad("evidence")
	}
	j.sealedHash = fmt.Sprintf("%x", h.Sum(nil))
	return ok(Result{"events": j.count, "bytes": n, "sha256": j.sealedHash, "runtime_acceptance": "NOT_ASSESSED"})
}
func (m *Module) OpenEvidence(run, plan string) Result {
	if !m.started || m.Now() >= 270000 || m.journal != nil {
		return bad("evidence")
	}
	j, err := openJournal("/evidence/r3data", run, plan)
	if err != nil {
		return bad("evidence")
	}
	m.journal = j
	return ok(nil)
}
func (m *Module) PersistEvidence(raw string) Result {
	if !m.started || m.Now() >= 300000 {
		return bad("evidence")
	}
	return m.journal.append(raw)
}
func (m *Module) CloseEvidence() Result { return m.journal.close() }
