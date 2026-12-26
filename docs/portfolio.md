# Data Quality Validator · guia de portfólio

Material para candidaturas de estágio em TI, desenvolvimento e engenharia de dados. O [README](../README.md) contém a instalação e as duas demonstrações. Os resultados descritos vêm de dados fictícios. Antes de usar os textos, confirme sua participação em cada atividade e inclua um link somente quando o destinatário tiver acesso autorizado.

## Currículo

**Data Quality Validator | Projeto de portfólio em Python, Pandas, Streamlit e Docker**

- Defini requisitos e critérios de aceite para validar planilhas CSV e XLSX, com regras de duplicidade, preenchimento, tipos e faixas numéricas.
- Conduzi o desenvolvimento assistido por ChatGPT e Codex de uma aplicação local com indicadores de qualidade e relatório CSV para revisão.
- O projeto inclui 136 casos de teste aprovados com pytest, testes de interface com AppTest e integração contínua com GitHub Actions.

## LinkedIn

> Uma planilha com quatro registros pode ter cinco inconsistências? Foi essa a pergunta que escolhi para demonstrar o Data Quality Validator, meu projeto de portfólio em Python.
>
> No exemplo, uma linha tem quantidade negativa e preço inválido. São dois alertas para o mesmo registro. Se eu usasse o número de alertas para calcular a porcentagem de registros válidos, chegaria a um resultado negativo.
>
> A aplicação separa as duas contagens. O painel mostra quantos registros precisam de revisão, e o relatório CSV explica cada problema. Outro detalhe importante para estoque é que zero é uma quantidade válida, enquanto uma célula vazia pode exigir investigação.
>
> O projeto usa Pandas, OpenPyXL e Streamlit. A suíte tem 136 testes aprovados e roda no GitHub Actions. Trabalhei com ChatGPT e Codex na preparação, implementação, revisão e documentação do projeto. Os exemplos usam dados fictícios.
>
> Para quem trabalha com planilhas, qual regra vocês verificariam primeiro antes de alimentar um painel?
>
> #Python #QualidadeDeDados #EngenhariaDeDados #Desenvolvimento

## Competências e evidências

| Área | O que demonstrar | Onde conferir |
|---|---|---|
| TI e suporte | Reproduzir um erro de delimitador, conferir o cabeçalho e orientar a correção | [Leitor](../src/reader.py) e [amostras](../examples) |
| Desenvolvimento | Separar interface, regras e estado. Testar mudanças no arquivo e na configuração | [Interface](../app.py) e [AppTest](../tests/test_app.py) |
| Engenharia de dados | Preservar identificadores, interpretar tipos e distinguir ocorrências de registros afetados | [Regras](../src/rules.py) e [indicadores](../src/metrics.py) |
| Qualidade de software | Definir resultados esperados, reproduzir defeitos e verificar regressões | [Integração](../tests/test_integration.py) e [CI](../.github/workflows/tests.yml) |
| Ambiente e privacidade | Isolar dependências, limitar o acesso de rede e conferir o conteúdo do relatório | [Dockerfile](../Dockerfile) e [exportação](../src/export.py) |

## Decisões de arquitetura

**Um contrato entre as etapas.** O leitor devolve um DataFrame. Cada coluna pode receber uma `ColumnRule`. A validação devolve uma lista de `Occurrence`, com registro, coluna, regra e descrição. Indicadores e exportação consomem essa lista separadamente. Assim, o relatório dispensa acesso à planilha inteira e as regras podem ser testadas sem navegador.

**Interpretação explícita.** Os campos do CSV entram como texto. A regra decide se precisa interpretar um número ou uma data. Isso preserva códigos como `0007` e evita inferir se uma vírgula indica milhar ou fração. O custo é exigir que o usuário confira o formato da entrada.

**Processamento em memória.** Usar a tabela inteira simplifica a comparação global de duplicatas. O Streamlit refaz a leitura ao executar o script novamente. Antes de propor suporte a arquivos grandes, seria preciso medir tempo e memória e definir como comparar registros em blocos distintos.

## Desafios e soluções verificáveis

