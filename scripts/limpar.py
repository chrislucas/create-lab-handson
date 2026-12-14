#!/usr/bin/env python3
"""
Analisa o que pode ser limpo depois de criar ou estudar um lab e deixa VOCÊ escolher o que limpar.

Duas frentes:
  Disco    builds dos labs, scratchpads antigos do Claude Code, caches do Gradle/Kotlin Native/Go,
           caches de apps, logs, imagens Android sem AVD, simuladores iOS indisponíveis, Docker.
  Memória  daemons do Gradle parados, daemons do Kotlin, VMs do colima sem containers. Liberar memória
           também encolhe a swap, que no macOS ocupa o MESMO disco (swap cheia = disco cheio).

Nada é apagado nem encerrado sem você escolher os números e confirmar. Antes de cada ação, a condição é
conferida de novo (ex.: o daemon continua parado). O que está em uso aparece em "Não dá para limpar agora",
com o motivo.

Uso:
  limpar.py                       analisa, mostra a lista e pergunta o que limpar
  limpar.py --listar              só analisa e mostra (não pergunta, não muda nada)
  limpar.py --apenas gradle,processos
                                  só essas categorias: builds, claude, gradle, kotlin, go, caches,
                                  android, ios, docker, processos
  limpar.py --repo DIR [--repo DIR2]
                                  onde procurar builds de labs (padrão: a pasta acima do kit)
  limpar.py --manter-konan N      versões do Kotlin/Native a manter, as mais novas (padrão: 2)

Na pergunta: "1 3 5-7" escolhe itens; "s" escolhe todos os de risco "seguro"; Enter ou "q" sai.

Saída: 0 tudo certo (ou nada escolhido) · 1 alguma ação falhou · 2 argumento inválido.
Documentação completa: scripts/README.md, seção limpar.py.
"""
import argparse
import glob
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Callable, List, Optional

HOME = os.path.expanduser('~')
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAC = platform.system() == 'Darwin'
GRADLE_HOME = os.environ.get('GRADLE_USER_HOME') or os.path.join(HOME, '.gradle')
CATEGORIAS = ['builds', 'claude', 'gradle', 'kotlin', 'go', 'caches', 'android', 'ios', 'docker', 'processos']
TTY = sys.stdout.isatty()


# ---------------------------------------------------------------- utilidades

def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if TTY else texto


def humano(n: int) -> str:
    for unidade, base in (('GB', 1 << 30), ('MB', 1 << 20), ('KB', 1 << 10)):
        if n >= base:
            return f'{n / base:.1f} {unidade}'.replace('.', ',')
    return f'{n} B'


def curto(p: str) -> str:
    return '~' + p[len(HOME):] if p.startswith(HOME + os.sep) else p


def rodar(cmd, timeout=60) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return ''


def tem(prog: str) -> bool:
    return shutil.which(prog) is not None


def tamanhos(caminhos: List[str]) -> dict:
    """Tamanho real em disco (du -sk), numa chamada por lote."""
    res = {}
    existentes = [p for p in caminhos if os.path.lexists(p)]
    for i in range(0, len(existentes), 200):
        lote = existentes[i:i + 200]
        for linha in rodar(['du', '-sk'] + lote, timeout=600).splitlines():
            kb, _, p = linha.partition('\t')
            if kb.isdigit():
                res[p] = int(kb) * 1024
    return res


def tamanho(p: str) -> int:
    return tamanhos([p]).get(p, 0)


def chave_versao(v: str):
    return [int(x) if x.isdigit() else -1 for x in re.split(r'[.\-]', v)]


def idade(etime: str) -> str:
    """etime do ps ([[dd-]hh:]mm:ss) → 'há 2d 3h'."""
    dias, _, resto = etime.strip().rpartition('-')
    partes = [int(x) for x in resto.split(':')]
    while len(partes) < 3:
        partes.insert(0, 0)
    d, h, m = int(dias or 0), partes[0], partes[1]
    if d:
        return f'há {d}d {h}h'
    if h:
        return f'há {h}h {m}min'
    return f'há {m}min'


def ha(segundos: float) -> str:
    h = segundos / 3600
    if h < 1:
        return 'há menos de 1h'
    if h < 48:
        return f'há {h:.0f}h'
    return f'há {h / 24:.0f} dias'


def espaco_livre() -> int:
    return shutil.disk_usage('/').free


def swap() -> Optional[tuple]:
    if not MAC:
        return None
    s = rodar(['sysctl', 'vm.swapusage'])
    m = re.search(r'total = ([\d.]+)M\s+used = ([\d.]+)M', s)
    return (float(m.group(1)) * (1 << 20), float(m.group(2)) * (1 << 20)) if m else None


def ram() -> int:
    if MAC:
        s = rodar(['sysctl', '-n', 'hw.memsize']).strip()
        return int(s) if s.isdigit() else 0
    try:
        return os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
    except (ValueError, OSError):
        return 0


RAIZES_PERMITIDAS: List[str] = [HOME]


def apagar(p: str):
    """Apaga só dentro das raízes permitidas e nunca a própria raiz."""
    link = os.path.islink(p)
    # Um link é julgado (e apagado) pelo lugar onde está, nunca pelo alvo.
    real = os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p)) if link else os.path.realpath(p)
    if not any(real.startswith(os.path.realpath(r) + os.sep) for r in RAIZES_PERMITIDAS):
        raise RuntimeError(f'recusado: {p} está fora das pastas permitidas')
    if link or os.path.isfile(real):
        os.remove(real)
    elif os.path.isdir(real):
        shutil.rmtree(real)


def apagar_varios(caminhos):
    def acao():
        for p in caminhos:
            apagar(p)
    return acao


