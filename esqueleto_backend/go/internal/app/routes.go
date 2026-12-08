// Package app monta as rotas e o grafo de dependências (DI manual).
package app

import (
	"log/slog"
	"net/http"

	"handson/labkit/internal/platform/clock"
	"handson/labkit/internal/platform/httpx"
)

type Deps struct {
	Clock  clock.Clock
	Logger *slog.Logger
	Debug  bool // liga as rotas /debug/* (instrumentos)
}

// Routes usa o roteador da biblioteca padrão (Go 1.22+: método e curingas no padrão).
func Routes(d Deps) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		httpx.WriteJSON(w, http.StatusOK, map[string]any{"status": "ok", "time": d.Clock.Now()})
	})

	// Cada passo do GUIA troca um placeholder pelo handler da feature.
	mux.HandleFunc("POST /v1/example", httpx.NotImplemented(1)) // TODO(passo 1)

	var h http.Handler = mux
	h = httpx.Logging(d.Logger)(h)
	h = httpx.Recover(d.Logger)(h)
	h = httpx.RequestID(h)
	return h
}
