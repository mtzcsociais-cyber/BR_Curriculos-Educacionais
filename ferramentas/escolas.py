"""Gera as listas de escolas/ a partir do cadastro público do INEP, redistribuído pelo IPEA (pacote geobr).

Uso, na pasta do repositório:  python ferramentas/escolas.py schools_2023.gpkg 2023
Guarda só nome, município, rede e código INEP. Não guarda endereço, telefone nem dado de pessoas.
"""
import json, sqlite3, sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REDES = {'Estadual': 'E', 'Municipal': 'M', 'Federal': 'F', 'Privada': 'P'}

origem, ano = Path(sys.argv[1]), int(sys.argv[2])
db = sqlite3.connect(origem)
por_uf = defaultdict(list)
for uf, mun, cod, nome, rede in db.execute(
        f"select abbrev_state, name_muni, code_school, name_school, government_level from schools_{ano} "
        "where service_restriction <> 'ESCOLA PARALISADA'"):
    if uf and mun and nome and rede in REDES:
        por_uf[uf].append((' '.join(nome.split()), mun.strip(), REDES[rede], int(cod)))

j = lambda x: json.dumps(x, ensure_ascii=False)
(RAIZ / 'escolas').mkdir(exist_ok=True)
for uf, es in sorted(por_uf.items()):
    muns = sorted({e[1] for e in es})
    pos = {m: i for i, m in enumerate(muns)}
    linhas = ',\n'.join(j([n, pos[m], r, c]) for n, m, r, c in sorted(es, key=lambda e: (e[1], e[0], e[3])))
    texto = (f'{{\n"formato": 1,\n"uf": "{uf}",\n"ano": {ano},\n"versao": "{ano}.1",\n'
             f'"fonte": "Catálogo de Escolas do INEP, redistribuído pelo IPEA (geobr)",\n'
             f'"campos": ["nome", "posição em municipios", "rede: E estadual, M municipal, F federal, P privada", "código INEP"],\n'
             f'"municipios": {j(muns)},\n"escolas": [\n{linhas}\n]\n}}\n')
    json.loads(texto)
    (RAIZ / 'escolas' / f'{uf}.json').write_text(texto, encoding='utf-8')
    print(uf, len(es), 'escolas,', len(muns), 'municípios')