def encerrar(pid: int, condicao: Optional[Callable[[], Optional[str]]] = None):
    """SIGTERM e espera até 15 s. condicao() devolve um motivo para NÃO encerrar (re-checagem)."""
    def acao():
        if condicao:
            motivo = condicao()
            if motivo:
                raise RuntimeError(motivo)
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        for _ in range(30):
            time.sleep(0.5)
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            if rodar(['ps', '-o', 'stat=', '-p', str(pid)]).strip().startswith('Z'):
                return  # já saiu; só falta o processo pai recolher o código de saída
        raise RuntimeError(f'pid {pid} não saiu em 15 s (continua rodando)')
    return acao


def comando(cmd):
    def acao():
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1:] or f'saída {r.returncode}')
    return acao


# ---------------------------------------------------------------- modelo

@dataclass
class Item:
    categoria: str
    frente: str            # 'disco' | 'memoria'
    titulo: str
    tamanho: int
    risco: str             # 'seguro' | 'atenção'
    nota: str
    acao: Callable[[], None]
    detalhes: List[str] = field(default_factory=list)
    numero: int = 0


@dataclass
class Contexto:
    itens: List[Item] = field(default_factory=list)
    bloqueados: List[str] = field(default_factory=list)
    info: List[str] = field(default_factory=list)
    abertos: set = field(default_factory=set)        # arquivos abertos (lsof)
    processos: list = field(default_factory=list)    # (pid, etime, rss, cmd)
    memoria: dict = field(default_factory=dict)      # pid → bytes (inclui comprimido/swap no macOS)
    gradle_status: dict = field(default_factory=dict)  # pid → IDLE/BUSY/...
    gradle_dirs: dict = field(default_factory=dict)  # pid → projeto do último build

    def em_uso(self, prefixo: str) -> bool:
        pref = os.path.realpath(prefixo) + os.sep
        return any(a.startswith(pref) for a in self.abertos)

    def algum_build_rodando(self) -> bool:
        return any(s == 'BUSY' for s in self.gradle_status.values())


def carregar_processos(ctx: Contexto):
    for linha in rodar(['ps', '-axww', '-o', 'pid=,etime=,rss=,command=']).splitlines():
        partes = linha.split(None, 3)
        if len(partes) == 4 and partes[0].isdigit():
            ctx.processos.append((int(partes[0]), partes[1], int(partes[2]) * 1024, partes[3]))
    if MAC:
        # MEM do top inclui a parte comprimida/na swap; o RSS do ps não.
        for linha in rodar(['top', '-l', '1', '-o', 'mem', '-n', '600', '-stats', 'pid,mem'], timeout=30).splitlines():
            m = re.match(r'\s*(\d+)\s+(\d+(?:\.\d+)?)([BKMG])', linha)
            if m:
                mult = {'B': 1, 'K': 1 << 10, 'M': 1 << 20, 'G': 1 << 30}[m.group(3)]
                ctx.memoria[int(m.group(1))] = int(float(m.group(2)) * mult)
    for pid, _, rss, _ in ctx.processos:
        ctx.memoria.setdefault(pid, rss)


def carregar_abertos(ctx: Contexto):
    for linha in rodar(['lsof', '-n', '-P', '-Fn'], timeout=120).splitlines():
        if linha.startswith('n/'):
            ctx.abertos.add(linha[1:])


# ---------------------------------------------------------------- coletores: disco

PODAR = {'.git', 'node_modules', 'build', '.gradle', '.kotlin', 'target', '.idea', '.venv', 'venv', '__pycache__'}


def col_builds(ctx: Contexto, repos: List[str]):
    candidatos, raizes = [], set()
    for repo in repos:
        for d, subdirs, arquivos in os.walk(repo):
            nomes = set(arquivos)
            gradle = nomes & {'settings.gradle', 'settings.gradle.kts', 'build.gradle', 'build.gradle.kts'}
            if nomes & {'settings.gradle', 'settings.gradle.kts'} or 'Cargo.toml' in nomes:
                raizes.add(d)
            filhos = []
            if gradle:
                filhos += ['build', '.gradle', '.kotlin']
            if 'Cargo.toml' in nomes:
                filhos.append('target')
            for f in filhos:
                if f in subdirs:
                    candidatos.append(os.path.join(d, f))
            subdirs[:] = [s for s in subdirs if s not in PODAR]
    if not candidatos:
        return
    ocupados = [ctx.gradle_dirs[p] for p, s in ctx.gradle_status.items() if s == 'BUSY' and p in ctx.gradle_dirs]
    tam = tamanhos(candidatos)
    projetos = {}
    for c in candidatos:
        donos = [r for r in raizes if c.startswith(r + os.sep)]
        raiz = max(donos, key=len) if donos else os.path.dirname(c)
        projetos.setdefault(raiz, []).append(c)
    livres, total, detalhes = [], 0, []
    for raiz, dirs in sorted(projetos.items(), key=lambda kv: -sum(tam.get(x, 0) for x in kv[1])):
        t = sum(tam.get(x, 0) for x in dirs)
        if any(o == raiz or o.startswith(raiz + os.sep) or raiz.startswith(o + os.sep) for o in ocupados):
            ctx.bloqueados.append(f'Builds de {curto(raiz)} ({humano(t)}): um build está rodando nesse projeto agora.')
            continue
        if t < (1 << 20):
            continue
        livres += dirs
        total += t
        detalhes.append(f'{humano(t):>9}  {curto(raiz)}')
    if livres:
        mais = f' (+{len(detalhes) - 8} projetos)' if len(detalhes) > 8 else ''
        ctx.itens.append(Item('builds', 'disco', f'Builds dos labs: build/, .gradle/, .kotlin/, target/ em {len(detalhes)} projetos',
                              total, 'seguro', 'o próximo build de cada projeto recompila do zero.',
                              apagar_varios(livres), detalhes[:8] + ([mais.strip()] if mais else [])))


