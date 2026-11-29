# Instalação e uso

## Requisitos

- Python 3.10 ou superior.
- Acesso à internet para consultar os serviços de dados e carregar o mapa.

## Preparar e iniciar

Abra um terminal na pasta do projeto e execute:

```text
python -m venv .venv
```

Ative o ambiente virtual:

```text
.venv\Scripts\activate
```

Instale as dependências e inicie o painel:

```text
pip install -r requirements.txt
streamlit run app.py
```

O Streamlit abrirá o painel no navegador. Para encerrar, interrompa o processo no terminal.

## Usar a área Contratos

1. Escolha as datas inicial e final de vigência na barra lateral.
2. Defina o número máximo de páginas a consultar.
3. Use os filtros de categoria e CNAE para refinar o ranking.
4. Consulte os gráficos, o mapa e a tabela de órgãos.
5. Baixe a consulta completa de contratos pelo botão CSV.

## Usar a área Fornecedores SICAF

Informe um CNPJ/CPF, um código CNAE ou ambos e selecione quantas páginas consultar. A tabela mostra os campos cadastrais retornados pela API e pode ser baixada em CSV.

## Paginação e cache

Cada página solicita até 500 registros, e a interface permite consultar no máximo 20 páginas por consulta. O limite evita buscas muito grandes por padrão. Resultados de contratos ficam em cache por 30 minutos; cadastros de fornecedores e UASGs ficam em cache por uma hora.