| Desafio | Solução e evidência |
|---|---|
| Um campo vazio gerava ambiguidade na prévia do Excel | A prévia substitui ausências por uma representação vazia. O texto literal `None` continua visível. Veja `test_excel_preview_distinguishes_empty_cells_from_literal_none` em [test_app.py](../tests/test_app.py). |
| Um ícone da aba gerava uma requisição externa | A remoção do favicon Material eliminou a requisição observada no fluxo testado. Veja `test_page_icon_does_not_require_external_fetch` no mesmo arquivo. Esse teste verifica a configuração, sem monitorar todo o tráfego. |
| Um cabeçalho pode virar fórmula ao abrir o relatório | O exportador verifica o primeiro caractere relevante e protege prefixos perigosos com apóstrofo. Veja [test_export.py](../tests/test_export.py) e [test_integration.py](../tests/test_integration.py). |
| Uma alteração nas regras poderia deixar resultados antigos na tela | Os controles invalidam o resultado da sessão. O filtro apenas muda a visualização. Veja `invalidate`, `reset_source` e `results` em [app.py](../app.py). |

## Participação de ChatGPT e Codex

O mantenedor estabeleceu o escopo, os requisitos e a sequência de entregas por issue. O ChatGPT apoiou a estruturação das tarefas e a discussão das decisões técnicas. O Codex escreveu e alterou código, testes e documentação, executou verificações no ambiente de nuvem e preparou pull requests. A revisão, a execução no computador pessoal e a autorização de publicação cabem ao mantenedor.

Na entrevista, identifique o que você especificou, o que a IA implementou e o que você verificou pessoalmente. Mostre um teste e explique por que ele falharia sem a correção. Os resultados da suíte descrevem o projeto. Eles não medem domínio individual, experiência profissional ou ganhos em produção.

## Roteiro de aproximadamente dois minutos

Antes de começar, abra a aplicação e deixe [products.xlsx](../examples/products.xlsx) à mão. Reserve alguns segundos em cada etapa para interagir com a tela.

**0–20 s · O problema**

“Antes de usar uma planilha de estoque, preciso saber se os dados estão completos. Se uma quantidade está zerada, o produto pode estar esgotado. Se está vazia, falta informação. O Data Quality Validator ajuda a localizar essa diferença sem modificar a planilha.”

**20–45 s · Importação**

“Vou carregar um arquivo fictício de Excel e escolher a aba Estoque. A prévia mostra dois produtos. O código do primeiro mantém os zeros à esquerda porque foi armazenado como texto. Também posso trabalhar com CSV em UTF-8 e selecionar o delimitador.”

**45–70 s · Validação**

“Marco quantidade como obrigatória e clico em Validar dados. O zero passa e o segundo registro gera um alerta. Um registro válido em dois dá 50% de qualidade pelas regras escolhidas. Se eu mudar uma regra, preciso validar novamente.”

**70–95 s · Resultado**

“Posso filtrar os alertas e baixar o relatório completo. Ele informa registro, coluna, regra e descrição. Uma mesma linha pode gerar vários alertas. No exemplo do README, quatro registros produzem cinco ocorrências. Para o indicador, cada registro afetado conta uma vez.”

**95–120 s · Engenharia e limites**

“Separei a interface das etapas de leitura, validação e cálculo. O projeto teve apoio do ChatGPT e do Codex, inclusive na implementação e nos testes. A suíte roda no GitHub Actions. O processamento usa a tabela inteira em memória. Para volumes maiores, eu começaria medindo o consumo e investigando duplicatas entre blocos.”

## Dez perguntas técnicas de entrevista

### 1. Por que usar o módulo csv junto com Pandas?

O [leitor](../src/reader.py) usa `csv.reader` para interpretar aspas, delimitadores e registros multilinha. Depois verifica o cabeçalho e monta um DataFrame com `dtype=object`. Assim, `NA` e `001` continuam textos. No XLSX, o OpenPyXL fornece os valores armazenados e seus tipos.

### 2. Como encontrar todas as linhas duplicadas, inclusive a primeira?