def col_claude(ctx: Contexto):
    base = f'/private/tmp/claude-{os.getuid()}' if MAC else f'/tmp/claude-{os.getuid()}'
    if not os.path.isdir(base):
        return
    RAIZES_PERMITIDAS.append(base)
    agora = time.time()
    sessoes = [p for p in glob.glob(os.path.join(base, 's', '*')) if os.path.isdir(p)]
    tam = tamanhos(sessoes)
    antigas, total, detalhes = [], 0, []
    for sess in sorted(sessoes, key=lambda x: -tam.get(x, 0)):
        t = tam.get(sess, 0)
        if t < (1 << 20):
            continue
        idade_s = agora - mais_recente(sess)
        if idade_s < 24 * 3600:
            ctx.bloqueados.append(f'Scratchpad do Claude {curto(sess)} ({humano(t)}): alterado {ha(idade_s)}, talvez de uma sessão ativa.')
            continue
        antigas.append(sess)
        total += t
        detalhes.append(f'{humano(t):>9}  {curto(sess)} (sem alteração {ha(idade_s)})')
    if antigas:
        mais = [f'(+{len(detalhes) - 8} sessões)'] if len(detalhes) > 8 else []
        ctx.itens.append(Item('claude', 'disco', f'Scratchpads de {len(antigas)} sessões antigas do Claude Code', total, 'atenção',
                              'sem alteração há mais de 24h. Se um lab ficou pela metade, a solução dele pode estar aqui.',
                              apagar_varios(antigas), detalhes[:8] + mais))


def mais_recente(raiz: str) -> float:
    m = os.path.getmtime(raiz)
    for d, _, arquivos in os.walk(raiz):
        for a in arquivos:
            try:
                m = max(m, os.lstat(os.path.join(d, a)).st_mtime)
            except OSError:
                pass
    return m


def gradle_binario(versao: str) -> Optional[str]:
    achados = glob.glob(os.path.join(GRADLE_HOME, 'wrapper', 'dists', f'gradle-{versao}-*', '*', f'gradle-{versao}', 'bin', 'gradle'))
    return achados[0] if achados else None


def carregar_gradle(ctx: Contexto):
    """Status (IDLE/BUSY) e projeto de cada daemon do Gradle."""
    versoes = {}
    for pid, _, _, cmd in ctx.processos:
        m = re.search(r'GradleDaemon (\S+)\s*$', cmd)
        if m and 'org.gradle.launcher.daemon' in cmd:
            versoes.setdefault(m.group(1), []).append(pid)
    for v, pids in versoes.items():
        binario = gradle_binario(v)
        if binario:
            for linha in rodar([binario, '--status'], timeout=60).splitlines():
                m = re.match(r'\s*(\d+)\s+([A-Z]+)', linha)
                if m:
                    ctx.gradle_status[int(m.group(1))] = m.group(2)
        for pid in pids:
            ctx.gradle_status.setdefault(pid, '?')
            log = os.path.join(GRADLE_HOME, 'daemon', v, f'daemon-{pid}.out.log')
            try:
                with open(log, 'rb') as f:
                    f.seek(max(0, os.path.getsize(log) - 2_000_000))
                    achados = re.findall(rb'currentDir=([^},\s]+)', f.read())
                if achados:
                    ctx.gradle_dirs[pid] = achados[-1].decode(errors='replace')
            except OSError:
                pass
    return versoes


def col_gradle(ctx: Contexto, versoes_rodando: dict, repos: List[str]):
    caches = os.path.join(GRADLE_HOME, 'caches')
    if not os.path.isdir(caches):
        return
    bc = os.path.join(caches, 'build-cache-1')
    if os.path.isdir(bc):
        t = tamanho(bc)
        if t > (50 << 20):
            ctx.itens.append(Item('gradle', 'disco', 'Cache de build do Gradle (build-cache-1)', t, 'seguro',
                                  'saídas de tarefas reaproveitáveis; o próximo build de cada projeto recompila tudo.',
                                  apagar_varios([bc]), [curto(bc)]))
    versoes = sorted([d for d in os.listdir(caches) if re.fullmatch(r'\d+\.\d+(\.\d+)?(-[\w.]+)?', d)], key=chave_versao)
    usadas = versoes_dos_wrappers(repos)
    mais_nova = versoes[-1] if versoes else None
    for v in versoes:
        dirs = [os.path.join(caches, v)] + glob.glob(os.path.join(GRADLE_HOME, 'wrapper', 'dists', f'gradle-{v}-*'))
        t = sum(tamanhos(dirs).values())
        if v in versoes_rodando:
            pids = ', '.join(map(str, versoes_rodando[v]))
            if v == mais_nova:
                tr = os.path.join(caches, v, 'transforms')
                if os.path.isdir(tr):
                    ctx.bloqueados.append(f'Transforms do Gradle {v} ({humano(tamanho(tr))}): há daemons dessa versão rodando (pids {pids}). '
                                          'Encerre-os (seção Memória) e rode de novo.')
            else:
                ctx.bloqueados.append(f'Gradle {v} ({humano(t)}): há daemons dessa versão rodando (pids {pids}).')
            continue
        if v == mais_nova:
            tr = os.path.join(caches, v, 'transforms')
            if os.path.isdir(tr):
                tt = tamanho(tr)
                if tt > (500 << 20):
                    ctx.itens.append(Item('gradle', 'disco', f'Transforms do Gradle {v} (a versão mais nova)', tt, 'atenção',
                                          'dependências já processadas (dex, jars instrumentados). Nenhum daemon dessa versão roda agora; '
                                          'o próximo build Android refaz tudo e demora vários minutos.', apagar_varios([tr]), [curto(tr)]))
            continue
        n = usadas.get(v, 0)
        risco, nota = ('seguro', 'nenhum projeto procurado usa esta versão.') if n == 0 else \
            ('atenção', f'{n} projeto(s) usam esta versão: no próximo build o Gradle baixa de novo (~150 MB) e recria o cache.')
        ctx.itens.append(Item('gradle', 'disco', f'Gradle {v}: cache da versão e distribuição do wrapper', t, risco, nota,
                              apagar_varios(dirs), [curto(d) for d in dirs]))
    # logs de daemons que já não rodam
    vivos = {pid for pids in versoes_rodando.values() for pid in pids}
    logs = [l for l in glob.glob(os.path.join(GRADLE_HOME, 'daemon', '*', '*.log'))
            if not any(f'daemon-{p}.out.log' in l for p in vivos)]
    t = sum(os.path.getsize(l) for l in logs if os.path.exists(l))
    if t > (20 << 20):
        ctx.itens.append(Item('gradle', 'disco', f'Logs de daemons do Gradle já encerrados ({len(logs)} arquivos)', t, 'seguro',
                              'só registros antigos.', apagar_varios(logs), [curto(os.path.join(GRADLE_HOME, 'daemon'))]))


