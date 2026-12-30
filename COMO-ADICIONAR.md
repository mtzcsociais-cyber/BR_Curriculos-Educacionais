# Como adicionar

Os modelos em branco estão na pasta `modelos`. Em todos os casos, o último passo é conferir (veja o fim da página).

## Um documento, de qualquer ano

1. Copie `modelos/ficha-de-documento.json` para a lista `documentos` do `catalogo.json` do estado.
2. Preencha. O `id` começa com a sigla do estado e tem o ano: `MS-CR-2007-EF`.
3. Em `vigencia.situacao`, use `vigente`, `historico` ou `a confirmar`.
4. Se ele substituiu outro documento, preencha `substitui` nele e `substituido_por` no outro.
5. O que não souber, deixe `null` ou uma lista vazia.

O documento já está no acervo, no nível 1 (ficha).

## Um texto histórico (nível 2)

1. Faça a ficha do documento.
2. Copie `modelos/texto-historico.json` para a pasta do estado, com o ano no nome: `ensino-fundamental-curriculo-1996.json`.
3. Transcreva sem adaptar: os nomes de séries e disciplinas ficam como no original.
4. Acrescente uma entrada na lista `historicos` do índice.
5. Na ficha, ponha `nivel` 2 e o arquivo em `arquivos`.

## Um currículo convertido (nível 3)

1. Faça a ficha do documento.
2. Salve o currículo na pasta do estado, com o ano no nome. Use como modelo um que já existe.
3. Acrescente uma entrada na lista `curriculos` do índice.
4. Na ficha, ponha `nivel` 3 e o arquivo em `arquivos`.

Quando chega um ano novo, o anterior permanece. Só a situação dele passa a `historico`, na ficha e no índice.

## Um estado

1. Crie a pasta com a sigla: `SP`.
2. Copie `modelos/catalogo-de-estado.json` para `SP/catalogo.json` e troque `UF` por `SP`.
3. Siga os passos acima. As páginas `README.md` e `normas.md` do estado são geradas sozinhas.

## Uma norma

1. Copie `modelos/ficha-de-norma.json` para a lista `normas` do catálogo.
2. Norma federal vai em `BR/catalogo.json`. Norma estadual vai na pasta do estado.
3. Use `confirmada` em `conferencia` só se você viu o dado na fonte.

## Conferir

Com o Python instalado, rode na pasta do repositório:

```text
python ferramentas/repositorio.py
```

O programa procura erros (arquivo cortado, código repetido, norma inexistente, ano faltando) e refaz as páginas de leitura. Se houver erro, ele explica qual é e não altera nada.
