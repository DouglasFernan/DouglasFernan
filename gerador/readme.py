import sys

BASE = 'https://raw.githubusercontent.com/DouglasFernan/DouglasFernan/output/'


def montar(base=BASE):
    def pic(s, alt, w='100%'):
        return f'<picture><source media="(max-width: 600px)" srcset="{base}{s}-m.svg"><img src="{base}{s}.svg" width="{w}" alt="{alt}"></picture>'

    def lk(u, x):
        return f'<a href="{u}">{x}</a>'

    def par(s, u, alt):
        return lk(u, pic(s, alt, '50%'))
    blocos = [
        pic('capa', 'Douglas Fernandes, software engineer. SaaS, payments, AI agents, RAG and LLM evals in production. Every day of the last year as a 3D city.'),
        pic('linguas', 'Share of lines written by language: TypeScript, Python and others'),
        lk('https://eventroo.music', pic('eventroo', 'Eventroo, music distribution')),
        par('musicid', 'https://musicid.com.br', 'Music ID, proof of prior existence for songs') + par('cwb', 'https://cwbmusic.com.br', 'CWB Music, music copyright consultancy'),
        par('studioraw', 'https://studioraw.com.br', 'Studio Raw, for photographers') + par('mybunker', 'https://mybunker.com.br', 'My Bunker, encrypted vault'),
        par('ticketface', 'https://ticketface.com.br', 'TicketFace, ticketing by face') + par('phantump', 'https://github.com/DouglasFernan/phantump-agent', 'Phantump, RAG agent'),
        pic('horas', 'Commits by hour, Brasília time'),
        pic('creditos', 'Technologies I work with, from Python and TypeScript to Claude'),
        ''.join(lk(u, f'<img src="{base}{s}.svg" width="33.3%" alt="{a}">') for s, u, a in (
            ('c-linkedin', 'https://www.linkedin.com/in/dougfernan/', 'LinkedIn'),
            ('c-portfolio', 'https://douglasfernandes.com.br', 'Portfolio'),
            ('c-email', 'mailto:douglasgenetic@gmail.com', 'Email')))]
    return '\n\n'.join(blocos) + '\n'


if __name__ == '__main__':
    sys.stdout.write(montar(*sys.argv[1:]))