def versoes_dos_wrappers(repos: List[str]) -> dict:
    usadas = {}
    for repo in repos:
        for d, subdirs, arquivos in os.walk(repo):
            if 'gradle-wrapper.properties' in arquivos:
                try:
                    texto = open(os.path.join(d, 'gradle-wrapper.properties'), encoding='utf-8').read()
                    m = re.search(r'gradle-([\d.]+(?:-[\w.]+)?)-(?:bin|all)\.zip', texto)
                    if m:
                        usadas[m.group(1)] = usadas.get(m.group(1), 0) + 1
                except OSError:
                    pass
            subdirs[:] = [s for s in subdirs if s not in PODAR]
    return usadas


def col_kotlin_native(ctx: Contexto, manter: int):
    base = os.path.join(HOME, '.konan')
    pre = sorted(glob.glob(os.path.join(base, 'kotlin-native-prebuilt-*')),
                 key=lambda p: chave_versao(p.rsplit('-', 1)[-1]))
    if len(pre) <= manter:
        return
    for p in pre[:len(pre) - manter]:
        v = p.rsplit('-', 1)[-1]
        t = tamanho(p)
        if ctx.em_uso(p):
            ctx.bloqueados.append(f'Kotlin/Native {v} ({humano(t)}): em uso por um processo agora.')
            continue
        ctx.itens.append(Item('kotlin', 'disco', f'Kotlin/Native {v} (mantém as {manter} versões mais novas)', t, 'seguro',
                              'um projeto KMP com esta versão baixa de novo (~1 GB) no próximo build iOS/nativo.',
                              apagar_varios([p]), [curto(p)]))


def col_go(ctx: Contexto):
    if not tem('go'):
        return
    cache = rodar(['go', 'env', 'GOCACHE']).strip()
    if cache and os.path.isdir(cache):
        t = tamanho(cache)
        if t > (100 << 20):
            ctx.itens.append(Item('go', 'disco', 'Cache de compilação do Go (go clean -cache)', t, 'seguro',
                                  'o próximo go build/test recompila.', comando(['go', 'clean', '-cache']), [curto(cache)]))
    mod = rodar(['go', 'env', 'GOMODCACHE']).strip()
    if mod and os.path.isdir(mod):
        t = tamanho(mod)
        if t > (500 << 20):
            ctx.itens.append(Item('go', 'disco', 'Módulos baixados do Go (go clean -modcache)', t, 'atenção',
                                  'cada projeto Go baixa as dependências de novo (precisa de rede).',
                                  comando(['go', 'clean', '-modcache']), [curto(mod)]))


def processo_rodando(trecho: str, ctx: Contexto) -> bool:
    return any(trecho in cmd for _, _, _, cmd in ctx.processos)


