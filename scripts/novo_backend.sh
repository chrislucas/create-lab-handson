#!/usr/bin/env bash
# Cria um projeto backend a partir de create-lab-handson/esqueleto_backend/<stack>, já com o nome do lab.
#
# Uso:
#   create-lab-handson/scripts/novo_backend.sh <destino> <stack> <nome>
#
# Exemplo:
#   create-lab-handson/scripts/novo_backend.sh <tema>/03_projeto_pratico/backend go totplab
#   → módulo Go "handson/totplab", título da API "totplab"
#
# Stacks com esqueleto pronto: as pastas de esqueleto_backend/ (hoje: go).
# Para as outras, o script lista o que existe e aponta backend/STACKS.md (crie o esqueleto
# pelo roteiro da stack e, se ficar bom, acrescente-o em esqueleto_backend/ para os próximos labs).
#
# O destino não pode existir com arquivos (evita sobrescrever trabalho).
set -euo pipefail

if [[ $# -lt 3 ]]; then
  sed -n '2,15p' "$0"; exit 1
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
rsync -a --exclude bin --exclude build --exclude .gradle --exclude node_modules --exclude .venv "$SRC/" "$DEST/"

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
