"""Confere o repositório e gera as páginas de leitura a partir dos catálogos.

Uso, na pasta do repositório:  python ferramentas/repositorio.py
As páginas <UF>/README.md, <UF>/normas.md e a tabela do README.md inicial são geradas: não edite à mão.
Se houver erro, nada é gerado.
"""
import json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
UFS = dict(BR='Brasil', AC='Acre', AL='Alagoas', AP='Amapá', AM='Amazonas', BA='Bahia', CE='Ceará', DF='Distrito Federal', ES='Espírito Santo',
           GO='Goiás', MA='Maranhão', MT='Mato Grosso', MS='Mato Grosso do Sul', MG='Minas Gerais', PA='Pará', PB='Paraíba', PR='Paraná',
           PE='Pernambuco', PI='Piauí', RJ='Rio de Janeiro', RN='Rio Grande do Norte', RS='Rio Grande do Sul', RO='Rondônia', RR='Roraima',
           SC='Santa Catarina', SP='São Paulo', SE='Sergipe', TO='Tocantins')
TIPOS = dict(estruturante='Currículos', complementar='Currículos complementares', priorizacao='Matrizes de priorização',
             organizador_anual='Organizadores anuais', outro='Outros documentos')
REDES = {'nacional', 'estadual', 'municipal', 'federal', 'privada'}
SITUACOES = {'vigente', 'historico', 'a confirmar'}
ITENS = {'objetivo', 'competencia', 'habilidade', 'conteudo', 'orientacao', 'avaliacao', 'outro'}
erros = []


def erro(onde, texto):
    erros.append(f'{onde}: {texto}')


def ler(caminho):
    try:
        return json.loads(caminho.read_text(encoding='utf-8'))
    except Exception as e:
        erro(caminho.relative_to(RAIZ), f'não abre ({e})')


def lista(x):
    return x if isinstance(x, list) else [x] if x else []


cats = {}
for p in sorted(RAIZ.iterdir()):
    if p.is_dir() and p.name in UFS:
        if (p / 'catalogo.json').exists():
            cats[p.name] = ler(p / 'catalogo.json')
        else:
            erro(p.name, 'falta o catalogo.json')
cats = {k: v for k, v in cats.items() if v}
indice = ler(RAIZ / 'indice-dos-curriculos.json') or {}

docs, normas = {}, {}
for uf, c in cats.items():
    if c.get('uf') != uf:
        erro(uf, 'a sigla dentro do catálogo não é a da pasta')
    for nome, destino in (('documentos', docs), ('normas', normas)):
        for x in c[nome]:
            if not x['id'].startswith(uf + '-'):
                erro(x['id'], f'o id precisa começar com {uf}-')
            if x['id'] in docs or x['id'] in normas:
                erro(x['id'], 'id repetido')
            destino[x['id']] = x

for i, d in docs.items():
    if str(d['ano']) not in i:
        erro(i, 'o id precisa ter o ano')
    if d['tipo'] not in TIPOS:
        erro(i, f"tipo desconhecido: {d['tipo']}")
    if d['vigencia']['situacao'] not in SITUACOES:
        erro(i, f"situação desconhecida: {d['vigencia']['situacao']}")
    if bool(d['arquivos']) != (d['nivel'] > 1):
        erro(i, 'nível 2 ou 3 precisa de arquivo; nível 1 não tem arquivo')
    for x in d['base_legal'] + lista(d['parecer']):
        if x not in normas:
            erro(i, f'cita a norma {x}, que não existe')
    for x in d['baseado_em'] + d['substitui'] + d['substituido_por']:
        if x not in docs:
            erro(i, f'cita o documento {x}, que não existe')
    for x in d['substitui']:
        if x in docs and i not in docs[x]['substituido_por']:
            erro(i, f'substitui {x}, mas {x} não diz isso em substituido_por')
    for x in d['substituido_por']:
        if x in docs and i not in docs[x]['substitui']:
            erro(i, f'foi substituído por {x}, mas {x} não diz isso em substitui')
for i, n in normas.items():
    for k in ('alterada_por', 'revoga', 'revogada_por'):
        for x in n[k]:
            if x not in normas:
                erro(i, f'cita a norma {x}, que não existe')