def col_caches(ctx: Contexto):
    if not MAC:
        return
    lib = os.path.join(HOME, 'Library')
    # (padrão, título, risco, nota, processo que impede)
    conhecidos = [
        ('Caches/trivy', 'Banco de vulnerabilidades do trivy', 'seguro', 'baixa de novo no próximo scan.', None),
        ('Caches/ms-playwright', 'Navegadores do Playwright', 'seguro', 'baixa de novo com `npx playwright install`.', None),
        ('Caches/pip', 'Cache do pip', 'seguro', 'pacotes baixam de novo.', None),
        ('Caches/Homebrew', 'Downloads do Homebrew', 'seguro', 'instaladores já usados.', None),
        ('Caches/*.ShipIt', 'Atualizações já baixadas de apps', 'seguro', 'o app baixa a próxima quando houver.', None),
        ('Caches/JetBrains', 'Caches e índices dos IDEs JetBrains', 'atenção', 'o IDE reindexa os projetos ao abrir (alguns minutos).',
         'JetBrains'),
        ('Logs/Google', 'Logs do Android Studio', 'seguro', 'só registros.', None),
        ('Logs/JetBrains', 'Logs dos IDEs JetBrains', 'seguro', 'só registros.', None),
        ('Developer/Xcode/DerivedData', 'DerivedData do Xcode', 'seguro', 'o próximo build Xcode recompila.', 'Xcode.app'),
    ]
    npm = os.path.join(HOME, '.npm', '_cacache')
    for padrao, titulo, risco, nota, impede in conhecidos:
        dirs = [d for d in glob.glob(os.path.join(lib, padrao)) if os.path.isdir(d)]
        if not dirs:
            continue
        t = sum(tamanhos(dirs).values())
        if t < (50 << 20):
            continue
        if impede and processo_rodando(impede, ctx):
            ctx.bloqueados.append(f'{titulo} ({humano(t)}): o app está aberto. Feche-o e rode de novo.')
            continue
        ctx.itens.append(Item('caches', 'disco', titulo, t, risco, nota, apagar_varios(dirs), [curto(d) for d in dirs[:4]]))
    if os.path.isdir(npm):
        t = tamanho(npm)
        if t > (100 << 20):
            ctx.itens.append(Item('caches', 'disco', 'Cache do npm', t, 'seguro', 'pacotes baixam de novo.',
                                  apagar_varios([npm]), [curto(npm)]))
    # Android Studio: caches e configurações de versões antigas
    for sub, titulo, risco, nota in (
            ('Caches/Google', 'Caches de versões antigas do Android Studio', 'seguro', 'a versão atual não usa.'),
            ('Application Support/Google', 'Configurações de versões antigas do Android Studio', 'atenção',
             'configurações e plugins da versão antiga; a atual já importou o que precisava.')):
        versoes = sorted(glob.glob(os.path.join(lib, sub, 'AndroidStudio*')), key=lambda p: chave_versao(re.sub(r'\D+', '.', os.path.basename(p)).strip('.')))
        antigas = versoes[:-1]
        if antigas:
            t = sum(tamanhos(antigas).values())
            if t > (50 << 20):
                ctx.itens.append(Item('caches', 'disco', titulo, t, risco, f'{nota} Mantém {os.path.basename(versoes[-1])}.',
                                      apagar_varios(antigas), [curto(a) for a in antigas]))


def sdks_android(repos: List[str]) -> List[str]:
    """Todos os SDKs achados: variáveis de ambiente, caminhos padrão e o sdk.dir dos local.properties."""
    cands = [os.environ.get('ANDROID_HOME'), os.environ.get('ANDROID_SDK_ROOT'),
             os.path.join(HOME, 'Library', 'Android', 'sdk'), os.path.join(HOME, 'Android', 'Sdk')]
    for repo in repos:
        for d, subdirs, arquivos in os.walk(repo):
            if 'local.properties' in arquivos:
                try:
                    m = re.search(r'^sdk\.dir=(.+)$', open(os.path.join(d, 'local.properties'), encoding='utf-8').read(), re.M)
                    if m:
                        cands.append(m.group(1).strip().replace('\\:', ':'))
                except OSError:
                    pass
            subdirs[:] = [x for x in subdirs if x not in PODAR]
    vistos = []
    for c in cands:
        if c and os.path.isdir(os.path.join(c, 'platforms')):
            r = os.path.realpath(c)
            if r not in vistos:
                vistos.append(r)
    return vistos


def col_android(ctx: Contexto, repos: List[str]):
    avd_dir = os.environ.get('ANDROID_AVD_HOME') or os.path.join(HOME, '.android', 'avd')
    rodando = {m.group(1) for _, _, _, cmd in ctx.processos for m in [re.search(r'-avd (\S+)', cmd)] if m and 'qemu' in cmd}
    for avd in glob.glob(os.path.join(avd_dir, '*.avd')):
        nome = os.path.basename(avd)[:-4]
        snaps = os.path.join(avd, 'snapshots')
        if os.path.isdir(snaps):
            t = tamanho(snaps)
            if t < (100 << 20):
                continue
            if nome in rodando:
                ctx.bloqueados.append(f'Snapshots do AVD {nome} ({humano(t)}): o emulador está ligado.')
                continue
            ctx.itens.append(Item('android', 'disco', f'Snapshots (Quick Boot) do AVD {nome}', t, 'seguro',
                                  'o próximo boot desse emulador é a frio (mais lento uma vez).', apagar_varios([snaps]), [curto(snaps)]))
    sdks = sdks_android(repos)
    if not sdks:
        ctx.info.append('SDK Android não encontrado: exporte ANDROID_HOME para analisar imagens de sistema e NDKs.')
        return
    # caminhos relativos ao SDK (system-images/android-36/…/arm64-v8a); vale para qualquer SDK que tenha a imagem
    sysdirs = set()
    for cfg in glob.glob(os.path.join(avd_dir, '*.avd', 'config.ini')):
        for linha in open(cfg, encoding='utf-8', errors='replace'):
            if linha.startswith('image.sysdir'):
                sysdirs.add(os.path.normpath(linha.split('=', 1)[1].strip()))
    for sdk in sdks:
        col_sdk(ctx, sdk, sysdirs, repos, len(sdks) > 1)


