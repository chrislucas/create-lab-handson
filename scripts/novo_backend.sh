#!/usr/bin/env bash
# Cria um projeto backend a partir de create-lab-handson/esqueleto_backend/<stack>, já com o nome do lab.
# Ajuda completa: novo_backend.sh -h (e scripts/README.md, seção novo_backend.sh).
set -euo pipefail

ajuda() {
  cat <<'EOF'
novo_backend.sh: cria um projeto backend a partir de create-lab-handson/esqueleto_backend/<stack>.

Uso:
  novo_backend.sh <destino> <stack> <nome>
  novo_backend.sh -h | --help

Argumentos (só posicionais; não há outras opções):
  destino   pasta a criar; não pode existir com arquivos (o script nunca sobrescreve)
  stack     uma pasta de esqueleto_backend/ (hoje: go). Outra: lista as disponíveis e aponta backend/STACKS.md
  nome      minúsculo, sem ponto nem hífen (totplab) → Go: módulo handson/totplab, título "totplab API"

Exemplos:
  novo_backend.sh <tema>/03_projeto_pratico go totplab              lab só de backend
  novo_backend.sh <tema>/03_projeto_pratico/backend go xlab         lado servidor de um lab mobile+backend

Saída: 0 criado · 1 argumento faltando ou inválido, opção desconhecida, stack sem esqueleto,
destino com arquivos. -h/--help: 0.
Valide (Go): (cd <destino> && gofmt -l . && go vet ./... && go test -race ./...)
EOF
}

# -h/--help em qualquer posição mostra a ajuda; outra opção com "-" é erro (os argumentos são só posicionais).
for arg in "$@"; do
  case "$arg" in
    -h|--help) ajuda; exit 0 ;;
    -*) echo "opção desconhecida: $arg (este script só aceita -h/--help; veja $(basename "$0") -h)" >&2; exit 1 ;;
  esac
done
if [[ $# -lt 3 ]]; then
  ajuda; exit 1
fi

DEST="$1"; STACK="$2"; NAME="$3"
KIT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$KIT_DIR/esqueleto_backend/$STACK"

[[ "$NAME" =~ ^[a-z][a-z0-9]*$ ]] || { echo "nome deve ser minúsculo, sem pontos nem hífens (ex.: totplab)"; exit 1; }
if [[ ! -d "$SRC" ]]; then
  echo "não há esqueleto pronto para '$STACK'. Disponíveis: $(ls "$KIT_DIR/esqueleto_backend" | tr '\n' ' ')"
  echo "siga o roteiro da stack em $KIT_DIR/backend/STACKS.md"
  exit 1
fi
if [[ -d "$DEST" && -n "$(ls -A "$DEST" 2>/dev/null)" ]]; then
  echo "destino '$DEST' já existe e não está vazio: nada foi feito"; exit 1
fi

mkdir -p "$DEST"
rsync -a --exclude bin --exclude build --exclude .gradle --exclude node_modules --exclude .venv --exclude .DS_Store "$SRC/" "$DEST/"

case "$STACK" in
  go)
    find "$DEST" -type f \( -name '*.go' -o -name 'go.mod' -o -name '*.yaml' -o -name '*.http' -o -name 'Makefile' \) -print0 |
      while IFS= read -r -d '' f; do
        sed -i.bak -e "s#handson/labkit#handson/$NAME#g" -e "s/Lab Kit API/$NAME API/g" "$f"; rm -f "$f.bak"
      done
    echo "✅ backend Go criado em $DEST (módulo handson/$NAME)"
    echo "   valide: (cd \"$DEST\" && gofmt -l . && go vet ./... && go test -race ./...)"
    ;;
  *)
    echo "✅ copiado de $SRC; renomeie o projeto conforme backend/STACKS.md"
    ;;
esac

if grep -rqi 'labkit' "$DEST"; then
  echo "⚠️  restou 'labkit' em:"; grep -rli 'labkit' "$DEST"
fi
