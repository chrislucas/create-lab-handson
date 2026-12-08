.PHONY: run test lint

run:
	DEBUG=1 go run ./cmd/server

# -race: o detector de corridas é parte da definição de "teste verde" nos labs.
test:
	go test -race -count=1 ./...

lint:
	gofmt -l . | (! grep .) && go vet ./...