def col_sdk(ctx: Contexto, sdk: str, sysdirs: set, repos: List[str], varios: bool):
    onde = f' em {curto(sdk)}' if varios else ''
    usadas = {os.path.normpath(os.path.join(sdk, s)) for s in sysdirs}
    for img in glob.glob(os.path.join(sdk, 'system-images', '*', '*')):
        abis = [a for a in glob.glob(os.path.join(img, '*')) if os.path.isdir(a)]
        if any(os.path.normpath(a) in usadas for a in abis):
            continue
        t = tamanho(img)
        rotulo = os.path.relpath(img, os.path.join(sdk, 'system-images'))
        if t < (1 << 20):
            ctx.itens.append(Item('android', 'disco', f'Pasta vazia de imagem de sistema {rotulo}{onde}', t, 'seguro',
                                  'sobra de uma instalação incompleta.', apagar_varios([img]), [curto(img)]))
        else:
            ctx.itens.append(Item('android', 'disco', f'Imagem de sistema {rotulo}{onde} (nenhum AVD usa)', t, 'atenção',
                                  'para criar um AVD com ela, o Studio baixa de novo.', apagar_varios([img]), [curto(img)]))
    ndks = sorted(glob.glob(os.path.join(sdk, 'ndk', '*')), key=lambda p: chave_versao(os.path.basename(p)))
    if len(ndks) > 1:
        referidas = set()
        for repo in repos:
            for d, subdirs, arquivos in os.walk(repo):
                for a in arquivos:
                    if a.endswith(('.gradle.kts', '.gradle', '.toml', '.properties')):
                        try:
                            referidas |= set(re.findall(r'\b(\d+\.\d+\.\d{5,})\b', open(os.path.join(d, a), encoding='utf-8', errors='replace').read()))
                        except OSError:
                            pass
                subdirs[:] = [s for s in subdirs if s not in PODAR]
        for n in ndks[:-1]:
            v = os.path.basename(n)
            if v in referidas:
                ctx.info.append(f'NDK {v}: mantido, um projeto procurado o referencia.')
                continue
            ctx.itens.append(Item('android', 'disco', f'NDK {v}{onde} (há um mais novo; nenhum projeto procurado o referencia)', tamanho(n),
                                  'atenção', 'um projeto de fora das pastas procuradas pode usá-lo; o Gradle baixa de novo se precisar.',
                                  apagar_varios([n]), [curto(n)]))


def col_ios(ctx: Contexto):
    if not (MAC and tem('xcrun')):
        return
    try:
        dados = json.loads(rodar(['xcrun', 'simctl', 'list', 'devices', 'unavailable', '-j'], timeout=60) or '{}')
    except json.JSONDecodeError:
        return
    udids = [d['udid'] for lst in dados.get('devices', {}).values() for d in lst]
    if not udids:
        return
    base = os.path.join(HOME, 'Library', 'Developer', 'CoreSimulator', 'Devices')
    t = sum(tamanhos([os.path.join(base, u) for u in udids]).values())
    ctx.itens.append(Item('ios', 'disco', f'Simuladores iOS indisponíveis ({len(udids)}, de runtimes já removidos)', t, 'seguro',
                          'não abrem mais; `xcrun simctl delete unavailable`.', comando(['xcrun', 'simctl', 'delete', 'unavailable'])))


def col_docker(ctx: Contexto):
    if not tem('docker'):
        return
    saida = rodar(['docker', 'system', 'df', '--format', '{{.Type}}\t{{.Reclaimable}}'], timeout=15)
    if not saida:
        ctx.info.append('Docker: sem daemon ativo (colima parado?). Imagens e cache de build não foram analisados.')
        return
    for linha in saida.splitlines():
        tipo, _, recl = linha.partition('\t')
        m = re.match(r'([\d.]+)\s*([kMGT]?B)', recl)
        if not m:
            continue
        n = int(float(m.group(1)) * {'B': 1, 'kB': 1e3, 'MB': 1e6, 'GB': 1e9, 'TB': 1e12}[m.group(2)])
        if n < (100 << 20):
            continue
        if tipo == 'Build Cache':
            ctx.itens.append(Item('docker', 'disco', 'Cache de build do Docker', n, 'seguro', 'o próximo docker build refaz as camadas.',
                                  comando(['docker', 'builder', 'prune', '-af'])))
        elif tipo == 'Images':
            ctx.itens.append(Item('docker', 'disco', 'Imagens Docker sem nenhum container', n, 'atenção',
                                  'imagens de labs (ex.: banco, API) precisam ser reconstruídas ou baixadas de novo.',
                                  comando(['docker', 'image', 'prune', '-af'])))
    ctx.info.append('Docker: volumes (dados de bancos) nunca são oferecidos aqui; use `docker volume ls` e apague à mão.')


# ---------------------------------------------------------------- coletores: memória

