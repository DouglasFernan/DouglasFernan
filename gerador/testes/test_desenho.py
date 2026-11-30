import datetime as dt, re, xml.dom.minidom as dom
from pathlib import Path
import pytest
import desenho, readme
PRODUTOS = ['eventroo', 'musicid', 'cwb', 'studioraw', 'mybunker', 'ticketface', 'phantump']

def dados():
    dias = [{'d': str(dt.date(2025, 11, 30) + dt.timedelta(i)), 'n': (i * 7) % 40 if i % 3 else 0} for i in range(366)]
    return {'dias': dias, 'total': sum(d['n'] for d in dias), 'commits': 1930, 'quartos': [i % 9 + 1 for i in range(96)],
            'linguagens': [['TypeScript', 57.0], ['Python', 35.0], ['CSS', 3.0], ['HTML', 1.0]]}

@pytest.fixture(scope='module')
def saida(tmp_path_factory):
    p = tmp_path_factory.mktemp('saida'); desenho.gerar(dados(), p); return p

def test_um_bloco_por_dia_no_3d(saida):
    for s in ('capa', 'capa-m'):
        assert (saida / f'{s}.svg').read_text().count('data-dia=') == 366

def test_altura_nunca_diminui():
    h = [desenho.altura(n, 139, 300) for n in range(140)]
    assert h == sorted(h) and h[0] == 0 and h[139] == 300 and len(set(h)) == 140

def test_svgs_seguros_e_leves(saida):
    arqs = list(saida.glob('*.svg')); assert len(arqs) >= 18
    for a in arqs:
        t = a.read_text(); dom.parseString(t)
        assert not re.search(r'<script|foreignObject|\son\w+=|@import|@font-face', t), a.name
        assert not [u for u in re.findall(r'(?:href|src)="([^"]*)"|url\(([^)]*)\)', t) if not ''.join(u).startswith('data:image/webp')], a.name
        assert len(t) <= 250_000, (a.name, len(t))
        assert ('infinite' in t) == a.stem.startswith('capa'), a.name
        if 'animation:' in t: assert 'prefers-reduced-motion' in t

def test_peso_por_visita(saida):
    pc = sum(a.stat().st_size for a in saida.glob('*.svg') if not a.stem.endswith('-m'))
    assert pc <= 1_200_000

def test_readme_com_alt_e_so_imagens_existentes(saida):
    t = readme.montar('https://x/')
    imgs = re.findall(r'<img [^>]*>', t)
    assert imgs and all(re.search(r'alt="[^"]{4,}"', i) for i in imgs)
    for n in re.findall(r'https://x/([\w-]+\.svg)', t): assert (saida / n).exists(), n
    for p in PRODUTOS: assert f'{p}.svg' in t
    assert 'capa.svg' in t and 'tel:' not in t and '—' not in t and '–' not in t

def test_claude_nos_creditos():
    assert 'Claude' in dict(desenho.CRED)['AI']

def test_dia_de_hoje_sem_nada_nao_quebra(tmp_path):
    d = dados(); d['dias'][-1]['n'] = 0; desenho.gerar(d, tmp_path)


def test_sem_tema_de_musica(saida):
    t = readme.montar()
    for p in ('vinyl', 'record', 'disc'): assert p not in t.lower()
    assert not (saida / 'ano.svg').exists()

def test_areas_das_linguagens_proporcionais():
    r = desenho.areas([('A', 60.0), ('B', 30.0), ('C', 10.0)], 0, 0, 1000, 500)
    assert [round(x[3] * x[4] / 5000) for x in r] == [60, 30, 10]

def test_workflow_sem_segredo():
    t = (Path(__file__).parents[2] / '.github/workflows/perfil.yml').read_text()
    assert 'secrets.' not in t and 'pull_request' not in t

def test_cidade_nos_verdes_do_github_e_torre_baixa(saida):
    t = (saida / 'capa.svg').read_text()
    for c in ('#39d353', '#26a641', '#006d32', '#0e4429'): assert c in t
    assert '#f0371f' not in t
    assert desenho.TORRE[0] <= 1080 * .2 and desenho.TORRE[1] <= 1080 * .2


def test_feixe_de_luz_invisivel_parado(saida):
    import re as r
    for s in ('capa', 'capa-m'):
        ls = r.findall(r'<path class="l"[^>]*>', (saida / f'{s}.svg').read_text())
        assert len(ls) >= 40 and all('opacity="0"' in l for l in ls)


def test_feixe_em_passos_sincronizados(saida):
    t = (saida / 'capa.svg').read_text()
    atrasos = [float(a) for a in re.findall(r'class="l"[^>]*animation-delay:([\d.]+)s', t)]
    assert all(abs((a - 2.6) / .12 - round((a - 2.6) / .12)) < 1e-6 for a in atrasos)
    assert max(atrasos) - min(atrasos) + .72 <= 3 and 'l 18s steps(1) infinite' in t
