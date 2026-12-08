#!/usr/bin/env python3
"""
Gera o GUIA.md a partir de um modelo com marcadores e reproduz os passos sobre o esqueleto.
Garante as duas regras do PROMPT: "o código do GUIA sai da solução que compilou" e
"o código de cada passo compila sozinho, sem depender dos passos seguintes".

Marcadores no modelo (GUIA.tpl.md, que fica no scratchpad junto da solução):

  @@M caminho/Arquivo.kt@@     insere o arquivo inteiro da solução (raiz "M"), com cabeçalho e bloco de código
  @@T caminho/ArquivoTest.kt@@ idem para a raiz "T" (testes). Raízes definidas com --raiz LETRA=dir
  <!-- @@edit caminho | antigo | novo @@ -->
                               edição pontual que o passo pede (ex.: trocar a entrada da navegação).
                               É um comentário HTML: não aparece no GUIA renderizado; só o "reproduzir" aplica.
                               "antigo" é uma regex Python (linha a linha); "novo" pode usar \\1.
                               caminho é relativo à raiz do projeto.

Passos: o modelo é dividido nos títulos "## Passo N".

Uso:
  guia.py gerar  GUIA.tpl.md SAIDA.md --solucao SOL --raiz M=app/src/main/kotlin/dev/handson/x/ \\
                 --raiz T=app/src/test/kotlin/dev/handson/x/ [--cobrir 'app/src/*/kotlin/**/feature/**/*.kt' --ignorar '/home/']
  guia.py reproduzir GUIA.tpl.md --solucao SOL --esqueleto ESQ --raiz ... --cmd './gradlew :app:assembleDebug :app:testDebugUnitTest -q' \\
                 [--junit 'app/build/test-results/**/*.xml'] [--passos 3,4]

"reproduzir" copia o esqueleto para um diretório temporário, aplica os passos em ordem e roda --cmd
ao fim de cada um. Mostra o código de saída, as linhas de erro e (com --junit) quantos testes e falhas.
Compare a contagem com a que o GUIA anuncia em cada passo. Sai com 1 se algum passo falhou
(exit ≠ 0, falha de teste) ou se alguma edição não encontrou o texto; 0 se tudo passou.

Documentação completa (todas as opções e combinações): scripts/README.md.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

MARK = re.compile(r'@@([A-Z]) ([^@]+?)@@')
EDIT = re.compile(r'<!-- @@edit (.+?) \| (.+?) \| (.*?) @@ -->')
LANG = {'.kt': 'kotlin', '.kts': 'kotlin', '.go': 'go', '.py': 'python', '.ts': 'typescript', '.js': 'javascript',
        '.java': 'java', '.sql': 'sql', '.yaml': 'yaml', '.yml': 'yaml', '.json': 'json', '.toml': 'toml',
        '.xml': 'xml', '.proto': 'protobuf', '.sh': 'bash', '.md': 'markdown', '.gradle': 'groovy'}


def roots(pairs):
    out = {}
    for p in pairs or []:
        k, v = p.split('=', 1)
        out[k] = v if v.endswith('/') or v == '' else v + '/'
    return out


def full_path(r, letter, path):
    if letter not in r:
        sys.exit(f'raiz "{letter}" não definida (use --raiz {letter}=...)')
    return r[letter] + path.strip()


def gerar(a):
    r = roots(a.raiz)
    tpl = open(a.modelo, encoding='utf-8').read()
    used = []

    def expand(m):
        letter, path = m.group(1), m.group(2).strip()
        rel = full_path(r, letter, path)
        src = open(os.path.join(a.solucao, rel), encoding='utf-8').read().rstrip('\n')
        used.append(rel)
        lang = LANG.get(os.path.splitext(path)[1], '')
        label = f'`{path}`' + (' (teste)' if letter == 'T' else '')
        return f'{label}:\n\n```{lang}\n{src}\n```'

    out = MARK.sub(expand, tpl)
    out = EDIT.sub('', out)
    out = re.sub(r'\n{3,}', '\n\n', out)
    open(a.saida, 'w', encoding='utf-8').write(out)
    print(f'{a.saida}: {out.count(chr(10))} linhas, {len(used)} arquivos inseridos')
    dup = sorted({u for u in used if used.count(u) > 1})
    if dup:
        print('⚠️  inseridos mais de uma vez:', *dup, sep='\n   ')
    if a.cobrir:
        todos = set()
        for pat in a.cobrir:
            todos |= {os.path.relpath(f, a.solucao) for f in glob.glob(os.path.join(a.solucao, pat), recursive=True)}
        todos = {f for f in todos if not any(i in f for i in (a.ignorar or []))}
        faltando = sorted(todos - set(used))
        print('✅ todos os arquivos da solução estão no GUIA' if not faltando else '⚠️  arquivos da solução fora do GUIA:')
        for f in faltando:
            print('   ', f)


def reproduzir(a):
    r = roots(a.raiz)
    tpl = open(a.modelo, encoding='utf-8').read()
    parts = re.split(r'(?m)^## Passo (\d+)', tpl)
    work = tempfile.mkdtemp(prefix='guia_reproduzir_', dir=a.dir_trabalho)
    shutil.copytree(a.esqueleto, work, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('.git', 'build', '.gradle', '.idea', '.kotlin', 'node_modules', '.venv', 'bin', 'target'))
    only = {p.strip() for p in a.passos.split(',')} if a.passos else None
    print('diretório de trabalho:', work)
    problemas = 0
    for i in range(1, len(parts), 2):
        n, body = parts[i], parts[i + 1]
        for letter, path in MARK.findall(body):
            rel = full_path(r, letter, path)
            dst = os.path.join(work, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(os.path.join(a.solucao, rel), dst)
        for path, old, new in EDIT.findall(body):
            p = os.path.join(work, path.strip())
            s = open(p, encoding='utf-8').read()
            s2, k = re.subn(old, new, s, flags=re.M)
            if k == 0:
                print(f'⚠️  passo {n}: edição não encontrou "{old}" em {path}')
                problemas += 1
            open(p, 'w', encoding='utf-8').write(s2)
        if only and n not in only:
            continue
        res = subprocess.run(a.cmd, shell=True, cwd=work, capture_output=True, text=True)
        total = fails = 0
        if a.junit:
            for f in glob.glob(os.path.join(work, a.junit), recursive=True):
                t = open(f, encoding='utf-8', errors='replace').read()
                total += t.count('<testcase')
                fails += t.count('<failure') + t.count('<error ')
                os.remove(f)
        errs = [l for l in (res.stdout + res.stderr).splitlines()
                if re.match(r'^(e: |error|.*: error|FAIL|--- FAIL|panic:|E   )', l)]
        extra = f' testes={total} falhas={fails}' if a.junit else ''
        print(f'passo {n}: exit={res.returncode}{extra}')
        if res.returncode != 0 or fails:
            problemas += 1
        for l in errs[:6]:
            print('   ', l[:240])
        sys.stdout.flush()
    if not a.manter:
        shutil.rmtree(work, ignore_errors=True)
    if problemas:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='acao', required=True)
    g = sub.add_parser('gerar')
    g.add_argument('modelo'); g.add_argument('saida')
    g.add_argument('--solucao', required=True); g.add_argument('--raiz', action='append')
    g.add_argument('--cobrir', action='append', help='glob (relativo à solução) de arquivos que devem aparecer no GUIA')
    g.add_argument('--ignorar', action='append', help='trecho de caminho a ignorar na cobertura (ex.: /home/)')
    p = sub.add_parser('reproduzir')
    p.add_argument('modelo')
    p.add_argument('--solucao', required=True); p.add_argument('--esqueleto', required=True)
    p.add_argument('--raiz', action='append'); p.add_argument('--cmd', required=True)
    p.add_argument('--junit', help="glob dos XML de resultado (ex.: 'app/build/test-results/**/*.xml')")
    p.add_argument('--passos', help='só roda o comando nestes passos (os arquivos de todos são aplicados)')
    p.add_argument('--dir-trabalho', default=None, help='onde criar a cópia (padrão: temp do sistema; use o scratchpad)')
    p.add_argument('--manter', action='store_true', help='não apaga a cópia no fim')
    a = ap.parse_args()
    gerar(a) if a.acao == 'gerar' else reproduzir(a)


if __name__ == '__main__':
    main()
