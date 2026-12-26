# Requisitos do MVP — Data Quality Validator

## Problema e objetivo
Planilhas com registros repetidos, campos faltantes, tipos incorretos ou valores fora dos limites podem comprometer análises e decisões. A aplicação identifica inconsistências de forma transparente e gera um relatório para revisão, sem alterar os dados originais.

## Público
Profissionais de qualidade de dados, BI, suporte operacional e áreas de negócio que precisam verificar uma planilha antes de utilizá-la.

## Requisitos funcionais
| ID | Requisito | Aceite |
| --- | --- | --- |
| RF01 | Importar CSV e XLSX | Aceitar CSV UTF-8 (incluindo BOM), com delimitador configurável entre vírgula e ponto e vírgula; permitir escolher uma planilha do XLSX. Exibir erro claro para arquivos vazios, inválidos ou ilegíveis. |
| RF02 | Identificar duplicidades | Identificar todas as linhas que fazem parte de grupos com registros exatamente iguais em todas as colunas. |
| RF03 | Verificar campos obrigatórios | Detectar nulos, strings vazias e strings compostas apenas por espaços nas colunas selecionadas; zero não é vazio. |
| RF04 | Validar tipos | Validar texto, inteiro, decimal e data conforme regras explícitas. Preservar os valores originais; não converter identificadores automaticamente. |
| RF05 | Validar faixas numéricas | Permitir limite mínimo e/ou máximo por coluna; valores nos limites são válidos. Valores que não possam ser interpretados como numéricos devem ser identificados. |
| RF06 | Configurar regras | Escolher colunas, tipos e limites pela interface; informar configurações inválidas e colunas ausentes. |
| RF07 | Apresentar resultados | Exibir quantidade de registros, registros afetados, ocorrências por tipo e percentagem de registros sem inconsistências. |
| RF08 | Exportar relatório | Exportar CSV de inconsistências, com número do registro, coluna, regra e descrição. Sem alterar o arquivo original. |

## Regras de interpretação
- O cabeçalho é obrigatório e deve conter nomes de coluna únicos e não vazios. Rejeitar ambiguidades com mensagem clara.
- A numeração de registros visível começa em 1 após o cabeçalho (não é o número físico da linha em um CSV multilinha).
- Uma linha pode ter várias ocorrências; contar linhas afetadas uma única vez. Uma duplicidade de linha inteira usa uma ocorrência por registro duplicado; campo de coluna pode indicar registro completo.
- Qualidade dos registros = (registros sem inconsistência / total de registros) × 100. Para dados sem registros, apresentar “não aplicável”, sem confundir com 0% ou 100%.
- Por padrão, números usam ponto como separador decimal; permitir selecionar vírgula decimal explicitamente. Datas textuais usam formato ISO YYYY-MM-DD no MVP; datas tipadas do Excel devem ser reconhecidas. Não adivinhar formatos ambíguos.
- Valores vazios geram ocorrência quando o campo é obrigatório; não duplicar alertas de tipo/faixa para o mesmo valor ausente.
- Evitar fórmulas executáveis na exportação CSV: escapar campos textuais controlados pelo arquivo importado quando necessário.
- Não exportar valores originais sensíveis por padrão. Dados de entrada ficam no ambiente de execução, sem serviços externos.

## Exemplo de validação (dados fictícios)

| codigo | nome | quantidade | preco |
| --- | --- | --- | --- |
| A001 | Produto A | 10 | 5.50 |
| A002 |  | 0 | 12.00 |
| A003 | Produto C | -3 | texto |
| A001 | Produto A | 10 | 5.50 |

Configurar nome como obrigatório, quantidade inteira com mínimo 0 e preco decimal com mínimo 0. Espera-se duplicidade nos registros 1 e 4, campo vazio no registro 2, quantidade fora da faixa e preço inválido no registro 3. Zero no registro 2 é válido. São quatro registros afetados e cinco ocorrências; a qualidade dos registros é 0%.

## Fora do escopo
Banco de dados, login, integração com APIs externas, correção automática de dados, processamento de arquivos gigantes, XLS legado, OCR, comparação entre bases e machine learning. São possíveis evoluções somente após o MVP.

## Requisitos não funcionais
- Compatibilidade com Python 3.12 e Linux; dependências isoladas via `.venv` ou Docker.
- Interface em português, código modular em inglês, mensagens de erro compreensíveis.
- Testes automatizados com pytest e CI; dados sintéticos de exemplo.
- README com instalação e execução, demonstração funcional e limitações.
- GitHub privado durante desenvolvimento; nenhuma publicação sem aprovação do mantenedor.