def col_processos(ctx: Contexto, versoes_rodando: dict):
    tratados = set()
    for v, pids in sorted(versoes_rodando.items()):
        for pid in pids:
            tratados.add(pid)
            st = ctx.gradle_status.get(pid, '?')
            etime = next((e for p, e, _, _ in ctx.processos if p == pid), '0:00')
            proj = curto(ctx.gradle_dirs.get(pid, '?'))
            titulo = f'Daemon Gradle {v} (pid {pid}, {idade(etime)}) — último projeto: {proj}'
            mem = ctx.memoria.get(pid, 0)
            if st == 'BUSY':
                ctx.bloqueados.append(f'{titulo} ({humano(mem)}): está compilando agora.')
                continue

            def ainda_parado(pid=pid, v=v):
                b = gradle_binario(v)
                if not b:
                    return None
                for linha in rodar([b, '--status']).splitlines():
                    m = re.match(r'\s*(\d+)\s+([A-Z]+)', linha)
                    if m and int(m.group(1)) == pid and m.group(2) == 'BUSY':
                        return f'o daemon {pid} começou um build; não encerrado'
                return None
            risco, nota = ('seguro', 'parado; o próximo build inicia outro daemon (alguns segundos).') if st == 'IDLE' else \
                ('atenção', 'não consegui ver se está parado (sem a distribuição dessa versão); um build em andamento falharia.')
            ctx.itens.append(Item('processos', 'memoria', titulo, mem, risco, nota, encerrar(pid, ainda_parado)))
    algum_build = ctx.algum_build_rodando()
    for pid, etime, _, cmd in ctx.processos:
        if 'org.jetbrains.kotlin.daemon.KotlinCompileDaemon' not in cmd:
            continue
        tratados.add(pid)
        m = re.search(r'kotlin-daemon-(?:embeddable|client)[/-]([\d.]+[\w\-]*?)[/.]', cmd)
        v = m.group(1) if m else '?'

        def sem_build():
            carregar = Contexto()
            carregar_processos(carregar)
            carregar_gradle(carregar)
            return 'um build Gradle começou; não encerrado' if carregar.algum_build_rodando() else None
        risco, nota = ('atenção', 'há um build Gradle rodando agora; ele pode estar usando este daemon.') if algum_build else \
            ('seguro', 'nenhum build rodando; o próximo build Kotlin inicia outro.')
        ctx.itens.append(Item('processos', 'memoria', f'Daemon do compilador Kotlin {v} (pid {pid}, {idade(etime)})',
                              ctx.memoria.get(pid, 0), risco, nota, encerrar(pid, sem_build)))
    col_colima(ctx)
    for pid, _, _, cmd in ctx.processos:
        m = re.search(r'-avd (\S+)', cmd)
        if m and 'qemu' in cmd:
            tratados.add(pid)
            ctx.info.append(f'Emulador {m.group(1)} ligado (pid {pid}, {humano(ctx.memoria.get(pid, 0))}): '
                            'feche pela janela ou com `adb -s emulator-NNNN emu kill`.')
    maiores = sorted(((ctx.memoria.get(p, 0), p, cmd) for p, _, _, cmd in ctx.processos if p not in tratados), reverse=True)[:6]
    for mem, pid, cmd in maiores:
        if mem > (1 << 30):
            nome = re.sub(r'^.*/([^/]+?)(\.app/.*)?$', r'\1', cmd.split(' --')[0].split(' -')[0])
            ctx.info.append(f'{nome} (pid {pid}) usa {humano(mem)}: feche o app se não estiver usando.')


def col_colima(ctx: Contexto):
    if not tem('colima'):
        return
    for linha in rodar(['colima', 'list', '--json'], timeout=30).splitlines():
        try:
            p = json.loads(linha)
        except json.JSONDecodeError:
            continue
        if p.get('status') != 'Running':
            continue
        nome, mem = p.get('name', 'default'), int(p.get('memory', 0))
        sock = os.path.join(HOME, '.colima', nome, 'docker.sock')
        containers = None
        if p.get('runtime') == 'docker' and os.path.exists(sock) and tem('docker'):
            s = rodar(['docker', '--host', f'unix://{sock}', 'ps', '-q'], timeout=15)
            containers = len(s.split())
        titulo = f'VM do colima "{nome}" ({p.get("cpus")} CPUs)'
        if containers:
            ctx.bloqueados.append(f'{titulo} ({humano(mem)}): {containers} container(s) rodando.')
            continue
        nota = 'nenhum container rodando; imagens e volumes ficam. Para voltar: `colima start' + ('' if nome == 'default' else f' -p {nome}') + '`.'
        risco = 'seguro' if containers == 0 else 'atenção'
        if containers is None:
            nota = 'não consegui contar os containers (runtime sem docker); confira antes. ' + nota
        ctx.itens.append(Item('processos', 'memoria', titulo, mem, risco, nota, comando(['colima', 'stop', '-p', nome])))


# ---------------------------------------------------------------- interface

def mostrar(ctx: Contexto):
    livre = espaco_livre()
    total = shutil.disk_usage('/').total
    sw = swap()
    print(cor('Situação', '1'))
    linha = f'  Disco: {humano(livre)} livres de {humano(total)}'
    if sw:
        linha += f' · Swap: {humano(int(sw[1]))} em uso de {humano(int(sw[0]))} reservados no disco'
    linha += f' · RAM: {humano(ram())}'
    print(linha)
    if sw and sw[1] > ram() * 0.5:
        print(cor('  A swap está alta: liberar memória (seção Memória) também devolve espaço em disco.', '33'))
    n = 0
    for frente, cab in (('disco', 'Disco'), ('memoria', 'Memória (libera RAM e swap)')):
        itens = [i for i in ctx.itens if i.frente == frente]
        if not itens:
            continue
        print('\n' + cor(cab, '1'))
        for it in sorted(itens, key=lambda i: -i.tamanho):
            n += 1
            it.numero = n
            risco = cor(f'{it.risco:<8}', '32' if it.risco == 'seguro' else '33')
            print(f'  {n:>3}  {humano(it.tamanho):>9}  {risco} {it.titulo}')
            print(f'       {"":>9}  {"":8} → {it.nota}')
            for d in it.detalhes:
                print(f'       {"":>9}  {"":8}   {d}')
    if ctx.bloqueados:
        print('\n' + cor('Não dá para limpar agora', '1'))
        for b in ctx.bloqueados:
            print(f'  - {b}')
    if ctx.info:
        print('\n' + cor('Só informação (não é limpo por aqui)', '1'))
        for i in ctx.info:
            print(f'  - {i}')
    soma_seguro = sum(i.tamanho for i in ctx.itens if i.risco == 'seguro' and i.frente == 'disco')
    print(f'\nItens de disco "seguro" somam {humano(soma_seguro)}.')


def escolher(ctx: Contexto, texto: str) -> List[Item]:
    por_numero = {i.numero: i for i in ctx.itens}
    if texto.strip().lower() == 's':
        return [i for i in sorted(ctx.itens, key=lambda i: i.numero) if i.risco == 'seguro']
    escolhidos = []
    for parte in re.split(r'[,\s]+', texto.strip()):
        if not parte:
            continue
        m = re.fullmatch(r'(\d+)(?:-(\d+))?', parte)
        if not m:
            raise ValueError(f'não entendi "{parte}"')
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        for k in range(a, b + 1):
            if k not in por_numero:
                raise ValueError(f'não há item {k}')
            if por_numero[k] not in escolhidos:
                escolhidos.append(por_numero[k])
    return escolhidos


