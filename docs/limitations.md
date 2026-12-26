# Limitações verificadas na revisão integrada

- **Importação.** O CSV deve estar em UTF-8, com ou sem BOM. Escolha o
  delimitador manualmente e confira a prévia. Um separador incorreto pode
  produzir uma única coluna válida. Uma linha com quantidade diferente de
  campos interrompe a importação. Um arquivo com cabeçalho válido e nenhum
  registro tem qualidade não aplicável.
- **Excel.** A análise considera uma aba por vez em arquivos XLSX. O leitor
  usa valores armazenados, sem reproduzir máscaras de exibição nem calcular
  fórmulas. Para preservar zeros iniciais, salve identificadores como texto.
- **Interpretação.** Uma data textual deve seguir AAAA-MM-DD. Números em
  texto não aceitam separador de milhares nem notação científica. O separador
  decimal escolhido também se aplica aos limites digitados.
- **Capacidade.** A aplicação lê novamente o arquivo em cada execução do
  Streamlit. A prévia mostra até dez registros, mas a leitura e a validação
  trabalham em memória com a tabela inteira. Não há garantia de desempenho
  para arquivos grandes.
- **Privacidade.** O upload chega à máquina onde o Streamlit está rodando.
  Para uso local, restrinja o acesso a 127.0.0.1. A leitura cria arquivos
  temporários que são removidos na conclusão ou em erros tratados. Uma
  interrupção abrupta do processo pode impedir essa limpeza.
- **Relatório.** O filtro afeta apenas a tela. O CSV inclui todas as
  ocorrências e omite os valores das células, mas preserva nomes de colunas
  e descrições com limites configurados. Confira esses campos antes de
  compartilhar. Textos com possíveis fórmulas recebem um apóstrofo inicial.
