# Gerador do perfil
`coleta.py` lê o calendário público, junta com `resumo.json` (só números), `desenho.py` desenha os SVGs e `readme.py` monta o README. A Action `perfil.yml` roda todo dia e grava no branch `output` com um commit só. Não usa segredo. Se a coleta falhar, o perfil fica com a última versão boa.

Testes: `cd gerador && python -m pytest`. Fonte: Schibsted Grotesk (SIL OFL 1.1).
