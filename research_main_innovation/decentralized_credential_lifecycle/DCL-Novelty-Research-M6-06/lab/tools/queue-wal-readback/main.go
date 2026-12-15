package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"

	"github.com/syndtr/goleveldb/leveldb"
	"github.com/syndtr/goleveldb/leveldb/journal"
)

type operation struct {
	kind  string
	key   []byte
	value []byte
}

type batchOps []operation

func (ops *batchOps) Put(key, value []byte) {
	*ops = append(*ops, operation{"put", key, value})
}

func (ops *batchOps) Delete(key []byte) {
	*ops = append(*ops, operation{"delete", key, nil})
}

type match struct {
	Kind              string
	BatchSequence     uint64
	OperationsInBatch int
	OperationOffset   int
	KeyHex            string
	PayloadSHA256     string
}

func inspect(file string, gitSHA string) error {
	snapshot, err := os.ReadFile(file)
	if err != nil {
		return err
	}
	reader := journal.NewReader(bytes.NewReader(snapshot), nil, true, true)
	qualified := map[string]bool{}
	matches := []match{}
	recordCount := 0
	for {
		record, err := reader.Next()
		if errors.Is(err, io.EOF) {
			break
		}
		if err != nil {
			return err
		}
		body, err := io.ReadAll(record)
		if err != nil {
			return err
		}
		if len(body) < 12 {
			return errors.New("incomplete WriteBatch header")
		}
		sequence := binary.LittleEndian.Uint64(body[:8])
		size := int(binary.LittleEndian.Uint32(body[8:12]))
		var batch leveldb.Batch
		if err := batch.Load(body[12:]); err != nil {
			return err
		}
		if batch.Len() != size {
			return errors.New("WriteBatch record count mismatch")
		}
		recordCount++
		var ops batchOps
		if err := batch.Replay(&ops); err != nil {
			return err
		}
		for i, op := range ops {
			key := string(op.key)
			digest := ""
			switch {
			case op.kind == "put" && bytes.Contains(op.key, []byte("push_update")) &&
				bytes.Contains(op.value, []byte(gitSHA)) && json.Valid(op.value):
				qualified[key] = true
				digest = fmt.Sprintf("%x", sha256.Sum256(op.value))
			case op.kind == "delete" && qualified[key]:
				delete(qualified, key)
			default:
				continue
			}
			matches = append(matches, match{op.kind, sequence, size, i, hex.EncodeToString(op.key), digest})
		}
	}
	encoder := json.NewEncoder(os.Stdout)
	encoder.SetIndent("", "  ")
	return encoder.Encode(map[string]any{
		"records_checked_with_crc": recordCount,
		"snapshot_sha256":          fmt.Sprintf("%x", sha256.Sum256(snapshot)),
		"target_git_sha":           gitSHA,
		"matched_operations":       matches,
		"sync_to_media_verified":   false,
	})
}

func main() {
	if len(os.Args) != 3 {
		fmt.Fprintln(os.Stderr, "usage: queue-wal-readback SNAPSHOT TARGET_GIT_SHA")
		os.Exit(2)
	}
	if _, err := hex.DecodeString(os.Args[2]); len(os.Args[2]) != 40 || err != nil {
		fmt.Fprintln(os.Stderr, "expected a Git SHA-1")
		os.Exit(2)
	}
	if err := inspect(os.Args[1], os.Args[2]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
