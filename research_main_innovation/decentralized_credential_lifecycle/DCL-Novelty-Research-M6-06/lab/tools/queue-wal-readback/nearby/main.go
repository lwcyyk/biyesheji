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
	"strconv"

	"github.com/syndtr/goleveldb/leveldb"
	"github.com/syndtr/goleveldb/leveldb/journal"
)

type operation struct {
	Operation           string
	KeyHex              string
	QueueKeyPrefix      string
	ValueSHA256         string
	ValueRepositoryID   *int
	ValueQueuePosition  *int64
	ItemQueuePosition   *int64
	ValueContainsCommit bool
}

type observation struct {
	BatchSequence uint64
	Operations    []operation
}

type batchObserver struct {
	ops    []operation
	target []byte
}

func (b *batchObserver) appendOp(kind string, key, value []byte) {
	prefix, suffix, separated := bytes.Cut(key, []byte("-"))
	name := string(prefix)
	for _, ch := range name {
		if ch != '_' && (ch < 'a' || ch > 'z') {
			name = ""
			break
		}
	}
	op := operation{Operation: kind, QueueKeyPrefix: name, KeyHex: hex.EncodeToString(key)}
	if separated && len(suffix) == 8 {
		if position, used := binary.Varint(suffix); used > 0 && position > 0 &&
			bytes.Equal(suffix[used:], make([]byte, 8-used)) {
			op.ItemQueuePosition = &position
		}
	}
	if kind == "put" {
		op.ValueSHA256 = fmt.Sprintf("%x", sha256.Sum256(value))
		if id, err := strconv.Atoi(string(value)); err == nil && id > 0 {
			op.ValueRepositoryID = &id
		}
		if bytes.HasSuffix(key, []byte("-high")) || bytes.HasSuffix(key, []byte("-low")) {
			if position, used := binary.Varint(value); len(value) == 8 && used > 0 && position >= 0 {
				op.ValueQueuePosition = &position
			}
		}
		if name == "repo_license_updater_queue" {
			var item struct{ RepoID int }
			if json.Unmarshal(value, &item) == nil && item.RepoID > 0 {
				op.ValueRepositoryID = &item.RepoID
			}
		}
		op.ValueContainsCommit = json.Valid(value) && bytes.Contains(value, b.target)
	}
	b.ops = append(b.ops, op)
}

func (b *batchObserver) Put(key, value []byte) { b.appendOp("put", key, value) }
func (b *batchObserver) Delete(key []byte)     { b.appendOp("delete", key, nil) }

func inspect(snapshot []byte, commit string, low, high uint64) error {
	reader := journal.NewReader(bytes.NewReader(snapshot), nil, true, true)
	result := []observation{}
	total := 0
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
			return errors.New("truncated batch header")
		}
		sequence := binary.LittleEndian.Uint64(body[:8])
		count := int(binary.LittleEndian.Uint32(body[8:12]))
		var batch leveldb.Batch
		if err := batch.Load(body[12:]); err != nil {
			return err
		}
		if batch.Len() != count {
			return errors.New("invalid batch operation count")
		}
		total++
		if sequence < low || sequence > high {
			continue
		}
		trace := batchObserver{target: []byte(commit)}
		if err := batch.Replay(&trace); err != nil {
			return err
		}
		result = append(result, observation{sequence, trace.ops})
	}
	encoder := json.NewEncoder(os.Stdout)
	encoder.SetIndent("", "  ")
	return encoder.Encode(map[string]any{
		"records_checked_with_crc": total,
		"snapshot_sha256":          fmt.Sprintf("%x", sha256.Sum256(snapshot)),
		"sequence_window":          []uint64{low, high},
		"observed_batches":         result,
	})
}

func main() {
	if len(os.Args) != 5 {
		fmt.Fprintln(os.Stderr, "usage: nearby SNAPSHOT TARGET_GIT_SHA FIRST_BATCH_SEQUENCE LAST_BATCH_SEQUENCE")
		os.Exit(2)
	}
	low, lowErr := strconv.ParseUint(os.Args[3], 10, 64)
	high, highErr := strconv.ParseUint(os.Args[4], 10, 64)
	if _, err := hex.DecodeString(os.Args[2]); len(os.Args[2]) != 40 || err != nil ||
		lowErr != nil || highErr != nil || low > high {
		fmt.Fprintln(os.Stderr, "invalid Git SHA or sequence bounds")
		os.Exit(2)
	}
	snapshot, err := os.ReadFile(os.Args[1])
	if err == nil {
		err = inspect(snapshot, os.Args[2], low, high)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
