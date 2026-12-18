#!/usr/bin/env python3
"""
Juiz local para soluções no formato de juiz online (um arquivo, lê stdin, escreve stdout).

  juiz.py testar   PASTA [--fonte ARQ] [--tl SEG] [--tolerancia EPS] [--caso NOME]
  juiz.py estresse PASTA --gerador 'CMD {seed}' --oraculo 'CMD' [--fonte ARQ] [--n N] [--seed S] [--tl SEG]

PASTA é a pasta do problema:
  PASTA/Main.kt | Main.java | main.go | main.rs | main.c   a solução (ou --fonte)
  PASTA/testes/NN.in + NN.out                     os casos (.out = resposta esperada)

testar: compila (só se a fonte mudou; o binário fica em PASTA/.juiz/) e roda cada caso com limite de tempo.
  Veredito por caso: AC, WA (mostra o primeiro token diferente), TLE (passou de --tl, padrão 2 s; o processo é
  morto) ou RE (saída ≠ 0). A comparação é por tokens (espaços e quebras de linha não importam); com
  --tolerancia, números são comparados com erro absoluto ou relativo até EPS.
  O tempo inclui a partida do processo: na JVM, ~0,1-0,3 s a mais que no juiz. Use-o para comparar, não
  como garantia de AC.

estresse: para seed = S, S+1, … (N vezes): gera a entrada com --gerador ({seed} é substituído), roda o
  --oraculo (força bruta) e a solução, e compara. Na primeira diferença, salva o caso em
  PASTA/testes/estresse-<seed>.in/.out (resposta do oráculo) e para: o caso vira teste de regressão.
  Gerador e oráculo são comandos quaisquer, rodados na PASTA (ex.: 'python3 gen.py {seed}',
  'go run ../../cmd/lab brute').

Saída: 0 se tudo AC / nenhuma diferença; 1 se algum caso falhou ou a compilação falhou; 2 erro de uso.
Documentação completa: scripts/README.md (seção juiz.py) no create-lab-handson.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import time

FONTES = ('Main.kt', 'main.kt', 'Main.java', 'main.go', 'main.rs', 'main.c')


def erro(msg):
    print(f'✘ {msg}', file=sys.stderr)
    sys.exit(2)


def achar_fonte(pasta, fonte):
    if fonte:
        caminho = fonte if os.path.isabs(fonte) else os.path.join(pasta, fonte)
        if not os.path.isfile(caminho):
            erro(f'fonte não encontrada: {caminho}')
        return caminho
    # Compara com os nomes reais da pasta: no macOS, isfile('main.kt') acha 'Main.kt' (sem distinção de caixa).
    presentes = set(os.listdir(pasta))
    achadas = [os.path.join(pasta, f) for f in FONTES if f in presentes]
    if not achadas:
        erro(f'nenhuma solução em {pasta} (esperado um de: {", ".join(FONTES)}; ou use --fonte)')
    if len(achadas) > 1:
        erro(f'mais de uma solução em {pasta}: {", ".join(map(os.path.basename, achadas))}; escolha com --fonte')
    return achadas[0]


def compilar(fonte):
    """Compila se preciso e devolve o comando (lista) que roda a solução."""
    pasta = os.path.dirname(os.path.abspath(fonte))
    saida = os.path.join(pasta, '.juiz')
    os.makedirs(saida, exist_ok=True)
    nome, ext = os.path.splitext(os.path.basename(fonte))
    if ext == '.kt':
        alvo = os.path.join(saida, 'sol.jar')
        cmd_compilar = ['kotlinc', fonte, '-include-runtime', '-nowarn', '-d', alvo]
        rodar = ['java', '-Xss256m', '-jar', alvo]
    elif ext == '.java':
        alvo = os.path.join(saida, f'{nome}.class')
        cmd_compilar = ['javac', '-nowarn', '-d', saida, fonte]
        rodar = ['java', '-Xss256m', '-cp', saida, nome]
    elif ext == '.go':
        alvo = os.path.join(saida, 'sol')
        cmd_compilar = ['go', 'build', '-o', alvo, fonte]
        rodar = [alvo]
    elif ext == '.rs':
        alvo = os.path.join(saida, 'sol')
        cmd_compilar = ['rustc', '-O', '--edition', '2021', '-o', alvo, fonte]
        rodar = [alvo]
    elif ext == '.c':
        alvo = os.path.join(saida, 'sol')
        cmd_compilar = ['cc', '-O2', '-std=c17', '-o', alvo, fonte, '-lm']
        rodar = [alvo]
    else:
        erro(f'extensão não suportada: {ext} (use .kt, .java, .go, .rs ou .c)')
    if not os.path.exists(alvo) or os.path.getmtime(alvo) < os.path.getmtime(fonte):
        print(f'⚙️  compilando {os.path.basename(fonte)}…', flush=True)
        inicio = time.monotonic()
        try:
            r = subprocess.run(cmd_compilar, capture_output=True, text=True, cwd=pasta)
        except FileNotFoundError:
            erro(f'compilador não encontrado: {cmd_compilar[0]}')
        if r.returncode != 0:
            print('✘ erro de compilação (CE):')
            print((r.stdout + r.stderr).strip()[:3000])
            sys.exit(1)
        print(f'   ok em {time.monotonic() - inicio:.1f} s')
    return rodar


def executar(cmd, entrada, tl, cwd, shell=False):
    """(veredito_parcial, saída, segundos): 'OK', 'TLE' ou 'RE'."""
    inicio = time.monotonic()
    try:
        r = subprocess.run(cmd, input=entrada, capture_output=True, text=True, timeout=tl, cwd=cwd, shell=shell)
    except subprocess.TimeoutExpired:
        return 'TLE', '', time.monotonic() - inicio
    gasto = time.monotonic() - inicio
    if r.returncode != 0:
        return 'RE', r.stdout + r.stderr, gasto
    return 'OK', r.stdout, gasto


def iguais(a, b, eps):
    if a == b:
        return True
    if eps is None:
        return False
    try:
        x, y = float(a), float(b)
    except ValueError:
        return False
    return abs(x - y) <= eps or abs(x - y) <= eps * max(abs(x), abs(y))


def comparar(esperado, obtido, eps):
    """None se igual; senão a descrição da primeira diferença."""
    e, o = esperado.split(), obtido.split()
    for i, (x, y) in enumerate(zip(e, o)):
        if not iguais(x, y, eps):
            return f'token {i + 1}: esperado {x!r}, obtido {y!r}'
    if len(e) != len(o):
        return f'{len(e)} tokens esperados, {len(o)} obtidos'
    return None


def testar(a):
    pasta = os.path.abspath(a.pasta)
    rodar = compilar(achar_fonte(pasta, a.fonte))
    casos = sorted(glob.glob(os.path.join(pasta, 'testes', '*.in')))
    if a.caso:
        casos = [c for c in casos if os.path.basename(c)[:-3] == a.caso]
    if not casos:
        erro(f'nenhum caso em {os.path.join(pasta, "testes")} (arquivos NN.in + NN.out)')
    falhas, pior = 0, 0.0
    for c in casos:
        nome = os.path.basename(c)[:-3]
        esperado_arq = c[:-3] + '.out'
        veredito, saida, gasto = executar(rodar, open(c).read(), a.tl, pasta)
        pior = max(pior, gasto)
        detalhe = ''
        if veredito == 'OK':
            if not os.path.exists(esperado_arq):
                veredito, detalhe = '??', 'sem .out: saída mostrada abaixo'
                detalhe += '\n      ' + saida.strip()[:300].replace('\n', '\n      ')
            else:
                diff = comparar(open(esperado_arq).read(), saida, a.tolerancia)
                veredito, detalhe = ('AC', '') if diff is None else ('WA', diff)
        elif veredito == 'RE':
            linhas = [x.strip() for x in saida.strip().splitlines() if x.strip()]
            causa = [x for x in linhas if re.search(r'panic|exception|error|thread .main.', x, re.I)]
            detalhe = (causa or linhas or [''])[0][:200]
        elif veredito == 'TLE':
            detalhe = f'> {a.tl:g} s'
        if veredito != 'AC':
            falhas += 1
        icone = {'AC': '✅', 'WA': '❌', 'TLE': '⏱️', 'RE': '💥', '??': '❔'}[veredito]
        print(f'{icone} {nome:<14} {veredito:<3} {gasto:6.3f} s  {detalhe}')
    total = len(casos)
    print(f'{"✅" if not falhas else "❌"} {total - falhas}/{total} AC · pior tempo {pior:.3f} s (limite {a.tl:g} s)')
    sys.exit(1 if falhas else 0)


def estresse(a):
    pasta = os.path.abspath(a.pasta)
    rodar = compilar(achar_fonte(pasta, a.fonte))
    for seed in range(a.seed, a.seed + a.n):
        g = subprocess.run(a.gerador.replace('{seed}', str(seed)), shell=True, capture_output=True, text=True, cwd=pasta)
        if g.returncode != 0:
            erro(f'gerador falhou (seed={seed}): {(g.stdout + g.stderr).strip()[:300]}')
        entrada = g.stdout
        v_o, esperado, _ = executar(a.oraculo, entrada, a.tl * 10, pasta, shell=True)
        if v_o != 'OK':
            erro(f'oráculo terminou com {v_o} (seed={seed}): {esperado.strip()[:300]}')
        veredito, saida, gasto = executar(rodar, entrada, a.tl, pasta)
        diff = comparar(esperado, saida, a.tolerancia) if veredito == 'OK' else f'{veredito} ({gasto:.3f} s)'
        if diff:
            os.makedirs(os.path.join(pasta, 'testes'), exist_ok=True)
            base = os.path.join(pasta, 'testes', f'estresse-{seed}')
            open(base + '.in', 'w').write(entrada)
            open(base + '.out', 'w').write(esperado)
            print(f'❌ diferença na seed {seed}: {diff}')
            print(f'   caso salvo em {os.path.relpath(base, pasta)}.in/.out')
            print('   entrada:\n      ' + entrada.strip()[:500].replace('\n', '\n      '))
            sys.exit(1)
        if (seed - a.seed + 1) % 50 == 0:
            print(f'   {seed - a.seed + 1}/{a.n} iguais', flush=True)
    print(f'✅ {a.n} casos aleatórios iguais ao oráculo (seeds {a.seed}…{a.seed + a.n - 1})')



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
    ajudas = {'testar': 'compila a solução e roda os casos de PASTA/testes (AC/WA/TLE/RE)',
              'estresse': 'compara a solução com um oráculo em N entradas geradas; salva o 1º caso diferente'}
    for nome in ('testar', 'estresse'):
        p = _sub(sub, nome, ajudas[nome])
        p.add_argument('pasta', help='pasta do problema: a solução (Main.kt, Main.java, main.go, main.rs ou main.c) e testes/')
        p.add_argument('--fonte', metavar='ARQ', help='arquivo da solução, se a pasta tiver mais de um')
        p.add_argument('--tl', type=float, default=2.0, metavar='SEG', help='limite de tempo por caso, em segundos (padrão 2)')
        p.add_argument('--tolerancia', type=float, metavar='EPS', help='erro absoluto/relativo aceito em números (ex.: 1e-6)')
        if nome == 'testar':
            p.add_argument('--caso', metavar='NOME', help='roda só este caso (nome sem .in)')
        else:
            p.add_argument('--gerador', required=True, metavar='CMD', help="comando que imprime uma entrada; '{seed}' é substituído")
            p.add_argument('--oraculo', required=True, metavar='CMD', help='comando da solução de força bruta (lê stdin)')
            p.add_argument('--n', type=int, default=200, help='quantos casos (padrão 200)')
            p.add_argument('--seed', type=int, default=1, metavar='S', help='primeira seed (padrão 1)')
    a = ap.parse_args()
    if not os.path.isdir(a.pasta):
        erro(f'pasta não encontrada: {a.pasta}')
    testar(a) if a.acao == 'testar' else estresse(a)


if __name__ == '__main__':
    main()
