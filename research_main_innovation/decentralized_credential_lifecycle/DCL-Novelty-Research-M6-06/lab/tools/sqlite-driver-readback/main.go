package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"

	_ "github.com/mattn/go-sqlite3"
)

type readback struct {
	DSN           string
	Synchronous   int
	JournalMode   string
	SQLiteVersion string
}

func settings(dsn string) (readback, error) {
	db, err := sql.Open("sqlite3", dsn)
	if err != nil {
		return readback{}, err
	}
	defer db.Close()
	db.SetMaxOpenConns(1)
	result := readback{DSN: dsn}
	for _, check := range []struct {
		query string
		dest  any
	}{
		{"PRAGMA synchronous", &result.Synchronous},
		{"PRAGMA journal_mode", &result.JournalMode},
		{"SELECT sqlite_version()", &result.SQLiteVersion},
	} {
		if err = db.QueryRow(check.query).Scan(check.dest); err != nil {
			return result, err
		}
	}
	return result, nil
}

func run() error {
	parent, err := filepath.Abs("../../private/durability-sources")
	if err != nil {
		return err
	}
	cwd, err := os.MkdirTemp(parent, "m606-sqlite-driver-")
	if err != nil {
		return err
	}
	defer func() {
		for _, name := range []string{"default.db", "full.db"} {
			_ = os.Remove(filepath.Join(cwd, name))
		}
		_ = os.Remove(cwd)
	}()
	opts := "?cache=shared&mode=rwc&_busy_timeout=500&_txlock=immediate"
	rows := map[string]readback{}
	for _, profile := range []struct{ label, file, extra string }{
		{"gitea_style_default", "default.db", ""},
		{"explicit_full", "full.db", "&_synchronous=FULL"},
	} {
		suffix := opts + profile.extra
		query := "file:" + filepath.ToSlash(filepath.Join(cwd, profile.file)) + suffix
		r, err := settings(query)
		if err != nil {
			return err
		}
		r.DSN = suffix
		rows[profile.label] = r
	}
	base, full := rows["gitea_style_default"], rows["explicit_full"]
	if base.Synchronous != 1 || full.Synchronous != 2 || base.JournalMode != "delete" || base.SQLiteVersion != "3.50.4" {
		return fmt.Errorf("unexpected probe results: %+v", rows)
	}
	encoder := json.NewEncoder(os.Stdout)
	encoder.SetIndent("", "  ")
	return encoder.Encode(rows)
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
