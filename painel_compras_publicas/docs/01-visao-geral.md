# Visão geral

## Objetivo

O painel facilita a consulta e a exploração de dados abertos de compras públicas federais. Ele reúne informações de contratos, unidades gestoras e fornecedores registrados no cadastro público do Compras.gov.br.

## Recursos

- Consulta de contratos por intervalo de data inicial de vigência.
- Indicadores de contratos, valor global consultado e fornecedores distintos.
- Evolução mensal dos valores globais dos contratos.
- Ranking dos dez fornecedores e dos dez órgãos com maior valor global.
- Filtro por categoria do contrato e, opcionalmente, pelo CNAE cadastrado do fornecedor.
- Mapa de valores por UF da unidade gestora responsável.
- Consulta cadastral de fornecedores por CNPJ ou CNAE.
- Exportação dos resultados consultados em CSV.

## Arquivos principais

- `app.py`: interface, consultas à API, agregações e visualizações.
- `requirements.txt`: bibliotecas necessárias.
- `README.md`: apresentação rápida e instruções resumidas.
- `docs/`: documentação detalhada do projeto.

## Tecnologias

Python, Streamlit, requests, pandas, Plotly e Folium. O mapa de estados é carregado como GeoJSON durante a execução.
