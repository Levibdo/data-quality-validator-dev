# AGENTS.md

## Objetivo
Desenvolver o Data Quality Validator como projeto de portfólio profissional, com entregas pequenas, revisáveis e compreensíveis pelo mantenedor. Leia `docs/requirements.md` e a issue correspondente antes de implementar.

## Ambiente e dependências
- O ambiente principal é Linux Mint 22.2, Python 3.12 e VS Code com Codex. Codex Cloud também será utilizado.
- Nunca instalar dependências do projeto diretamente no sistema operacional: não usar sudo, apt, pip global, --break-system-packages, npm global ou alterar configurações globais do sistema.
- Usar ambiente virtual local `.venv` ou container Docker. Em ambientes cloud, preferir o mesmo isolamento. Não versionar o ambiente virtual.
- Declarar dependências reproduzíveis no repositório; usar `python -m pip` somente dentro do ambiente virtual ou container. Solicitar ao mantenedor aprovação antes de introduzir novas dependências externas fora do escopo.
- Não exigir banco de dados, serviços pagos, credenciais ou APIs externas para o MVP.

## Arquitetura e qualidade
- Python 3.12; Pandas para dados, OpenPyXL para XLSX, Streamlit para interface e pytest para testes.
- Separar leitura, regras de qualidade, configuração, indicadores e exportação em módulos de `src/`; manter a UI em `app.py`; não misturar as regras de domínio com a interface.
- Escrever nomes de funções, módulos e variáveis em inglês. Documentação, mensagens da interface e explicações em português.
- Preferir funções pequenas, explícitas, com tipos quando úteis; evitar abstrações desnecessárias.
- Não alterar os dados originais silenciosamente. Informar erros claramente e não afirmar sucesso sem as verificações necessárias.
- Usar apenas dados fictícios ou públicos; não incluir dados pessoais ou empresariais reais, segredos, tokens, arquivos enviados por usuários ou credenciais. Não enviar dados importados para serviços externos.
- Testar casos válidos, inválidos e limítrofes; reportar comando, resultado e eventuais testes que não puderam ser executados.

## Fluxo de trabalho
1. Trabalhar em uma única issue por vez, seguindo as dependências. Não iniciar outro projeto até a validação final do atual.
2. Criar branch descritiva a partir de `main` (por exemplo, `feat/03-import-files`), mantendo alterações no escopo da issue.
3. Executar os testes relevantes antes de propor commit. Não inventar resultados de testes.
4. Abrir pull request para `main`, incluindo resumo, instruções de teste e link para a issue; nunca fazer merge, publicar o repositório ou fechar a issue por conta própria sem revisão do mantenedor.
5. Explicar ao mantenedor o código e as decisões técnicas, com exemplos. A execução e validação local serão realizadas pelo mantenedor.

## Comandos de referência (após a estrutura inicial)
Com ambiente virtual ativo e dependências instaladas apenas nele:
- `python -m pytest`
- `python -m streamlit run app.py`

Se o ambiente não estiver preparado, não executar instalações globais. Consulte o README da branch e informe o bloqueio.
