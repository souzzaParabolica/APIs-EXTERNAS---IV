# Fontes e limitações

## Fontes

- [API de Dados Abertos do Compras.gov.br](https://dadosabertos.compras.gov.br/swagger-ui/index.html): documentação navegável dos módulos e endpoints.
- [Manual de Dados Abertos da API](https://www.gov.br/compras/pt-br/acesso-a-informacao/manuais/manual-dados-abertos/manual-api-compras.pdf): parâmetros, paginação e campos de retorno de contratos, fornecedores e UASGs.
- [GeoJSON das unidades federativas](https://github.com/codeforgermany/click_that_hood/blob/main/public/data/brazil-states.geojson): limites estaduais usados na visualização do mapa.

## Limitações de interpretação

- O painel consulta apenas o número de páginas definido pelo usuário, limitado a 20 páginas de até 500 registros por endpoint. Os totais apresentados são dos registros consultados, e não necessariamente de toda a base.
- A seleção de período usa as datas de início de vigência aceitas pelo endpoint de contratos.
- O ranking usa o valor global registrado para cada contrato; não representa pagamentos efetivamente realizados.
- O mapa representa a UF da unidade gestora, não a UF do fornecedor.
- O filtro CNAE depende da disponibilidade do fornecedor no cadastro e da paginação selecionada.
- O mapa depende de acesso à API e ao arquivo GeoJSON externo.
- A disponibilidade e a atualização dos dados dependem dos serviços oficiais do Compras.gov.br.
