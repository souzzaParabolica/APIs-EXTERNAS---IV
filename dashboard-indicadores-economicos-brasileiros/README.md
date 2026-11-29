# Dashboard de Indicadores Econômicos Brasileiros

Um projeto acadêmico em Python para consultar séries do Banco Central (SGS) e do Ipeadata (OData), comparar seus movimentos e estudar a relação entre dois indicadores.

## O que o projeto faz

- Busca até cinco indicadores em uma única consulta.
- Compara tendências em um gráfico interativo com todas as séries iniciando em 100.
- Calcula a correlação de Pearson entre dois indicadores e mostra um gráfico de dispersão com linha de tendência.
- Converte observações para uma referência mensal sem inventar valores para períodos sem observação.
- Permite informar códigos de outras séries numéricas das duas fontes.
- Permite filtrar séries regionais do Ipeadata por nível territorial e código.

## Tecnologias

Python, Streamlit, Requests, Pandas, Matplotlib e Plotly.

## Como executar

1. Instale o Python 3.10 ou mais recente.
2. Abra um terminal nesta pasta e crie um ambiente virtual:

   ```bash
   python -m venv .venv
   ```

3. Ative o ambiente virtual:

   **Windows PowerShell**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Linux ou macOS**

   ```bash
   source .venv/bin/activate
   ```

4. Instale as bibliotecas e inicie o painel:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

O navegador abrirá o dashboard. É necessária conexão com a internet para consultar as APIs públicas. Não é preciso criar uma chave de acesso.

## Indicadores incluídos

| Fonte | Indicador | Código |
| --- | --- | --- |
| Banco Central (SGS) | Selic acumulada no mês | `4390` |
| Banco Central (SGS) | IPCA — variação mensal | `433` |
| Banco Central (SGS) | Dólar — venda, fim do período | `1` |
| Ipeadata | Selic acumulada no mês | `BM12_TJOVER12` |
| Ipeadata | IPCA — variação mensal | `PRECOS12_IPCAG12` |
| Ipeadata | Câmbio comercial — média mensal | `BM_ERV` |

Os códigos do catálogo são exemplos didáticos. O campo “Outros códigos” aceita séries numéricas adicionais: use `BCB:CODIGO` ou `IPEADATA:CODIGO`, separando as séries por vírgulas. Por exemplo: `BCB:432, IPEADATA:BM12_TJOVER12`. Para uma série regional, escolha o nível territorial na barra lateral e, se necessário, informe o código do território. Sem essa escolha, o painel tenta usar a observação nacional.

## Como ler os gráficos

**Base 100:** cada série com primeiro valor positivo é dividida por esse valor e multiplicada por 100. Assim, 110 representa uma alta de 10% em relação ao início da série. Uma série que começa em zero ou em valor negativo não entra nesse gráfico, pois a divisão não seria adequada. A transformação permite comparar trajetórias, mas não compara unidades ou valores absolutos.

**Frequências diferentes:** as datas são agrupadas por mês, usando a última observação disponível daquele mês. Meses sem dados continuam vazios. Isso evita transformar uma observação trimestral ou anual em vários valores mensais repetidos. A correlação usa somente os meses que têm dados para os dois indicadores; se as frequências forem diferentes, a amostra pode ficar menor.

**Correlação:** o coeficiente de Pearson varia de -1 a 1 e resume a associação linear entre as observações alinhadas. Correlação não prova que um indicador causa o outro.

## Fontes e referências

- [API de dados abertos do Banco Central — SGS](https://dadosabertos.bcb.gov.br/dataset/sgs)
- [Documentação da API OData do Ipeadata](https://www.ipeadata.gov.br/api/)

Este projeto é educativo. O Banco Central e o Ipea podem atualizar códigos, disponibilidade e valores. Consulte a fonte original ao usar os dados em trabalhos acadêmicos.

## Estrutura

```text
├── app.py             # Interface e visualizações
├── requirements.txt   # Bibliotecas necessárias
├── .gitignore         # Arquivos locais que o Git deve ignorar
└── README.md          # Instalação, conceitos e fontes
```
