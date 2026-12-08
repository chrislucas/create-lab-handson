#!/usr/bin/env bash
# Cria um projeto Android a partir de create-lab-handson/esqueleto, já com pacote e nome do lab.
#
# Uso:
#   create-lab-handson/scripts/novo_projeto.sh <destino> <pacote> <NomeDoApp> ["Nome exibido"]
#
# Exemplo:
#   create-lab-handson/scripts/novo_projeto.sh <tema>/03_projeto_pratico meulab MeuLab "Meu Lab"
#   → pacote dev.handson.meulab, Application MeuLabApp, tema Theme.MeuLab, rótulo "Meu Lab"
#
# SDK: usa $ANDROID_HOME, $ANDROID_SDK_ROOT ou o caminho padrão do Android Studio (se tiver platforms/).
#
# O destino não pode existir com arquivos (evita sobrescrever trabalho). Use um diretório
# temporário como destino para a cópia de VALIDAÇÃO (solução completa) e a pasta do tema para o esqueleto.
set -euo pipefail

if [[ $# -lt 3 ]]; then
  sed -n '2,12p' "$0"; exit 1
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
rsync -a --exclude build --exclude .gradle --exclude .idea --exclude .kotlin --exclude local.properties "$SRC/" "$DEST/"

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
echo "   valide: (cd \"$DEST\" && ./gradlew :app:assembleDebug :app:testDebugUnitTest)"
