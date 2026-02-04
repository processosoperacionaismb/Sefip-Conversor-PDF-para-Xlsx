# Sefip-Conversor-PDF-para-Xlsx

Analisador de Arquivos GFIP 📑
Script Python para extração automatizada de dados de arquivos PDF da GFIP. Ele lê múltiplos documentos, organiza informações de empresas e trabalhadores, e gera relatórios detalhados em Excel, CSV e JSON.

🚀 Como usar em 3 passos
1. Preparação do ambiente
Certifique-se de ter o Python instalado. Instale as dependências necessárias via terminal:

Bash
pip install PyPDF2 pandas openpyxl
2. Organização dos arquivos
Coloque todos os arquivos PDF da GFIP que você deseja analisar em uma única pasta (pode ser a mesma pasta do script).

3. Execução
Execute o script:

Bash
python nome_do_seu_script.py
O programa pedirá o caminho da pasta. Se os PDFs estiverem na mesma pasta do script, apenas aperte Enter.

📊 O que você recebe (Saída)
Após o processamento, uma pasta chamada relatorios/ será criada contendo:

Excel (.xlsx): Relatório completo com abas separadas para Resumo, Dados das Empresas e Lista de Trabalhadores.

CSV: Arquivos simplificados para importar em outros sistemas ou bancos de dados.

JSON: Dados estruturados para integração com outras ferramentas de TI.

🛠️ Recursos Extraídos
Empresa: CNPJ, Razão Social, Competência, Código FPAS, Valores devidos à Previdência.

Trabalhadores: Nome, NIT, CBO, Remuneração Mensal, 13º Salário, Admissão/Demissão e Bases de Cálculo.

Estatísticas: O script exibe no terminal um resumo financeiro e contagem de funcionários processados.

⚠️ Observações
O script utiliza Expressões Regulares (Regex) para localizar os campos. Se o layout do PDF mudar drasticamente, os padrões podem precisar de ajuste.

Para PDFs digitalizados (fotos/scans), este script não funcionará, pois requer PDFs com texto selecionável.
