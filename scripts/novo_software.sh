#!/usr/bin/env bash
# Cria um projeto de laboratório de software a partir de create-lab-handson/esqueleto_software/<linguagem>.
# Ajuda completa: novo_software.sh -h (e scripts/README.md, seção novo_software.sh).
set -euo pipefail

ajuda() {
  cat <<'EOF'
novo_software.sh: cria um lab de software (algoritmos, estruturas de dados, sistemas…) a partir de
create-lab-handson/esqueleto_software/<linguagem>, já com o nome do lab e o juiz local em problemas/.

Uso:
  novo_software.sh <destino> <linguagem> <nome> ["Nome exibido"]
  novo_software.sh -h | --help

Argumentos (só posicionais; não há outras opções):
  destino        pasta a criar; não pode existir com arquivos (o script nunca sobrescreve)
  linguagem      uma pasta de esqueleto_software/:
                   go      módulo Go handson/<nome>
                   java    pacote dev.handson.<nome>, Gradle
                   kotlin  pacote dev.handson.<nome>, Gradle (JVM)
                   rust    crate <nome>, binário lab
                   kmp     Kotlin Multiplatform: o lab em commonMain, testado em JVM, Android, iOS e Wasm
                   c       C17, Makefile, testes com fork por caso, ASan/TSan e contêiner Linux (make linux)
                   cmp     kmp + tela Compose Multiplatform e apps Android, Desktop, Web e iOS
                 outra: lista as disponíveis e aponta software/LINGUAGENS.md
  nome           minúsculo, sem ponto nem hífen (dlxlab)
  Nome exibido   opcional; título da CLI e dos apps ("DLX Lab"). Projeto Gradle e app iOS: ele sem espaços
                 nem símbolos (DLXLab) se começar com maiúscula; senão o nome com inicial maiúscula (Dlxlab)

Ambiente (kmp e cmp):
  O local.properties recebe sdk.dir com o primeiro destes que tiver platforms/:
  $ANDROID_HOME, $ANDROID_SDK_ROOT, ~/Library/Android/sdk, ~/Android/Sdk. Sem nenhum: avisa.

Exemplos:
  novo_software.sh <tema>/03_projeto_pratico kotlin dlxlab "DLX Lab"
  novo_software.sh /tmp/x go dlxlab
  novo_software.sh /tmp/x cmp dlxlab "DLX Lab"     → app iOS DLXLab, bundle id dev.handson.dlxlab.DLXLab

Saída: 0 criado · 1 argumento faltando ou inválido, opção desconhecida, linguagem sem esqueleto,
destino com arquivos. -h/--help: 0.
Valide: make lint test (C, Go, Rust) · ./gradlew test (Java, Kotlin) · make test e make test-all (KMP, CMP)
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

DEST="$1"; LANG_ID="$2"; NAME="$3"
KIT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$KIT_DIR/esqueleto_software/$LANG_ID"
DISPLAY="${4:-}"
# Nome do projeto Gradle: o nome exibido sem espaços ("DLX Lab" → DLXLab); sem ele, o nome com inicial maiúscula.
PASCAL="$(printf '%s' "$DISPLAY" | tr -cd '[:alnum:]')"
[[ "$PASCAL" =~ ^[A-Z] ]] || PASCAL="$(printf '%s' "$NAME" | awk '{ print toupper(substr($0,1,1)) substr($0,2) }')"
DISPLAY="${DISPLAY:-$PASCAL}"

[[ "$NAME" =~ ^[a-z][a-z0-9]*$ ]] || { echo "nome deve ser minúsculo, sem pontos nem hífens (ex.: dlxlab)"; exit 1; }
if [[ ! -d "$SRC" ]]; then
  echo "não há esqueleto pronto para '$LANG_ID'. Disponíveis: $(ls "$KIT_DIR/esqueleto_software" | tr '\n' ' ')"
  echo "siga o roteiro da linguagem em $KIT_DIR/software/LINGUAGENS.md"
  exit 1
fi
if [[ -d "$DEST" && -n "$(ls -A "$DEST" 2>/dev/null)" ]]; then
  echo "destino '$DEST' já existe e não está vazio: nada foi feito"; exit 1
fi

mkdir -p "$DEST"
rsync -a --exclude bin --exclude build --exclude .gradle --exclude .kotlin --exclude .idea --exclude target \
  --exclude .DS_Store --exclude xcuserdata --exclude local.properties "$SRC/" "$DEST/"

# Substitui em todos os arquivos de texto do projeto (o wrapper do Gradle é binário e fica de fora).
replace() {
  find "$DEST" -type f ! -name '*.jar' ! -name 'gradlew*' -print0 |
    while IFS= read -r -d '' f; do
      sed -i.bak "$@" "$f"; rm -f "$f.bak"
    done
}

case "$LANG_ID" in
  go)
    replace -e "s#handson/labkit#handson/$NAME#g" -e "s/Lab Kit/$DISPLAY/g"
    echo "✅ lab Go criado em $DEST (módulo handson/$NAME)"
    echo "   valide: (cd \"$DEST\" && make lint test && go run ./cmd/lab)"
    ;;
  java|kotlin)
    for set in main test; do
      base="$DEST/src/$set/$LANG_ID/dev/handson"
      [[ -d "$base/labkit" ]] && mv "$base/labkit" "$base/$NAME"
    done
    replace -e "s/dev\.handson\.labkit/dev.handson.$NAME/g" -e "s/rootProject.name = \"LabKit\"/rootProject.name = \"$PASCAL\"/" \
      -e "s/Lab Kit/$DISPLAY/g"
    echo "✅ lab $LANG_ID criado em $DEST (pacote dev.handson.$NAME, projeto $PASCAL)"
    echo "   valide: (cd \"$DEST\" && ./gradlew test && ./gradlew -q run)"
    ;;
  kmp|cmp)
    # Pacote em todos os módulos (core, cli, shared, apps): .../kotlin/dev/handson/labkit → .../dev/handson/<nome>.
    find "$DEST" -type d -path '*/dev/handson/labkit' -prune -print0 |
      while IFS= read -r -d '' d; do mv "$d" "$(dirname "$d")/$NAME"; done
    # LabKit: projeto Gradle, app iOS (PRODUCT_NAME, bundle id, .app), pacote do Desktop.
    replace -e "s/dev\.handson\.labkit/dev.handson.$NAME/g" -e "s/LabKit/$PASCAL/g" -e "s/Lab Kit/$DISPLAY/g"
    SDK=""
    for c in "${ANDROID_HOME:-}" "${ANDROID_SDK_ROOT:-}" "$HOME/Library/Android/sdk" "$HOME/Android/Sdk"; do
      if [[ -n "$c" && -d "$c/platforms" ]]; then SDK="$c"; break; fi
    done
    if [[ -n "$SDK" ]]; then
      echo "sdk.dir=$SDK" > "$DEST/local.properties"
    else
      echo "⚠️  SDK não encontrado: exporte ANDROID_HOME ou crie $DEST/local.properties com sdk.dir=…"
    fi
    echo "✅ lab $LANG_ID criado em $DEST (pacote dev.handson.$NAME, projeto $PASCAL)"
    if [[ "$LANG_ID" == cmp ]]; then
      echo "   valide: (cd \"$DEST\" && make test && make list && make desktop)"
    else
      echo "   valide: (cd \"$DEST\" && make test && make list)"
    fi
    echo "   todos os alvos (JVM, Android, iOS, Wasm): make test-all"
    ;;
  c)
    replace -e "s/Lab Kit/$DISPLAY/g"
    echo "✅ lab C criado em $DEST"
    echo "   valide: (cd \"$DEST\" && make lint test && make list); no Linux: make linux"
    ;;
  rust)
    replace -e "s/^name = \"labkit\"/name = \"$NAME\"/" -e "s/labkit::/$NAME::/g" \
      -e "s/Lab Kit/$DISPLAY/g"
    echo "✅ lab Rust criado em $DEST (crate $NAME, binário lab)"
    echo "   valide: (cd \"$DEST\" && make lint test && cargo run -q)"
    ;;
  *)
    echo "✅ copiado de $SRC; renomeie o projeto conforme software/LINGUAGENS.md"
    ;;
esac

# Juiz local para os problemas de 04_problemas.md (uma cópia por lab: o lab não depende do kit).
mkdir -p "$DEST/problemas"
cp "$KIT_DIR/scripts/juiz.py" "$DEST/problemas/juiz.py"
chmod +x "$DEST/problemas/juiz.py"

if grep -rqi --exclude='*.jar' 'labkit' "$DEST"; then
  echo "⚠️  restou 'labkit' em:"; grep -rli --exclude='*.jar' 'labkit' "$DEST"
fi
