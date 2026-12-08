package app

import (
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"handson/labkit/internal/platform/clock"
)

func newServer(t *testing.T) *httptest.Server {
	t.Helper()
	deps := Deps{
		Clock:  clock.NewManual(time.Date(2026, 12, 8, 12, 0, 0, 0, time.UTC)),
		Logger: slog.New(slog.NewTextHandler(io.Discard, nil)),
	}
	srv := httptest.NewServer(Routes(deps))
	t.Cleanup(srv.Close)
	return srv
}

func TestHealthz(t *testing.T) {
	srv := newServer(t)
	res, err := http.Get(srv.URL + "/healthz")
	if err != nil {
		t.Fatal(err)
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusOK {
		t.Fatalf("status = %d, want 200", res.StatusCode)
	}
	if res.Header.Get("X-Request-ID") == "" {
		t.Fatal("X-Request-ID ausente")
	}
	var body struct {
		Status string    `json:"status"`
		Time   time.Time `json:"time"`
	}
	if err := json.NewDecoder(res.Body).Decode(&body); err != nil {
		t.Fatal(err)
	}
	if body.Status != "ok" || !body.Time.Equal(time.Date(2026, 12, 8, 12, 0, 0, 0, time.UTC)) {
		t.Fatalf("body = %+v (o relógio injetado deveria aparecer)", body)
	}
}

func TestPlaceholderSaysWhichStep(t *testing.T) {
	srv := newServer(t)
	res, err := http.Post(srv.URL+"/v1/example", "application/json", nil)
	if err != nil {
		t.Fatal(err)
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusNotImplemented {
		t.Fatalf("status = %d, want 501", res.StatusCode)
	}
	if ct := res.Header.Get("Content-Type"); ct != "application/problem+json" {
		t.Fatalf("content-type = %q", ct)
	}
	var p struct {
		Step int `json:"passo"`
	}
	_ = json.NewDecoder(res.Body).Decode(&p)
	if p.Step != 1 {
		t.Fatalf("passo = %d, want 1", p.Step)
	}
}