Em [rules.py](../src/rules.py), `_duplicate_records` cria uma chave com todas as colunas e registra a primeira posição. Quando a chave reaparece, adiciona ambas as posições a um conjunto. Os tipos distinguem `False` de zero. Com R registros e C colunas, a construção das chaves exige em média trabalho proporcional a R × C e pode guardar uma chave por linha distinta.

### 3. Como impedir três alertas para um único campo vazio?

A função `_check` em [rules.py](../src/rules.py) verifica ausências antes de tipo e faixa. Se o campo for obrigatório, retorna uma ocorrência. Se for opcional, encerra sem erro. Zero segue para as verificações numéricas. Uma duplicidade do registro continua sendo uma ocorrência independente.

### 4. Como preservar a precisão perto de um limite?

[parse_limit](../src/config.py) interpreta o separador escolhido e constrói um Decimal a partir de texto. A [regra numérica](../src/rules.py) usa comparações estritas para detectar valores fora da faixa. Um valor igual ao máximo passa. Um número já arredondado na origem não recupera precisão perdida.

### 5. Como tratar datas ambíguas?

A função `_is_date` em [rules.py](../src/rules.py) aceita datas tipadas do Excel. Para texto, exige o padrão AAAA-MM-DD e verifica se a data existe no calendário. Assim, 2024-02-29 passa, enquanto 2023-02-29 e 01/02/2024 falham.

### 6. Como evitar um percentual negativo?

[calculate_metrics](../src/metrics.py) conta ocorrências por regra com Counter e registros afetados com um conjunto. Subtrai o tamanho do conjunto do total. Divide o número de registros válidos pelo total e multiplica por cem. Com zero registros, retorna `None` para evitar uma porcentagem enganosa.

### 7. Como distinguir erro de configuração de erro nos dados?

[validate_data](../src/config.py) chama `validate_config` antes de aplicar as regras. Uma coluna inexistente ou um mínimo maior que o máximo interrompe a operação com uma mensagem. Já uma quantidade negativa sob uma regra válida gera uma ocorrência vinculada ao registro.

### 8. Como evitar resultados desatualizados no Streamlit?

[app.py](../app.py) guarda as ocorrências em `st.session_state`. Mudanças na entrada ou nas regras removem o resultado. Filtrar a tabela mantém a lista completa disponível para download. Os [testes da interface](../tests/test_app.py) simulam essas mudanças.

### 9. Por que colocar aspas no CSV é insuficiente para proteger contra fórmulas?

As aspas delimitam campos. Ao importar o arquivo, uma planilha ainda pode interpretar o conteúdo como fórmula. Em [export.py](../src/export.py), `_safe_text` verifica prefixos como `=`, `+`, `-` e `@`, inclusive após espaços e controles. Os nomes das colunas continuam no relatório e merecem revisão antes do compartilhamento.

### 10. O que os testes de integração comprovam e o que fica de fora?

[test_integration.py](../tests/test_integration.py) percorre três formatos de entrada até o CSV, compara os indicadores, confere as ocorrências e verifica a preservação dos dados. O [workflow](../.github/workflows/tests.yml) roda pytest em Linux com Python 3.12. A execução no notebook, a inspeção visual e o desempenho em arquivos grandes exigem verificações próprias.

## Revisão antes da divulgação

| Critério | Evidência disponível | Ação do mantenedor |
|---|---|---|
| Requisitos e funcionalidades | [RF01 a RF08](requirements.md), amostras e [testes](../tests) | Confirmar o fluxo no equipamento de apresentação |
| Organização, padrões e correções | [Módulos](../src), nomes em inglês, mensagens em português e testes de regressão | Revisar a legibilidade. A CI não inclui verificador de estilo |
| Instalação e demonstração | [README](../README.md), capturas e execução em ambiente isolado | Repetir a instalação e o download no Linux Mint 22.2 |
| Repositório e privacidade | Histórico de mudanças e [limitações](limitations.md) | Revisar autoria, contatos, menções a terceiros e arquivos locais. Aprovar o PR e decidir separadamente sobre visibilidade |
| Currículo, LinkedIn e aprendizado | Textos, roteiro e perguntas deste guia | Ajustar as afirmações à participação real, ensaiar sem leitura e conferir a planilha pessoal de critérios |