def executar(itens: List[Item]) -> int:
    livre0, sw0 = espaco_livre(), swap()
    falhas = 0
    for it in itens:
        print(f'  {it.numero:>3}  {it.titulo} … ', end='', flush=True)
        try:
            it.acao()
            print(cor('ok', '32'))
        except Exception as e:  # noqa: BLE001 — mostra e segue para o próximo item
            falhas += 1
            print(cor(f'falhou: {e}', '31'))
    time.sleep(1)
    livre1, sw1 = espaco_livre(), swap()
    print(f'\nDisco livre: {humano(livre0)} → {humano(livre1)}')
    if sw0 and sw1:
        print(f'Swap em uso: {humano(int(sw0[1]))} → {humano(int(sw1[1]))} '
              '(o macOS devolve os arquivos de swap ao disco aos poucos, conforme a pressão de memória cai)')
    return 1 if falhas else 0


def main() -> int:
    ap = argparse.ArgumentParser(
        prog='limpar.py', formatter_class=argparse.RawDescriptionHelpFormatter,
        description='Analisa o que pode ser limpo (disco e memória) e deixa você escolher. Nada muda sem confirmação.',
        epilog='Exemplos:\n'
               '  limpar.py                          analisa e pergunta\n'
               '  limpar.py --listar                 só mostra\n'
               '  limpar.py --apenas processos       só daemons e VMs (libera RAM e swap)\n'
               '  limpar.py --apenas builds,claude   só o que um lab deixou\n'
               '  limpar.py --repo ~/projetos --repo ~/Documents/medium-android-interview\n\n'
               'Saída: 0 ok ou nada escolhido · 1 alguma ação falhou · 2 argumento inválido.\n'
               'Manual: scripts/README.md, seção limpar.py.')
    ap.add_argument('--listar', action='store_true', help='só analisa e mostra; não pergunta nem muda nada')
    ap.add_argument('--apenas', metavar='CATS', help='categorias separadas por vírgula: ' + ', '.join(CATEGORIAS))
    ap.add_argument('--repo', action='append', metavar='DIR',
                    help='pasta onde procurar builds de labs e versões em uso (repetível; padrão: a pasta acima do kit)')
    ap.add_argument('--manter-konan', type=int, default=2, metavar='N', help='versões do Kotlin/Native a manter (padrão: 2)')
    a = ap.parse_args()

    cats = set(CATEGORIAS)
    if a.apenas:
        cats = {c.strip() for c in a.apenas.split(',') if c.strip()}
        desconhecidas = cats - set(CATEGORIAS)
        if desconhecidas:
            ap.error(f'categoria desconhecida: {", ".join(sorted(desconhecidas))} (válidas: {", ".join(CATEGORIAS)})')
    if a.manter_konan < 1:
        ap.error('--manter-konan precisa ser 1 ou mais')
    repos = [os.path.abspath(os.path.expanduser(r)) for r in (a.repo or [os.path.dirname(KIT)])]
    for r in repos:
        if not os.path.isdir(r):
            ap.error(f'--repo: {r} não é uma pasta')
    RAIZES_PERMITIDAS.extend(repos)

    print('Analisando (pode levar um minuto: mede pastas grandes e lista arquivos abertos)…\n', file=sys.stderr)
    ctx = Contexto()
    carregar_processos(ctx)
    if cats & {'kotlin', 'gradle'}:
        carregar_abertos(ctx)
    versoes_rodando = carregar_gradle(ctx)
    coletores = [
        ('builds', lambda: col_builds(ctx, repos)),
        ('claude', lambda: col_claude(ctx)),
        ('gradle', lambda: col_gradle(ctx, versoes_rodando, repos)),
        ('kotlin', lambda: col_kotlin_native(ctx, a.manter_konan)),
        ('go', lambda: col_go(ctx)),
        ('caches', lambda: col_caches(ctx)),
        ('android', lambda: col_android(ctx, repos)),
        ('ios', lambda: col_ios(ctx)),
        ('docker', lambda: col_docker(ctx)),
        ('processos', lambda: col_processos(ctx, versoes_rodando)),
    ]
    for nome, f in coletores:
        if nome in cats:
            f()

    mostrar(ctx)
    if not ctx.itens:
        print('\nNada a oferecer.')
        return 0
    if a.listar:
        return 0
    if not sys.stdin.isatty():
        print('\nEntrada não é um terminal: só listei. Rode num terminal para escolher.')
        return 0
    while True:
        try:
            texto = input('\nO que limpar? Números ("1 3 5-7"), "s" = todos os "seguro", Enter = sair: ')
        except EOFError:
            return 0
        if texto.strip().lower() in ('', 'q'):
            print('Nada foi alterado.')
            return 0
        try:
            itens = escolher(ctx, texto)
        except ValueError as e:
            print(cor(f'  {e}', '31'))
            continue
        if itens:
            break
    print('\nVai limpar:')
    for it in itens:
        print(f'  {it.numero:>3}  {humano(it.tamanho):>9}  {it.titulo}')
    print(f'  Total: {humano(sum(i.tamanho for i in itens))}')
    if input('Confirma? [s/N] ').strip().lower() not in ('s', 'sim', 'y', 'yes'):
        print('Nada foi alterado.')
        return 0
    return executar(itens)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('\nInterrompido.')
        sys.exit(1)
