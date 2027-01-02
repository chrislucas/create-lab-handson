#!/usr/bin/env python3
"""Confere se o app de um lab mobile tem logo próprio (PROMPT.md §5), e não o ícone padrão do esqueleto.

Uso: conferir_logo.py <projeto> [--modulo app]
Saída: 0 tudo certo · 1 falta algo (cada falta numa linha) · 2 uso errado.
"""
import argparse
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
PADRAO = KIT / "esqueleto/app/src/main/res"


def faltas(projeto: Path, modulo: str) -> list[str]:
    res = projeto / modulo / "src/main/res"
    achadas = []
    for nome in ("foreground", "monochrome"):
        arquivo = res / f"drawable/ic_launcher_{nome}.xml"
        if not arquivo.is_file():
            achadas.append(f"falta {arquivo.relative_to(projeto)}")
        elif arquivo.read_bytes() == (PADRAO / "drawable/ic_launcher_foreground.xml").read_bytes():
            achadas.append(f"{arquivo.relative_to(projeto)} ainda é o do esqueleto")
    for nome in ("ic_launcher", "ic_launcher_round"):
        arquivo = res / f"mipmap-anydpi-v26/{nome}.xml"
        if not arquivo.is_file() or "@drawable/ic_launcher_monochrome" not in arquivo.read_text():
            achadas.append(f"{arquivo.relative_to(projeto)} não usa o ic_launcher_monochrome")
    for arquivo in sorted(res.glob("mipmap-*/ic_launcher*.webp")):
        padrao = PADRAO / arquivo.relative_to(res)
        if padrao.is_file() and padrao.read_bytes() == arquivo.read_bytes():
            achadas.append(f"{arquivo.relative_to(projeto)} é o robô do template")
    readme = projeto / "README.md"
    if not (projeto / "docs/logo.svg").is_file():
        achadas.append("falta docs/logo.svg")
    if not readme.is_file() or "docs/logo.svg" not in readme.read_text():
        achadas.append("o README.md não mostra o docs/logo.svg")
    return achadas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("projeto", type=Path)
    parser.add_argument("--modulo", default="app", help="módulo do app (padrão: app)")
    args = parser.parse_args()
    if not (args.projeto / args.modulo / "src/main").is_dir():
        print(f"não achei {args.modulo}/src/main em {args.projeto}", file=sys.stderr)
        return 2
    achadas = faltas(args.projeto.resolve(), args.modulo)
    print("\n".join(f"✗ {f}" for f in achadas) if achadas else "✅ logo próprio")
    return 1 if achadas else 0


if __name__ == "__main__":
    sys.exit(main())
