import datetime as dt
import pytest
import coleta

def pagina(valores, total=None, inicio=dt.date(2025, 11, 30)):
    tds, tips = [], []
    for i, n in enumerate(valores):
        d = inicio + dt.timedelta(i)
        tds.append(f'<td tabindex="0" data-date="{d}" id="contribution-day-component-0-{i}" data-level="1" class="x"></td>')
        tips.append(f'<tool-tip id="t{i}" for="contribution-day-component-0-{i}" class="y">{"No" if n == 0 else format(n, ",")} contributions on x.</tool-tip>')
    t = sum(valores) if total is None else total
    return f'<h2>\n  {t:,}\n  contributions\n  in the last year</h2>' + ''.join(tds + tips)

def test_calendario_le_todos_os_dias():
    c = coleta.ler_calendario(pagina([0, 1, 1200] + [2] * 363))
    assert len(c) == 366 and c['2025-11-30'] == 0 and c['2025-12-02'] == 1200

def test_calendario_com_soma_divergente_falha():
    with pytest.raises(coleta.Falha):
        coleta.ler_calendario(pagina([1] * 366, total=999))

def test_calendario_incompleto_falha():
    with pytest.raises(coleta.Falha):
        coleta.ler_calendario(pagina([1] * 100))

def test_pagina_mudou_falha():
    with pytest.raises(coleta.Falha):
        coleta.ler_calendario('<html></html>')

def test_dados_juntam_calendario_e_resumo():
    d = coleta.juntar({'2025-12-01': 3, '2025-11-30': 1}, {'commits': 9, 'linguagens': [], 'quartos': []})
    assert d['total'] == 4 and [x['d'] for x in d['dias']] == ['2025-11-30', '2025-12-01'] and d['commits'] == 9

def test_resumo_publicado_so_tem_numeros():
    import json, pathlib
    r = json.loads((pathlib.Path(coleta.__file__).parent / 'resumo.json').read_text())
    assert set(r) == {'commits', 'linguagens', 'quartos'}
    assert {k for k, _ in r['linguagens']} <= set(coleta.LINGUAGENS)