ids, listados, usos = set(), set(), {}
for grupo in ('curriculos', 'historicos'):
    for e in indice.get(grupo, []):
        i, arq = e['id'], e['arquivo']
        listados.add(arq)
        if i in ids:
            erro(i, 'id repetido no índice')
        ids.add(i)
        if str(e['ano']) not in i or str(e['ano']) not in arq:
            erro(i, 'o id e o nome do arquivo precisam ter o ano')
        if e.get('vigencia') not in SITUACOES:
            erro(i, 'falta a vigência no índice')
        if not re.fullmatch(r'[A-Z]{2}/[a-z0-9-]+\.json', arq) or not (RAIZ / arq).exists():
            erro(i, f'arquivo inválido ou ausente: {arq}')
            continue
        d = ler(RAIZ / arq)
        if not d:
            continue
        for k in ('id', 'versao', 'ano', 'uf'):
            if d.get(k) != e[k]:
                erro(i, f'"{k}" diferente entre o índice e o arquivo')
        doc = docs.get(d.get('documento'))
        if not doc:
            erro(i, 'o documento de origem não está no catálogo')
        else:
            if arq not in doc['arquivos']:
                erro(i, f"a ficha {doc['id']} não lista o arquivo {arq}")
            if doc['vigencia']['situacao'] != e['vigencia']:
                erro(i, 'vigência diferente entre o índice e a ficha')
        if grupo == 'curriculos':
            uso = e.get('uso') or {}
            ini, fim = uso.get('inicio'), uso.get('fim')
            if not isinstance(ini, int) or 'fim' not in uso or not (fim is None or isinstance(fim, int) and fim >= ini):
                erro(i, 'falta o período de uso no índice: "uso": {"inicio": 2027, "fim": null}')
            else:
                usos.setdefault(re.sub(r'-\d{4}$', '', i), []).append((ini, fim or 9999, i))
            if not i.endswith(f"-{e['ano']}"):
                erro(i, 'o id de um currículo precisa terminar com o ano')
            if e.get('rede') not in REDES:
                erro(i, f"rede desconhecida no índice: {e.get('rede')}")
            if e.get('rede') == 'municipal' and not e.get('municipio'):
                erro(i, 'currículo de rede municipal precisa do campo "municipio"')
            regs = d.get('recuperacao' if d.get('tipo') == 'recuperacao' else 'distribuicao') or []
            cods = {h['codigo'] for h in d.get('habilidades', [])}
            if not regs or not cods:
                erro(i, 'currículo sem habilidades ou sem distribuição')
            for r in regs:
                for h in r['habilidades']:
                    if h not in cods:
                        erro(i, f'habilidade {h} sem descrição')
        else:
            if d.get('formato') != 'texto-historico' or not d.get('blocos'):
                erro(i, 'texto histórico sem blocos')
            for b in d.get('blocos', []):
                for it in b['itens']:
                    if it['tipo'] not in ITENS:
                        erro(i, f"tipo de item desconhecido: {it['tipo']}")
for periodos in usos.values():
    periodos.sort()
    for a, b in zip(periodos, periodos[1:]):
        if b[0] <= a[1]:
            erro(a[2], f'o período de uso se sobrepõe ao de {b[2]}: preencha "fim" no mais antigo')
escolas = 0
for p in sorted((RAIZ / 'escolas').glob('*.json')):
    d = ler(p)
    if d is None:
        continue
    if d.get('uf') != p.stem or p.stem not in UFS or not d.get('escolas'):
        erro(f'escolas/{p.name}', 'a sigla não confere ou a lista está vazia')
    elif any(len(x) != 4 or not 0 <= x[1] < len(d['municipios']) for x in d['escolas']):
        erro(f'escolas/{p.name}', 'há escola com dado incompleto')
    escolas += len(d.get('escolas') or [])
for d in docs.values():
    for a in d['arquivos']:
        if a not in listados:
            erro(d['id'], f'o arquivo {a} não está no índice')
for uf in cats:
    for p in (RAIZ / uf).glob('*.json'):
        if p.name != 'catalogo.json' and f'{uf}/{p.name}' not in listados:
            erro(f'{uf}/{p.name}', 'arquivo fora do índice')

if erros:
    print(f'{len(erros)} erro(s). Nada foi gerado.')
    print('\n'.join('- ' + e for e in erros))
    sys.exit(1)

# --- páginas de leitura ---
AVISO = '<!-- Página gerada por ferramentas/repositorio.py. Altere o catalogo.json, não este arquivo. -->'


def data(s):
    return '/'.join(reversed(s.split('-'))) if s else 'não localizada'


