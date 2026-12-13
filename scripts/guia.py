#!/usr/bin/env python3
"""
Gera o GUIA.md a partir de um modelo com marcadores e reproduz os passos sobre o esqueleto.
Garante as duas regras do PROMPT: "o código do GUIA sai da solução que compilou" e
"o código de cada passo compila sozinho, sem depender dos passos seguintes".

Marcadores no modelo (GUIA.tpl.md, que fica no scratchpad junto da solução):

  @@M caminho/Arquivo.kt@@     insere o arquivo inteiro da solução (raiz "M"), com cabeçalho e bloco de código
  @@T caminho/ArquivoTest.kt@@ idem para a raiz "T" (testes). Raízes definidas com --raiz LETRA=dir
  @@M caminho/Arquivo.kt @v1@@ idem, lendo o arquivo da VERSÃO "v1" da solução (--versao v1=DIR): para
                               labs em que o mesmo arquivo evolui (v1 simples → v2 …). DIR tem a mesma
                               estrutura da solução; o destino na cópia do esqueleto é o mesmo caminho.
  <!-- @@edit caminho | antigo | novo @@ -->
                               edição pontual que o passo pede (ex.: trocar a entrada da navegação).
                               É um comentário HTML: não aparece no GUIA renderizado; só o "reproduzir" aplica.
                               "antigo" é uma regex Python (linha a linha); "novo" pode usar \\1.
                               caminho é relativo à raiz do projeto.
  <!-- @@rm caminho @@ -->    o passo APAGA este arquivo (ex.: a versão provisória que o passo substitui).
                               Também é comentário HTML; o texto do passo deve dizer ao leitor o que apagar.

Passos: o modelo é dividido nos títulos "## Passo N" (N pode ter sufixo de letra: "## Passo 12b"; --passos 12b).

Uso:
  guia.py gerar  GUIA.tpl.md SAIDA.md --solucao SOL --raiz M=app/src/main/kotlin/dev/handson/x/ \\
                 --raiz T=app/src/test/kotlin/dev/handson/x/ [--cobrir 'app/src/*/kotlin/**/feature/**/*.kt' --ignorar '/home/']
  guia.py reproduzir GUIA.tpl.md --solucao SOL --esqueleto ESQ --raiz ... --cmd './gradlew :app:assembleDebug :app:testDebugUnitTest -q' \\
                 [--junit 'app/build/test-results/**/*.xml' | --contar go | --contar cargo] [--passos 3,4]

"reproduzir" copia o esqueleto para um diretório temporário, aplica os passos em ordem e roda --cmd
ao fim de cada um. Com --comparar DIR, no fim compara a cópia com DIR (normalmente a solução) e lista os
arquivos que diferem ou que só existem de um lado: é a prova de que o GUIA reconstrói a solução inteira. Mostra o código de saída, as linhas de erro e (com --junit ou --contar) quantos testes e falhas.
--junit lê os XML do Gradle/Maven; --contar lê a saída do --cmd: "go" (o --cmd precisa de `go test -v`)
conta as linhas "--- PASS/FAIL" (subtestes incluídos); "cargo" soma os "test result: … N passed; M failed".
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

MARK = re.compile(r'@@([A-Z]) ([^@]+?)(?: @([A-Za-z0-9_.-]+))?@@')
EDIT = re.compile(r'<!-- @@edit (.+?) \| (.+?) \| (.*?) @@ -->')
RM = re.compile(r'<!-- @@rm (.+?) @@ -->')
IGNORADOS = ('.git', 'build', '.gradle', '.idea', '.kotlin', 'node_modules', '.venv', 'bin', 'target', 'local.properties')
LANG = {'.kt': 'kotlin', '.kts': 'kotlin', '.go': 'go', '.py': 'python', '.ts': 'typescript', '.js': 'javascript',
        '.java': 'java', '.sql': 'sql', '.yaml': 'yaml', '.yml': 'yaml', '.json': 'json', '.toml': 'toml',
        '.xml': 'xml', '.proto': 'protobuf', '.sh': 'bash', '.md': 'markdown', '.gradle': 'groovy', '.rs': 'rust',
        '.c': 'c', '.h': 'c', '.cpp': 'cpp', '.hpp': 'cpp', '.mod': 'go', '.txt': 'text'}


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


def origem(a, tag):
    """Diretório de onde o marcador lê o arquivo: a solução final ou uma versão (--versao TAG=DIR)."""
    if not tag:
        return a.solucao
    versoes = dict(v.split('=', 1) for v in (a.versao or []))
    if tag not in versoes:
        sys.exit(f'versão "{tag}" não definida (use --versao {tag}=DIR)')
    return versoes[tag]


def compactar(texto):
    """Junta linhas em branco repetidas (sobra dos comentários @@edit/@@rm removidos) só FORA dos blocos
    de código: dentro deles o espaçamento é o do arquivo (Python separa definições com duas linhas)."""
    partes = re.split(r'(^```[^\n]*\n.*?^```$)', texto, flags=re.M | re.S)
    return ''.join(p if i % 2 else re.sub(r'\n{3,}', '\n\n', p) for i, p in enumerate(partes))


def gerar(a):
    r = roots(a.raiz)
    tpl = open(a.modelo, encoding='utf-8').read()
    used = []
    usados = []

    def expand(m):
        letter, path, tag = m.group(1), m.group(2).strip(), m.group(3)
        rel = full_path(r, letter, path)
        src = open(os.path.join(origem(a, tag), rel), encoding='utf-8').read().rstrip('\n')
        used.append(rel)
        usados.append((rel, tag))
        lang = LANG.get(os.path.splitext(path)[1], '')
        label = f'`{path}`' + (' (teste)' if letter == 'T' else '')
        return f'{label}:\n\n```{lang}\n{src}\n```'

    out = MARK.sub(expand, tpl)
    out = EDIT.sub('', out)
    out = RM.sub('', out)
    out = compactar(out)
    open(a.saida, 'w', encoding='utf-8').write(out)
    print(f'{a.saida}: {out.count(chr(10))} linhas, {len(used)} arquivos inseridos')
    dup = sorted({u for u, t in usados if usados.count((u, t)) > 1})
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
    parts = re.split(r'(?m)^## Passo (\d+[a-z]?)', tpl)
    work = tempfile.mkdtemp(prefix='guia_reproduzir_', dir=a.dir_trabalho)
    shutil.copytree(a.esqueleto, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*IGNORADOS))
    only = {p.strip() for p in a.passos.split(',')} if a.passos else None
    print('diretório de trabalho:', work)
    problemas = 0
    for i in range(1, len(parts), 2):
        n, body = parts[i], parts[i + 1]
        for letter, path, tag in MARK.findall(body):
            rel = full_path(r, letter, path)
            dst = os.path.join(work, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(os.path.join(origem(a, tag), rel), dst)
        for path in RM.findall(body):
            p = os.path.join(work, path.strip())
            if os.path.exists(p):
                os.remove(p)
            else:
                print(f'⚠️  passo {n}: @@rm não encontrou {path.strip()}')
                problemas += 1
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
        elif a.contar:
            total, fails = contar_testes(a.contar, res.stdout + res.stderr)
        errs = [l for l in (res.stdout + res.stderr).splitlines()
                if re.match(r'^(e: |error|.*: error|FAIL|--- FAIL|panic:|E   )', l)]
        extra = f' testes={total} falhas={fails}' if a.junit or a.contar else ''
        print(f'passo {n}: exit={res.returncode}{extra}')
        if res.returncode != 0 or fails:
            problemas += 1
        for l in errs[:6]:
            print('   ', l[:240])
        sys.stdout.flush()
    if a.comparar:
        problemas += comparar(work, a.comparar)
    if not a.manter:
        shutil.rmtree(work, ignore_errors=True)
    if problemas:
        sys.exit(1)


def contar_testes(tipo, saida):
    """(total, falhas) a partir da saída do comando de teste: 'go' (go test -v) ou 'cargo' (cargo test)."""
    if tipo == 'go':
        passou = len(re.findall(r'(?m)^\s*--- PASS', saida))
        falhou = len(re.findall(r'(?m)^\s*--- FAIL', saida))
        return passou + falhou, falhou
    passou = falhou = 0
    for p, f in re.findall(r'test result: \w+\. (\d+) passed; (\d+) failed', saida):
        passou += int(p)
        falhou += int(f)
    return passou + falhou, falhou


def arquivos(raiz):
    out = set()
    for d, dirs, files in os.walk(raiz):
        dirs[:] = [x for x in dirs if x not in IGNORADOS]
        out |= {os.path.relpath(os.path.join(d, f), raiz) for f in files if f not in IGNORADOS and f != '.DS_Store'}
    return out


def comparar(work, ref):
    """Compara a cópia reproduzida com a referência; devolve 1 se houver diferença."""
    a, b = arquivos(work), arquivos(ref)
    so_copia, so_ref = sorted(a - b), sorted(b - a)
    diferentes = sorted(f for f in a & b
                        if open(os.path.join(work, f), 'rb').read() != open(os.path.join(ref, f), 'rb').read())
    if not (so_copia or so_ref or diferentes):
        print(f'✅ a cópia reproduzida é idêntica a {ref}')
        return 0
    for titulo, lista in (('só na cópia', so_copia), ('só na referência', so_ref), ('diferentes', diferentes)):
        if lista:
            print(f'⚠️  {titulo}:', *lista, sep='\n   ')
    return 1



class _Ajuda(argparse.RawDescriptionHelpFormatter):
    """Ajuda em português: o argparse escreve "usage", "positional arguments" e "options" em inglês."""

    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, 'uso: ' if prefix is None else prefix)


def _pt(p):
    """Títulos em português e -h/--help com descrição em português (o parser é criado com add_help=False)."""
    p._positionals.title = 'argumentos'
    p._optionals.title = 'opções'
    p.add_argument('-h', '--help', action='help', help='mostra esta ajuda e sai')
    return p


def _parser(**kw):
    return _pt(argparse.ArgumentParser(formatter_class=_Ajuda, add_help=False, **kw))


def _sub(sub, nome, ajuda, descricao=None):
    return _pt(sub.add_parser(nome, help=ajuda, description=descricao or ajuda, formatter_class=_Ajuda, add_help=False))


def main():
    ap = _parser(description=__doc__)
    sub = ap.add_subparsers(dest='acao', required=True, title='comandos', metavar='COMANDO')
    g = _sub(sub, 'gerar', 'monta o GUIA.md trocando os marcadores pelos arquivos da solução')
    g.add_argument('modelo', help='o modelo GUIA.tpl.md, com os marcadores')
    g.add_argument('saida', help='o GUIA.md gerado (sobrescrito se existir)')
    g.add_argument('--solucao', required=True, metavar='DIR', help='raiz do projeto com a solução completa')
    g.add_argument('--raiz', action='append', metavar='L=DIR',
                   help='prefixo (relativo à solução) dos marcadores @@L …@@; repetível, um por letra; L= é a raiz')
    g.add_argument('--cobrir', action='append', metavar='GLOB', help='glob (relativo à solução) de arquivos que devem aparecer no GUIA')
    g.add_argument('--ignorar', action='append', metavar='TRECHO', help='trecho de caminho a ignorar na cobertura (ex.: /home/)')
    g.add_argument('--versao', action='append', metavar='TAG=DIR', help='TAG=DIR: versão da solução lida pelos marcadores "@@M arq @TAG@@"')
    p = _sub(sub, 'reproduzir', 'aplica os passos do modelo sobre uma cópia do esqueleto e roda --cmd a cada passo')
    p.add_argument('modelo', help='o modelo GUIA.tpl.md, com os marcadores')
    p.add_argument('--solucao', required=True, metavar='DIR', help='de onde vêm os arquivos dos marcadores')
    p.add_argument('--esqueleto', required=True, metavar='DIR', help='projeto inicial (não é modificado: o script usa uma cópia)')
    p.add_argument('--raiz', action='append', metavar='L=DIR', help='como no gerar; repetível')
    p.add_argument('--cmd', required=True, help='comando de verificação rodado (com sh) na raiz da cópia ao fim de cada passo')
    p.add_argument('--junit', metavar='GLOB', help="glob dos XML de resultado (ex.: 'app/build/test-results/**/*.xml')")
    p.add_argument('--contar', choices=['go', 'cargo'],
                   help='conta os testes pela saída do --cmd (go: use go test -v; cargo: cargo test)')
    p.add_argument('--passos', metavar='N,M', help='só roda o comando nestes passos (os arquivos de todos são aplicados)')
    p.add_argument('--dir-trabalho', default=None, metavar='DIR', help='onde criar a cópia (padrão: temp do sistema; use o scratchpad)')
    p.add_argument('--manter', action='store_true', help='não apaga a cópia no fim')
    p.add_argument('--versao', action='append', metavar='TAG=DIR', help='TAG=DIR: versão da solução lida pelos marcadores "@@M arq @TAG@@"')
    p.add_argument('--comparar', metavar='DIR', help='no fim, compara a cópia reproduzida com DIR (ex.: a solução)')
    a = ap.parse_args()
    gerar(a) if a.acao == 'gerar' else reproduzir(a)


if __name__ == '__main__':
    main()
