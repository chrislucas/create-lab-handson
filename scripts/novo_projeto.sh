#!/usr/bin/env bash
# Cria um projeto Android a partir de create-lab-handson/esqueleto, já com pacote e nome do lab.
# Ajuda completa: novo_projeto.sh -h (e scripts/README.md, seção novo_projeto.sh).
set -euo pipefail

ajuda() {
  cat <<'EOF'
novo_projeto.sh: cria um projeto Android a partir de create-lab-handson/esqueleto, com pacote e nome do lab.

Uso:
  novo_projeto.sh <destino> <pacote> <NomeDoApp> ["Nome exibido"]
  novo_projeto.sh -h | --help

Argumentos (só posicionais; não há outras opções):
  destino        pasta a criar; não pode existir com arquivos (o script nunca sobrescreve)
  pacote         minúsculo, sem ponto nem hífen (meulab) → pacote dev.handson.meulab
  NomeDoApp      PascalCase (MeuLab) → MeuLabApp, Theme.MeuLab, rootProject.name "MeuLab"
  Nome exibido   opcional; rótulo do app e textos "Lab Kit" (padrão: o NomeDoApp)

Ambiente:
  O local.properties recebe sdk.dir com o primeiro destes que tiver platforms/:
  $ANDROID_HOME, $ANDROID_SDK_ROOT, ~/Library/Android/sdk, ~/Android/Sdk. Sem nenhum: avisa e não o cria.

Exemplos:
  novo_projeto.sh <tema>/meu-lab meulab MeuLab "Meu Lab"
  ANDROID_HOME=/opt/android-sdk novo_projeto.sh /tmp/teste meulab MeuLab

Saída: 0 criado (mesmo sem SDK, com aviso) · 1 argumento faltando ou inválido, opção desconhecida,
destino com arquivos. -h/--help: 0.
Valide: (cd <destino> && ./gradlew :app:assembleDebug :app:testDebugUnitTest)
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

DEST="$1"
PKG="$2"
NAME="$3"
LABEL="${4:-$NAME}"
KIT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$KIT_DIR/esqueleto"

[[ "$PKG" =~ ^[a-z][a-z0-9]*$ ]] || { echo "pacote deve ser minúsculo, sem pontos (ex.: meulab)"; exit 1; }
[[ "$NAME" =~ ^[A-Z][A-Za-z0-9]*$ ]] || { echo "NomeDoApp deve ser PascalCase (ex.: MeuLab)"; exit 1; }
if [[ -d "$DEST" && -n "$(ls -A "$DEST" 2>/dev/null)" ]]; then
  echo "destino '$DEST' já existe e não está vazio: nada foi feito"; exit 1
fi

mkdir -p "$DEST"
rsync -a --exclude build --exclude .gradle --exclude .idea --exclude .kotlin --exclude local.properties --exclude .DS_Store "$SRC/" "$DEST/"

# Pastas de pacote
for set in main test; do
  base="$DEST/app/src/$set/kotlin/dev/handson"
  [[ -d "$base/labkit" ]] && mv "$base/labkit" "$base/$PKG"
done
mv "$DEST/app/src/main/kotlin/dev/handson/$PKG/LabKitApp.kt" "$DEST/app/src/main/kotlin/dev/handson/$PKG/${NAME}App.kt"

# Textos (só arquivos de texto conhecidos)
find "$DEST" -type f \( -name '*.kt' -o -name '*.kts' -o -name '*.xml' -o -name '*.toml' \) -print0 |
  while IFS= read -r -d '' f; do
    sed -i.bak \
      -e "s/dev\.handson\.labkit/dev.handson.$PKG/g" \
      -e "s/LabKitApp/${NAME}App/g" \
      -e "s/Theme\.LabKit/Theme.$NAME/g" \
      -e "s/rootProject\.name = \"LabKit\"/rootProject.name = \"$NAME\"/" \
      -e "s/Lab Kit/$LABEL/g" \
      "$f"
    rm -f "$f.bak"
  done

# SDK local (o Studio cria sozinho; o terminal precisa dele)
SDK=""
for c in "${ANDROID_HOME:-}" "${ANDROID_SDK_ROOT:-}" "$HOME/Library/Android/sdk" "$HOME/Android/Sdk"; do
  if [[ -n "$c" && -d "$c/platforms" ]]; then SDK="$c"; break; fi
done
if [[ -n "$SDK" ]]; then
  echo "sdk.dir=$SDK" > "$DEST/local.properties"
else
  echo "⚠️  SDK não encontrado: exporte ANDROID_HOME ou crie $DEST/local.properties com sdk.dir=…"
fi
chmod +x "$DEST/gradlew"

if grep -rq 'labkit\|LabKit' "$DEST/app" "$DEST/settings.gradle.kts"; then
  echo "⚠️  restou 'labkit/LabKit' em:"; grep -rl 'labkit\|LabKit' "$DEST/app" "$DEST/settings.gradle.kts"
fi
echo "✅ projeto criado em $DEST (pacote dev.handson.$PKG, app ${NAME}App)"
echo "   troque o ícone padrão pelo logo do lab (PROMPT.md §5) e confira: $KIT_DIR/scripts/conferir_logo.py \"$DEST\""
echo "   valide: (cd \"$DEST\" && ./gradlew :app:assembleDebug :app:testDebugUnitTest)"
