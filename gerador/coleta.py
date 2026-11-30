import json, re, sys, time, urllib.request
from pathlib import Path

USER = 'DouglasFernan'
LINGUAGENS = ('TypeScript', 'Python', 'CSS', 'HTML', 'JavaScript', 'Shell', 'C#', 'GDScript', 'C and C++', 'Java', 'SQL')


class Falha(Exception):
    pass


def baixar():
    for t in range(4):
        try:
            r = urllib.request.Request(f'https://github.com/users/{USER}/contributions', headers={'X-Requested-With': 'XMLHttpRequest', 'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(r, timeout=40) as f:
                return f.read().decode()
        except OSError:
            time.sleep(10 * (t + 1))
    raise Falha('pagina publica sem resposta')


def ler_calendario(html):
    total = re.search(r'([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year', html)
    ids = {}
    for td in re.findall(r'<td[^>]*data-date[^>]*>', html):
        d, i = re.search(r'data-date="([^"]+)"', td), re.search(r'id="([^"]+)"', td)
        if d and i:
            ids[i[1]] = d[1]
    dias = {ids[i]: 0 if n == 'No' else int(n.replace(',', ''))
            for i, n in re.findall(r'<tool-tip[^>]*\sfor="([^"]+)"[^>]*>\s*([\d,]+|No)\s', html) if i in ids}
    if not total or not 360 <= len(dias) <= 375:
        raise Falha('calendario incompleto')
    if sum(dias.values()) != int(total[1].replace(',', '')):
        raise Falha('soma do calendario diverge do total')
    return dias


def juntar(calendario, resumo):
    return {'dias': [{'d': k, 'n': v} for k, v in sorted(calendario.items())], 'total': sum(calendario.values()), **resumo}


if __name__ == '__main__':
    try:
        dados = juntar(ler_calendario(baixar()), json.loads((Path(__file__).parent / 'resumo.json').read_text()))
        Path(sys.argv[1]).write_text(json.dumps(dados))
    except Falha as e:
        sys.exit(f'coleta interrompida: {e}')
