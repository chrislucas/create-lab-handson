// Comando lab: lista e roda os experimentos do laboratório.
//
//	go run ./cmd/lab                          lista os experimentos
//	go run ./cmd/lab <experimento> [opções] [args]
package main

import (
	"os"

	"handson/labkit/internal/experiments"
	"handson/labkit/internal/lab"
)

func main() {
	os.Exit(lab.Main(os.Args[1:], os.Stdout, os.Stderr, experiments.Registry()))
}
