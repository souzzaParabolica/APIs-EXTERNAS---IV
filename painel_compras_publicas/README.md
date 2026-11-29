# Painel de Compras Públicas Federais

Aplicação em Python para consultar contratos e fornecedores cadastrados no SICAF pela API de Dados Abertos do Compras.gov.br.

## Recursos

- Filtros por período de vigência e limite de páginas consultadas.
- Série mensal de valores contratados e ranking de órgãos.
- Ranking dos 10 fornecedores por valor global, com filtro pela categoria do contrato.
- Mapa por UF da unidade gestora.
- Consulta de fornecedores por CNPJ ou CNAE.
- Exportação dos resultados em CSV.

## Como executar

1. Instale o Python 3.10 ou superior.
2. No terminal, dentro desta pasta, execute `python -m venv .venv`.
3. Ative o ambiente virtual e instale as dependências com `pip install -r requirements.txt`.
4. Inicie o painel com `streamlit run app.py`.

O aplicativo precisa de conexão à internet para consultar a API e carregar os limites estaduais do mapa. A API limita a paginação a 500 registros por página; o painel permite escolher até 20 páginas por consulta.

## Fontes

- API: https://dadosabertos.compras.gov.br/swagger-ui/index.html
- Manual: https://www.gov.br/compras/pt-br/acesso-a-informacao/manuais/manual-dados-abertos/manual-api-compras.pdf

## Documentação do projeto

A pasta [`docs`](docs/README.md) reúne a visão geral, instruções de execução, regras de leitura dos dados, fontes e limitações do painel.