def cel(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')


def tabela(titulos, linhas):
    return ['| ' + ' | '.join(titulos) + ' |', '| ' + ' | '.join(['---'] * len(titulos)) + ' |'] + \
           ['| ' + ' | '.join(map(cel, l)) + ' |' for l in linhas] + ['']


def situacao_doc(d):
    v = d['vigencia']
    t = {'historico': 'histórico'}.get(v['situacao'], v['situacao'])
    if v['situacao'] == 'historico':
        return f"{t} ({v['inicio'] or '?'} a {v['fim'][:4] if v['fim'] else '?'})"
    return t + (f" até {data(v['fim'])}" if v['fim'] else '')


def link(l):
    m = re.match(r'Versão ([\d.]*\d)', l['observacao'] or '')
    return f"[{'versão ' + m.group(1) if m else 'documento'}]({l['url']})"


def curto(i):
    return normas[i]['ato'].split('nº ')[-1]


def situacao_norma(n):
    s = n['situacao'] or 'não conferida'
    por = n['revogada_por'] if 'revogada' in s else []
    por = por or n['alterada_por']
    return s + (f" (por {', '.join(map(curto, por))})" if por else '')


def publicacao(n):
    p = n['publicacao']
    if not p:
        return 'não localizada'
    t = f"nº {p['numero']}, {data(p['data'])}" + (f", p. {p['paginas']}" if p['paginas'] else '')
    return f"[{t}]({p['url']})" if p.get('url') else t


def conferencia(n):
    c = n['conferencia']
    return f"✔ [fonte]({c['fonte']})" if c['nivel'] == 'confirmada' else 'herdada'


NIVEIS = {1: 'ficha', 2: 'texto', 3: 'currículo'}
for uf, c in cats.items():
    s = [AVISO, '', f"# {UFS[uf]}: documentos curriculares", '', c['descricao'], '',
         f"Catálogo versão {c['versao']}, atualizado em {data(c['atualizado_em'])}. Esta lista não é uma publicação oficial. As leis e resoluções estão em [normas.md](normas.md).", '']
    if c['avisos']:
        s += ['## Atenção', ''] + [f'- {a}' for a in c['avisos']] + ['']
    s += ['## Documentos', '']
    if not c['documentos']:
        s += ['Nenhum documento catalogado até agora.', '']
    for t, nome in TIPOS.items():
        ds = sorted((d for d in c['documentos'] if d['tipo'] == t), key=lambda d: -d['ano'])
        if ds:
            s += [f'### {nome}', ''] + tabela(['Ano', 'Documento', 'Etapas', 'Versão', 'Situação', 'Disponível aqui', 'Links oficiais'],
                [[d['ano'], d['titulo'], ', '.join(d['etapas']), d['versao'] or 'não informada', situacao_doc(d),
                  ', '.join(f"[{NIVEIS[d['nivel']]}]({a.split('/')[1]})" for a in d['arquivos']) or 'ficha',
                  ', '.join(map(link, d['links_oficiais'])) or 'não localizado'] for d in ds])
    if c['documentos']:
        s += ['EI: Educação Infantil. EF-AI e EF-AF: Anos Iniciais e Finais do Ensino Fundamental. EM: Ensino Médio.', '',
              'A ficha completa de cada documento está no `catalogo.json`.', '']
    if c['pendencias']:
        s += ['## Pendências', ''] + [f'{k}. {p}' for k, p in enumerate(c['pendencias'], 1)] + ['']
    (RAIZ / uf / 'README.md').write_text('\n'.join(s), encoding='utf-8')
    ns = sorted(c['normas'], key=lambda n: n['data'] or '', reverse=True)
    q = [AVISO, '', f'# {UFS[uf]}: normas', '', f"Atualizado em {data(c['atualizado_em'])}, da mais recente para a mais antiga.", '',
         '- **✔ fonte**: os dados principais foram vistos na fonte do link.', '- **herdada**: veio de um catálogo anterior e ainda não foi conferida.', '',
         'As ressalvas de cada norma estão no campo `observacao` do `catalogo.json`.', '']
    if uf != 'BR':
        q += ['As normas federais ficam em [BR/normas.md](../BR/normas.md).', '']
    dou = 'Publicação oficial'
    comp = any(n['publicacao'] for n in ns)
    q += tabela(['Norma', 'Data', 'Assunto', 'Situação'] + ([dou] if comp else []) + ['Conferência'],
                [[n['ato'], data(n['data']), n['assunto'] or 'não localizado', situacao_norma(n)] + ([publicacao(n)] if comp else []) + [conferencia(n)] for n in ns])
    (RAIZ / uf / 'normas.md').write_text('\n'.join(q), encoding='utf-8')

linhas = []
for uf in sorted(cats, key=lambda u: (u != 'BR', UFS[u])):
    c = cats[uf]
    anos = [d['ano'] for d in c['documentos']]
    linhas.append([f'[{UFS[uf]}]({uf}/README.md)', len(anos), (f'{min(anos)} a {max(anos)}' if anos else '-'),
                   sum(e['uf'] == uf for e in indice['curriculos']), sum(e['uf'] == uf for e in indice.get('historicos', [])), f"[{len(c['normas'])}]({uf}/normas.md)"])
p = RAIZ / 'README.md'
t = p.read_text(encoding='utf-8')
bloco = '<!-- tabela:inicio -->\n' + '\n'.join(tabela(['Lugar', 'Documentos', 'Período', 'Currículos convertidos', 'Textos históricos', 'Normas'], linhas)) + '<!-- tabela:fim -->'
p.write_text(re.sub(r'<!-- tabela:inicio -->.*?<!-- tabela:fim -->', lambda m: bloco, t, flags=re.S), encoding='utf-8')
print(f'Tudo certo: {len(cats)} catálogo(s), {len(docs)} documento(s), {len(normas)} norma(s), {len(ids)} arquivo(s) no índice, {escolas} escolas.')
