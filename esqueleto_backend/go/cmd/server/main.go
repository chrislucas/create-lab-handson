// Ponto de entrada: lê a configuração, monta as dependências à mão e sobe o servidor.
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"handson/labkit/internal/app"
	"handson/labkit/internal/platform/clock"
)

func main() {
	logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))
	addr := envOr("ADDR", "127.0.0.1:8080") // 0.0.0.0:8080 para o emulador alcançar via 10.0.2.2
	debug := os.Getenv("DEBUG") == "1"

	deps := app.Deps{Clock: clock.System{}, Logger: logger, Debug: debug}
	srv := &http.Server{
		Addr:              addr,
		Handler:           app.Routes(deps),
		ReadHeaderTimeout: 5 * time.Second,
	}

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	go func() {
		logger.Info("server started", "addr", addr, "debug", debug)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			logger.Error("server failed", "err", err)
			os.Exit(1)
		}
	}()
	<-ctx.Done()
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	_ = srv.Shutdown(shutdownCtx)
	logger.Info("server stopped")
}

func envOr(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
