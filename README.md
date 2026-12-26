# Data Quality Validator

Validador local de planilhas CSV e XLSX em Python. Permite identificar quais registros precisam de revisão antes de importar uma base para um sistema ou usá-la em um painel de BI. O arquivo de origem permanece intacto.

**Problema de negócio.** Em um controle de estoque, uma linha repetida pode inflar o saldo. Uma quantidade igual a zero pode ser válida, enquanto uma célula vazia indica falta de informação. A aplicação permite expressar essa diferença em regras por coluna e entrega um CSV com a localização e o motivo de cada alerta.

[Executar no Linux](#execução-no-linux) · [Testes](#testes) · [Requisitos](docs/requirements.md) · [Limitações](docs/limitations.md) · [Guia de apresentação](docs/portfolio.md)

![Resultado real do exemplo fictício com quatro registros afetados e cinco ocorrências](docs/screenshots/resultado.png)

## Demonstração

### Estoque em duas linhas

1. Abra [products.xlsx](examples/products.xlsx) na aplicação e selecione a aba **Estoque**.
2. Em **Colunas obrigatórias**, escolha `quantidade`. Clique em **Validar dados**.
3. O primeiro registro tem quantidade zero e passa. O segundo está vazio. O painel mostra **1 ocorrência, 1 registro válido e 50% de qualidade**.
4. Clique em **Baixar relatório completo**. Confira o registro 2 e a regra de campo obrigatório. Troque para a aba **Produtos** e observe que o resultado anterior desaparece.

Para comparar delimitadores, use [products.csv](examples/products.csv) com vírgula e [products_bom.csv](examples/products_bom.csv) com ponto e vírgula. Ambos devem preservar o código `0007` e o nome `Café, 500 g`.

![Tela inicial do Streamlit com seletor de arquivo e instruções em português](docs/screenshots/inicio.png)

### Como reproduzir o painel da primeira captura

Salve o conteúdo fictício abaixo como `produtos.csv` em UTF-8 fora do repositório.

```csv
codigo,nome,quantidade,preco
A001,Produto A,10,5.50
A002,,0,12.00
A003,Produto C,-3,texto
A001,Produto A,10,5.50
```

Selecione vírgula como delimitador e ponto como separador decimal. Marque `nome` como obrigatório. Em **Colunas com tipo ou limites**, escolha `quantidade` como inteiro e `preco` como decimal. Defina mínimo zero para ambos e valide.

| Registro após o cabeçalho | Motivo da revisão | Ocorrências |
|---|---|---:|
| 1 e 4 | Linhas idênticas em todas as colunas | 2 |
| 2 | Nome ausente | 1 |
| 3 | Quantidade negativa e preço incompatível com decimal | 2 |

**Por que cinco ocorrências em quatro registros?** O registro 3 falha em duas regras. O indicador conta cada registro afetado uma vez. A qualidade é a porcentagem de registros sem inconsistências sobre o total. Aqui o resultado é 0%. Uma tabela só com cabeçalho recebe “Não aplicável”.

## O que a aplicação verifica

- **Entrada** — CSV UTF-8 com ou sem BOM e uma aba XLSX por análise. A prévia mostra até dez registros. O leitor exige nomes de coluna textuais, únicos e preenchidos.
- **Regras** — duplicidades integrais, obrigatoriedade, texto, inteiro, decimal, data e limites numéricos inclusivos. Datas textuais seguem AAAA-MM-DD. O leitor também reconhece datas tipadas do Excel.
- **Revisão** — indicadores, gráfico por regra e tabela filtrável. Alterar arquivo, aba, delimitador ou regras invalida o resultado anterior.
- **Saída** — CSV UTF-8 com BOM, registro, coluna, regra e descrição. O filtro afeta a tela. O download inclui todas as ocorrências e omite os valores originais das células.

## Execução no Linux

No Linux Mint 22.2, use Git e escolha entre Python 3.12 com suporte a `venv` e Docker com BuildKit. Para clonar um repositório privado, é necessário ter acesso no GitHub. Se já houver uma cópia, abra a raiz do projeto.

```bash
git clone https://github.com/Levibdo/data-quality-validator-portfolio.git
cd data-quality-validator-portfolio
```

### Ambiente virtual

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
python -m streamlit run app.py --server.address=127.0.0.1
```

Abra `http://127.0.0.1:8501`. Encerre com Ctrl+C. Em um novo terminal, ative a mesma `.venv` antes de executar Python.

### Docker

Com o Docker ativo e a porta 8501 livre, execute na raiz do projeto.

```bash
docker build -t data-quality-validator:portfolio .
docker run --rm -p 127.0.0.1:8501:8501 data-quality-validator:portfolio
```

Abra o mesmo endereço. A imagem executa o Streamlit com usuário sem privilégios e contém apenas dependências de execução. Em uma rede com proxy TLS cuja autoridade já é confiável no Linux, substitua o comando de build pelo seguinte para montar temporariamente os certificados durante a instalação.

```bash
docker build --secret id=ca_bundle,src=/etc/ssl/certs/ca-certificates.crt -t data-quality-validator:portfolio .
```

## Arquitetura e tecnologias

A interface coordena o fluxo. As funções de leitura, validação, agregação e exportação também podem ser usadas diretamente em Python.

```mermaid
flowchart TD
    A["Arquivo CSV ou XLSX"] --> B["reader.py · leitura"]
    B --> C["DataFrame e prévia"]
    C --> D["config.py · conferir configuração"]
    U["Regras selecionadas no Streamlit"] --> D
    D -->|Configuração válida| E["rules.py · validar registros"]
    D -->|Erro| F["Mensagem para revisão"]
    E --> G["Lista de ocorrências"]
    G --> H["metrics.py · indicadores"]
    C -->|Total de registros| H
    G --> I["export.py · preparar relatório"]
    H --> J["Painel e gráfico"]
    I --> K["Tabela filtrável e CSV completo"]
```

| Local | Responsabilidade |
|---|---|
| [app.py](app.py) e [.streamlit](.streamlit/config.toml) | Interface, estado da sessão e tema com Streamlit 1.69.0 |
| [src/reader.py](src/reader.py) | Leitura com csv da biblioteca padrão e OpenPyXL 3.1.5. Tabelas em Pandas 3.1.2 |
| [src/config.py](src/config.py) e [src/rules.py](src/rules.py) | Conferência das regras, interpretação numérica com Decimal e identificação de ocorrências |
| [src/metrics.py](src/metrics.py) e [src/export.py](src/export.py) | Indicadores e relatório com proteção contra fórmulas |
| [examples](examples) e [docs](docs) | Amostras fictícias, requisitos, capturas e material de apresentação |
| [tests](tests) e [GitHub Actions](.github/workflows/tests.yml) | Testes unitários, integração e interface com pytest 9.2.0 e AppTest |
| [Dockerfile](Dockerfile), [requirements.txt](requirements.txt) e [requirements-dev.txt](requirements-dev.txt) | Ambiente Python 3.12 e versões das dependências diretas |

## Testes

**136 testes passaram** na revisão do MVP em ambiente virtual Linux com Python 3.12. A contagem inclui testes parametrizados. O GitHub Actions executa a suíte em pushes e pull requests para `main`. A verificação no navegador e o build Docker são etapas separadas da CI.

Para repetir apenas o fluxo completo de arquivo a relatório ou verificar a interface, use a mesma `.venv`.

```bash
python -m pytest -q tests/test_integration.py
python -m pytest -q tests/test_app.py
```

Os [testes integrados](tests/test_integration.py) reproduzem a primeira captura em CSV, CSV com BOM e XLSX, conferem o conteúdo exportado e comparam a entrada antes e depois do processamento.

## Privacidade e limites

O arquivo vai para a máquina que executa o Streamlit. Para mantê-lo no seu computador, execute localmente. O leitor usa um diretório temporário e o remove ao terminar ou tratar erros. Revise nomes de colunas e limites antes de compartilhar o relatório. Guarde planilhas e relatórios particulares preferencialmente fora do repositório ou em `data_local/` (pasta local ignorada pelo Git). Não versione dados reais ou credenciais.

A tabela inteira fica em memória. A aplicação não calcula fórmulas do Excel nem recupera zeros presentes apenas na máscara numérica. Armazene identificadores como texto. Confira o delimitador na prévia, pois uma escolha incorreta pode gerar uma única coluna aparentemente válida. Consulte as [limitações detalhadas](docs/limitations.md).

## Possíveis evoluções

- Medir tempo e memória em bases sintéticas maiores antes de avaliar leitura em blocos.
- Permitir reutilizar regras entre arquivos com o mesmo esquema.
- Comparar duas versões de uma base para investigar mudanças de qualidade.

Essas propostas ficam fora do MVP atual. O [guia de portfólio](docs/portfolio.md) detalha as decisões técnicas e o uso de ChatGPT e Codex no desenvolvimento.

[Licença MIT](LICENSE)
