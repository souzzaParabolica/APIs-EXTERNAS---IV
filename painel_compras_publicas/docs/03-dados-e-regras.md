# Dados e regras do painel

## Contratos

O painel consulta o endpoint de contratos usando `dataVigenciaInicialMin` e `dataVigenciaInicialMax`, com base no intervalo escolhido pelo usuário. A paginação usa `pagina` e solicita até 500 registros por página.

Os indicadores e rankings são calculados sobre os registros retornados nas páginas selecionadas. O valor exibido nos gráficos e agrupamentos é `valorGlobal` do contrato; caso esse campo não esteja disponível no retorno, o painel usa `valorAcumulado` como alternativa.

O gráfico mensal agrupa contratos pela data inicial de vigência. O ranking de órgãos agrupa pelo nome do órgão, com o nome da unidade gestora como alternativa quando o nome do órgão não vier no registro.

## Fornecedores e ramo de negócio

A consulta cadastral aceita CNPJ/CPF e CNAE conforme os filtros disponíveis no endpoint de fornecedores. O CNAE é tratado como código numérico.

No ranking de contratos, o filtro por CNAE cruza os identificadores dos fornecedores dos contratos com os fornecedores devolvidos pela consulta CNAE. A cobertura desse cruzamento depende do limite de páginas e dos registros retornados pelo cadastro. A categoria é um filtro adicional baseado na classificação do próprio contrato.

## Mapa por UF

A UF é obtida pelo código da unidade gestora do contrato, cruzado com o cadastro de UASGs. O valor do contrato é agregado por UF e desenhado sobre os limites estaduais.

Como contratos e UASGs são consultados até o limite de páginas selecionado, o mapa pode refletir apenas parte dos dados disponíveis. Se uma unidade gestora não estiver nas páginas de UASGs carregadas, o contrato não entra na distribuição estadual.

## Exclusões e ausência de campos

Registros marcados como contrato excluído são removidos quando o campo correspondente está presente. Campos ausentes são apresentados sem valor ou ficam fora das agregações que dependem deles.
