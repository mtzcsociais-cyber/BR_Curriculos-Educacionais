# Currículos Educacionais do Brasil

Currículos das redes de ensino brasileiras, de qualquer época, com a origem de cada um: o documento oficial, a versão, a vigência e as normas.

Este repositório não é uma publicação oficial. Em caso de dúvida, vale o documento da secretaria de educação ou o Diário Oficial.

## O que já existe

<!-- tabela:inicio -->
| Lugar | Documentos | Período | Currículos convertidos | Textos históricos | Normas |
| --- | --- | --- | --- | --- | --- |
| [Brasil](BR/README.md) | 2 | 2018 a 2022 | 6 | 0 | [43](BR/normas.md) |
| [Mato Grosso do Sul](MS/README.md) | 14 | 2019 a 2026 | 2 | 0 | [46](MS/normas.md) |
<!-- tabela:fim -->

## Como é organizado

Há uma pasta para cada estado, com a sigla dele, e a pasta `BR` para o que é nacional. Todas têm os mesmos arquivos:

| Arquivo | O que é |
| --- | --- |
| `README.md` | Os documentos do lugar, para leitura |
| `normas.md` | As leis, pareceres e resoluções, para leitura |
| `catalogo.json` | A ficha completa de cada documento e norma |
| `etapa-assunto-ano.json` | Um currículo convertido ou um texto histórico |

Na página inicial, o `indice-dos-curriculos.json` lista os currículos convertidos e os textos históricos. Os programas começam por ele.

## Três níveis de conteúdo

1. **Ficha:** título, ano, vigência, normas e onde encontrar o documento.
2. **Texto:** o conteúdo como está no original. Serve para currículos antigos, sem habilidades com código.
3. **Currículo:** habilidades, objetos e conteúdos organizados para uso em programas.

No índice, o campo `uso` de cada currículo diz em que anos letivos ele vale. `"fim": null` quer dizer que continua em uso. É por ele que um programa sabe o que mostrar em 2026, 2027 e assim por diante.

Um documento pode entrar só com a ficha e subir de nível depois.

## Lista de escolas

A pasta `escolas` tem um arquivo por estado, usado para descobrir o município e a rede de uma escola pelo nome. A origem é o Catálogo de Escolas do INEP, redistribuído pelo IPEA no pacote [geobr](https://github.com/ipeaGIT/geobr), edição de 2023, sem as escolas paralisadas. Escolas mais novas podem não aparecer.

## Regras para durar

1. O nome da conta, o do repositório e o do índice não mudam, porque programas dependem deles.
2. Nada publicado é apagado ou renomeado. Um ano novo, ou antigo, entra como arquivo novo.
3. Todo nome de arquivo e todo código interno de currículo têm o ano.
4. Uma correção mantém o nome do arquivo e recebe um número de versão novo.
5. Norma federal fica só em `BR`. Os estados apontam para ela.
6. Toda informação tem origem. O que não foi conferido na fonte aparece como "herdada" ou fica vazio.
7. Documento antigo mantém os nomes da época, com o equivalente atual ao lado.
8. Nenhum dado de alunos, professores ou outras pessoas. Das escolas, só o cadastro público: nome, município, rede e código INEP.

Para incluir algo, veja [COMO-ADICIONAR.md](COMO-ADICIONAR.md).

## Créditos

Os currículos da BNCC para a Educação Infantil e o Ensino Fundamental e o complemento de Computação usam os dados abertos do [bncc.dev](https://github.com/bncc-dev/bncc-dados), mantido pela Profy, sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt-br). Os dados foram reorganizados e conferidos com os documentos oficiais. As correções estão nas fichas, em [BR/catalogo.json](BR/catalogo.json).

## Correções

Encontrou um erro? Abra uma *Issue* com o nome do arquivo, o trecho e o link da fonte oficial.
