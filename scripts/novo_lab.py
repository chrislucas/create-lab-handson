#!/usr/bin/env python3
"""
Cria um laboratório hands-on a partir de três caminhos: a descrição do projeto, as fontes e o destino.
Confere as entradas, faz o inventário das fontes (documentos, links, código solto), monta o pedido para o
assistente e abre o Claude Code com ele, no diretório de destino.

  novo_lab.py <descricao> <fontes> <destino> [opções]

  descricao  arquivo (.md/.txt/…) que diz o que você quer estudar e construir (modelo: modelos/DESCRICAO.md)
  fontes     uma pasta (PDFs, .txt, .md, código…) ou um arquivo (documento ou lista de links)
  destino    onde o laboratório é criado. Pode não existir, estar vazio, ou já ser um projeto
             (Gradle, Go, Cargo…): nesse caso o lab é construído dentro dele (PROMPT_SOFTWARE.md §1.4)

Exemplo:
  novo_lab.py ~/dlx/descricao.md ~/dlx/docs/sources ~/dlx --linguagem kotlin

O prompt seguido é PROMPT_SOFTWARE.md (algoritmos, estruturas de dados, sistemas, ferramentas: qualquer
software). Ele mesmo encaminha para PROMPT.md (Android) ou PROMPT_BACKEND.md (backend) quando o tema é
desses tipos; --tipo força a escolha.

Documentação completa (todas as opções e combinações): scripts/README.md.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = {'auto': 'PROMPT_SOFTWARE.md', 'software': 'PROMPT_SOFTWARE.md',
           'android': 'PROMPT.md', 'backend': 'PROMPT_BACKEND.md'}
LINGUAGENS = ('c', 'go', 'java', 'kotlin', 'rust', 'kmp', 'cmp')

DOCUMENTO = {'.pdf', '.txt', '.md', '.markdown', '.rst', '.adoc', '.html', '.htm', '.docx', '.doc', '.odt',
             '.rtf', '.epub', '.tex', '.ipynb', '.pptx', '.xlsx', '.csv', '.json', '.yaml', '.yml'}
CODIGO = {'.kt', '.kts', '.java', '.go', '.rs', '.py', '.c', '.h', '.cc', '.cpp', '.hpp', '.js', '.ts',
          '.scala', '.swift', '.rb', '.cs', '.hs', '.ml', '.clj', '.lua', '.sql', '.proto', '.sh', '.zig'}
IMAGEM = {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp'}
MIDIA = {'.mp4', '.mov', '.mkv', '.webm', '.mp3', '.m4a', '.wav'}
COM_LINKS = {'.txt', '.md', '.markdown', '.rst', '.adoc', '.html', '.htm', '.csv', '.json', '.yaml', '.yml', ''}
IGNORAR_DIRS = {'.git', '.gradle', '.idea', '.kotlin', 'build', 'target', 'node_modules', '.venv', 'bin', 'out'}
URL = re.compile(r'https?://[^\s<>()\[\]"\'`]+')
BUILD = {'settings.gradle.kts': 'Gradle', 'settings.gradle': 'Gradle', 'build.gradle.kts': 'Gradle',
         'build.gradle': 'Gradle', 'pom.xml': 'Maven', 'go.mod': 'Go', 'Cargo.toml': 'Cargo',
         'package.json': 'Node', 'pyproject.toml': 'Python'}


def erro(msg):
    print(f'✘ {msg}', file=sys.stderr)
    sys.exit(2)


def tamanho(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return f'{n:.0f} {u}' if u == 'B' else f'{n:.1f} {u}'
        n /= 1024


def paginas_pdf(caminho):
    if not shutil.which('pdfinfo'):
        return None
    try:
        out = subprocess.run(['pdfinfo', caminho], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r'^Pages:\s+(\d+)', out, re.M)
    return int(m.group(1)) if m else None


def links_de(caminho):
    try:
        texto = open(caminho, encoding='utf-8', errors='replace').read()
    except OSError:
        return []
    vistos = []
    for u in URL.findall(texto):
        u = u.rstrip('.,;:!?*_')
        if u not in vistos:
            vistos.append(u)
    return vistos


def caminhos_de(descricao):
    """Pastas e arquivos locais citados na descrição (absolutos ou com ~), que existem: material de apoio."""
    texto = open(descricao, encoding='utf-8', errors='replace').read()
    achados = []
    for m in re.finditer(r'(?<![\w:/])(~?/[^\s`\'"<>()\[\]]+)', texto):
        bruto = m.group(1).rstrip('.,;:!?')
        caminho = os.path.abspath(os.path.expanduser(bruto))
        if len(caminho) > 1 and os.path.exists(caminho) and caminho not in achados:
            achados.append(caminho)
    return achados


def arquivos_de(fontes):
    if os.path.isfile(fontes):
        return [fontes]
    out = []
    for d, dirs, files in os.walk(fontes):
        dirs[:] = sorted(x for x in dirs if x not in IGNORAR_DIRS and not x.startswith('.'))
        out += [os.path.join(d, f) for f in sorted(files) if not f.startswith('.')]
    return out


def inventario(descricao, fontes):
    grupos = {'documentos': [], 'código solto': [], 'imagens': [], 'mídia (sem texto)': [], 'outros': []}
    links = []  # (url, arquivo de origem)
    for f in arquivos_de(fontes):
        ext = os.path.splitext(f)[1].lower()
        rel = os.path.relpath(f, fontes) if os.path.isdir(fontes) else os.path.basename(f)
        info = tamanho(os.path.getsize(f))
        if ext == '.pdf':
            p = paginas_pdf(f)
            info += f', {p} páginas' if p else ''
        if ext in DOCUMENTO:
            grupo = 'documentos'
        elif ext in CODIGO:
            grupo = 'código solto'
        elif ext in IMAGEM:
            grupo = 'imagens'
        elif ext in MIDIA:
            grupo = 'mídia (sem texto)'
        else:
            grupo = 'outros'
        if ext in COM_LINKS:
            achados = links_de(f)
            links += [(u, rel) for u in achados if u not in {x for x, _ in links}]
            if achados:
                info += f', {len(achados)} link' + ('s' if len(achados) > 1 else '')
        grupos[grupo].append(f'`{rel}` ({info})')
    for u in links_de(descricao):
        if u not in {x for x, _ in links}:
            links.append((u, 'descrição'))
    return grupos, links


def projeto_em(destino):
    """Descreve o build que já existe no destino (até 2 níveis abaixo): (tipo, linguagem, onde, outros) ou None.
    Com vários na mesma profundidade, descreve o primeiro e lista os outros (o prompt pergunta qual usar)."""
    if not os.path.isdir(destino):
        return None
    achados = []
    for d, dirs, files in os.walk(destino):
        prof = 0 if d == destino else os.path.relpath(d, destino).count(os.sep) + 1
        dirs[:] = [x for x in sorted(dirs) if x not in IGNORAR_DIRS and not x.startswith('.')
                   and x not in ('buildSrc', 'build-logic')] if prof < 2 else []
        tipos = [BUILD[f] for f in sorted(files) if f in BUILD]
        if tipos:
            achados.append((prof, os.path.relpath(d, destino), tipos[0]))
    if not achados:
        return None
    achados.sort()
    _, raiz, tipo = achados[0]
    outros = [r for p, r, _ in achados[1:] if p == achados[0][0]]
    base = os.path.join(destino, raiz)
    texto, exts = '', {}
    for d, dirs, files in os.walk(base):
        dirs[:] = [x for x in dirs if x not in IGNORAR_DIRS and not x.startswith('.')]
        for f in files:
            ext = os.path.splitext(f)[1]
            exts[ext] = exts.get(ext, 0) + 1
            if f.endswith(('.gradle', '.gradle.kts', '.toml')) or f == 'pom.xml':
                texto += open(os.path.join(d, f), encoding='utf-8', errors='replace').read()
    linguagem = {'Go': 'go', 'Cargo': 'rust'}.get(tipo)
    multiplataforma = any(k in texto for k in ('kotlin.multiplatform', 'kotlinMultiplatform', 'kotlin("multiplatform")'))
    if tipo == 'Gradle' and multiplataforma:
        # KMP vem antes do Android: um projeto KMP costuma ter um androidApp, mas o lab vive no código comum.
        compose = 'org.jetbrains.compose' in texto or 'composeMultiplatform' in texto
        tipo, linguagem = ('Gradle Kotlin Multiplatform com Compose', 'cmp') if compose else \
            ('Gradle Kotlin Multiplatform', 'kmp')
    elif tipo in ('Gradle', 'Maven'):
        if 'com.android.application' in texto or 'android.application' in texto:
            tipo, linguagem = f'{tipo} Android', 'kotlin'
        elif exts.get('.kt', 0) >= exts.get('.java', 0) and ('kotlin' in texto.lower() or exts.get('.kt')):
            tipo, linguagem = f'{tipo} Kotlin/JVM', 'kotlin'
        else:
            tipo, linguagem = f'{tipo} Java', 'java'
    return tipo, linguagem, 'na raiz do destino' if raiz == '.' else f'em `{raiz}/`', outros


def montar_pedido(a, descricao, fontes, destino):
    prompt = os.path.join(KIT, PROMPTS[a.tipo])
    grupos, links = inventario(descricao, fontes)
    proj = projeto_em(destino)
    linhas = [f'Siga {prompt}.', '',
              f'Descrição: {descricao}',
              f'Fontes: {fontes}',
              f'Destino: {destino}']
    if a.linguagem:
        linhas.append(f'Linguagem: {a.linguagem}')
    ajustes = list(a.ajustes or [])
    if a.plano:
        ajustes.append('me mostre o plano antes')
    if ajustes:
        linhas.append('Ajustes: ' + '; '.join(ajustes))
    linhas += ['', f'Inventário feito por scripts/novo_lab.py em {datetime.date.today():%d/%m/%Y} '
                   '(ponto de partida: confira e leia as fontes inteiras):']
    for nome, itens in grupos.items():
        if itens:
            linhas.append(f'- {nome.capitalize()} ({len(itens)}): ' + '; '.join(itens[:60])
                          + (' …' if len(itens) > 60 else ''))
    if links:
        linhas.append(f'- Links ({len(links)}):')
        linhas += [f'  - {u} (de {origem})' for u, origem in links[:100]]
    apoio = [c for c in caminhos_de(descricao) if not c.startswith(fontes)]
    if apoio:
        linhas.append(f'- Material de apoio citado na descrição ({len(apoio)}; leia o que for do tema): '
                      + '; '.join(f'`{c}`' for c in apoio))
    if not any(grupos.values()) and not links:
        linhas.append('- nenhuma fonte legível encontrada: use a descrição e pesquise as fontes primárias')
    if proj:
        detalhe, lingua, onde, outros = proj
        linhas.append(f'- Destino já tem um projeto {detalhe} {onde}: veja PROMPT_SOFTWARE.md §1.4.')
        if outros:
            linhas.append('  Há outros projetos no mesmo nível (pergunte qual usar): '
                          + ', '.join(f'`{o}/`' for o in outros))
        if a.linguagem and lingua and a.linguagem != lingua and 'Android' not in detalhe:
            linhas.append(f'  Atenção: a linguagem pedida ({a.linguagem}) difere da do projeto ({lingua}).')
    elif os.path.isdir(destino) and os.listdir(destino):
        linhas.append('- Destino existe, tem arquivos e não é um projeto de build.')
    else:
        linhas.append('- Destino novo ou vazio.')
    return '\n'.join(linhas) + '\n', proj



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
    ap.add_argument('descricao', help='arquivo com a descrição do projeto de estudo')
    ap.add_argument('fontes', help='pasta com as fontes, ou um arquivo (documento ou lista de links)')
    ap.add_argument('destino', help='onde criar o laboratório (pode já ser um projeto)')
    ap.add_argument('--linguagem', choices=LINGUAGENS, help='linguagem do projeto (kmp/cmp = Kotlin Multiplatform sem/com Compose); sem ela, o prompt decide '
                         'pelas evidências (padrão kotlin)')
    ap.add_argument('--tipo', choices=list(PROMPTS), default='auto',
                    help='qual prompt seguir: auto (padrão) e software = PROMPT_SOFTWARE.md, que classifica e encaminha; '
                         'android = PROMPT.md; backend = PROMPT_BACKEND.md')
    ap.add_argument('--ajustes', action='append', metavar='TEXTO',
                    help='um ajuste do prompt (repita a opção para vários)')
    ap.add_argument('--plano', action='store_true', help='acrescenta o ajuste "me mostre o plano antes": o assistente para no plano e espera')
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument('--imprimir', action='store_true', help='só imprime o pedido: não cria o destino nem abre o Claude Code')
    modo.add_argument('--copiar', action='store_true', help='imprime e copia o pedido (pbcopy/wl-copy/xclip); não abre o Claude Code')
    ap.add_argument('--claude-arg', action='append', default=[], metavar='ARG',
                    help='argumento extra para o claude, repetível (use =: --claude-arg=--model --claude-arg=opus)')
    a = ap.parse_args()

    descricao = os.path.abspath(os.path.expanduser(a.descricao))
    fontes = os.path.abspath(os.path.expanduser(a.fontes))
    destino = os.path.abspath(os.path.expanduser(a.destino))
    if not os.path.isfile(descricao):
        erro(f'descrição não encontrada (precisa ser um arquivo): {descricao}')
    if not os.path.exists(fontes):
        erro(f'fontes não encontradas: {fontes}')
    if os.path.isfile(destino):
        erro(f'destino é um arquivo; passe uma pasta: {destino}')
    if not os.path.isdir(os.path.dirname(destino)):
        erro(f'a pasta-mãe do destino não existe: {os.path.dirname(destino)}')
    if destino == KIT or destino.startswith(KIT + os.sep):
        erro('o destino não pode ficar dentro do kit')

    pedido, _ = montar_pedido(a, descricao, fontes, destino)

    if a.imprimir:
        print(pedido, end='')
        return
    if a.copiar:
        copiador = shutil.which('pbcopy') or shutil.which('wl-copy') or shutil.which('xclip')
        if not copiador:
            erro('nenhum pbcopy/wl-copy/xclip no PATH; use --imprimir')
        cmd = [copiador] + (['-selection', 'clipboard'] if copiador.endswith('xclip') else [])
        subprocess.run(cmd, input=pedido, text=True, check=True)
        print(pedido, end='')
        print(f'\n📋 pedido copiado. Abra o Claude Code em {destino} e cole.')
        return

    claude = shutil.which('claude')
    if not claude:
        print(pedido, end='')
        erro('claude não está no PATH: cole o pedido acima no seu assistente (ou use --copiar)')
    os.makedirs(destino, exist_ok=True)
    dirs = [KIT, fontes if os.path.isdir(fontes) else os.path.dirname(fontes), os.path.dirname(descricao)]
    dirs += [c if os.path.isdir(c) else os.path.dirname(c) for c in caminhos_de(descricao)]
    dirs = [d for i, d in enumerate(dirs)
            if d not in dirs[:i] and d != destino and not d.startswith(destino + os.sep)]
    print(pedido)
    print(f'▶ abrindo o Claude Code em {destino}')
    sys.stdout.flush()
    # O pedido vem antes das opções: --add-dir aceita vários valores e engoliria o texto.
    args = [claude, pedido] + [x for d in dirs for x in ('--add-dir', d)] + a.claude_arg
    os.chdir(destino)
    os.execv(claude, args)


if __name__ == '__main__':
    main()
