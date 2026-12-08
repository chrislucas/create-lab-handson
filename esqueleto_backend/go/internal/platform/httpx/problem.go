// Package httpx concentra o formato de erro (RFC 9457) e utilitários de borda HTTP.
package httpx

import (
	"encoding/json"
	"net/http"
)

// Problem segue a RFC 9457 (application/problem+json).
type Problem struct {
	Type   string `json:"type"`
	Title  string `json:"title"`
	Status int    `json:"status"`
	Detail string `json:"detail,omitempty"`
	Step   int    `json:"passo,omitempty"` // só nos placeholders do esqueleto
}

func WriteProblem(w http.ResponseWriter, p Problem) {
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(p.Status)
	_ = json.NewEncoder(w).Encode(p)
}

func WriteJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}

// NotImplemented é o LabPlaceholder do backend: a rota existe e diz em que passo do GUIA nasce.
func NotImplemented(step int) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		WriteProblem(w, Problem{
			Type:   "about:blank",
			Title:  "Not Implemented",
			Status: http.StatusNotImplemented,
			Detail: "Implemente no GUIA.md e troque esta rota em internal/app/routes.go.",
			Step:   step,
		})
	}
}
