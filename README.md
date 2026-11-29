# APIs Externas — Projetos Acadêmicos em Python

Este repositório reúne três projetos acadêmicos em Python voltados à consulta, ao tratamento e à análise de dados provenientes de APIs públicas e externas:

1. **Dashboard de Indicadores Econômicos Brasileiros** (`dashboard-indicadores-economicos-brasileiros/`)
2. **Monitor Agro-Climático** (`monitor-agro-climatico/`)
3. **Painel de Compras Públicas** (`painel_compras_publicas/`)

## Visão geral dos projetos

| Pasta | Projeto | Arquivo principal | Documentação adicional |
| --- | --- | --- | --- |
| `dashboard-indicadores-economicos-brasileiros/` | Dashboard de Indicadores Econômicos Brasileiros | `app.py` | `README.md` local |
| `monitor-agro-climatico/` | Monitor Agro-Climático | `main.py` | — |
| `painel_compras_publicas/` | Painel de Compras Públicas | `app.py` | `README.md` e pasta `docs/` |

---

## 1. Dashboard de Indicadores Econômicos Brasileiros

Um projeto acadêmico em Python para consultar séries do Banco Central (SGS) e do Ipeadata (OData), comparar seus movimentos e estudar a relação entre dois indicadores.

### O que o projeto faz

- Busca até cinco indicadores em uma única consulta.
- Compara tendências em um gráfico interativo com todas as séries iniciando em 100.
- Calcula a correlação de Pearson entre dois indicadores e mostra um gráfico de dispersão com linha de tendência.
- Converte observações para uma referência mensal sem inventar valores para períodos sem observação.
- Permite informar códigos de outras séries numéricas das duas fontes.
- Permite filtrar séries regionais do Ipeadata por nível territorial e código.

### Tecnologias

Python, Streamlit, Requests, Pandas, Matplotlib e Plotly.

### Como executar

1. Instale o Python 3.10 ou mais recente.
2. Abra um terminal na pasta do projeto e crie um ambiente virtual:

   ```bash
   cd dashboard-indicadores-economicos-brasileiros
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

### Indicadores incluídos

| Fonte | Indicador | Código |
| --- | --- | --- |
| Banco Central (SGS) | Selic acumulada no mês | `4390` |
| Banco Central (SGS) | IPCA — variação mensal | `433` |
| Banco Central (SGS) | Dólar — venda, fim do período | `1` |
| Ipeadata | Selic acumulada no mês | `BM12_TJOVER12` |
| Ipeadata | IPCA — variação mensal | `PRECOS12_IPCAG12` |
| Ipeadata | Câmbio comercial — média mensal | `BM_ERV` |

Os códigos do catálogo são exemplos didáticos. O campo “Outros códigos” aceita séries numéricas adicionais: use `BCB:CODIGO` ou `IPEADATA:CODIGO`, separando as séries por vírgulas. Por exemplo: `BCB:432, IPEADATA:BM12_TJOVER12`. Para uma série regional, escolha o nível territorial na barra lateral e, se necessário, informe o código do território. Sem essa escolha, o painel tenta usar a observação nacional.

### Como ler os gráficos

- **Base 100:** cada série com primeiro valor positivo é dividida por esse valor e multiplicada por 100. Assim, 110 representa uma alta de 10% em relação ao início da série. Uma série que começa em zero ou em valor negativo não entra nesse gráfico, pois a divisão não seria adequada. A transformação permite comparar trajetórias, mas não compara unidades ou valores absolutos.
- **Frequências diferentes:** as datas são agrupadas por mês, usando a última observação disponível daquele mês. Meses sem dados continuam vazios. Isso evita transformar uma observação trimestral ou anual em vários valores mensais repetidos. A correlação usa somente os meses que têm dados para os dois indicadores; se as frequências forem diferentes, a amostra pode ficar menor.
- **Correlação:** o coeficiente de Pearson varia de -1 a 1 e resume a associação linear entre as observações alinhadas. Correlação não prova que um indicador causa o outro.

### Fontes e referências

- [API de dados abertos do Banco Central — SGS](https://dadosabertos.bcb.gov.br/dataset/sgs)
- [Documentação da API OData do Ipeadata](https://www.ipeadata.gov.br/api/)

---

## 2. Monitor Agro-Climático

Projeto em Python (`monitor-agro-climatico/`) voltado à coleta e ao monitoramento de dados agro-climáticos a partir de APIs externas.

### O que o projeto faz

- Consulta dados meteorológicos e/ou agro-climáticos via requisições HTTP em Python (`main.py`).
- `[Completar com as funcionalidades específicas implementadas em monitor-agro-climatico/main.py, como filtros por município/estação, variáveis climáticas analisadas e formato de saída]`.

### Tecnologias

- Python 3.10+
- Dependências listadas em `monitor-agro-climatico/requirements.txt` (`[ex.: Requests, Pandas, etc.]`)

### Como executar

1. Acesse a pasta do projeto e crie um ambiente virtual:

   ```bash
   cd monitor-agro-climatico
   python -m venv .venv
   ```

2. Ative o ambiente virtual:

   **Windows PowerShell**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Linux ou macOS**

   ```bash
   source .venv/bin/activate
   ```

3. Instale as dependências e execute o script principal:

   ```bash
   pip install -r requirements.txt
   python main.py
   ```

### Fontes e referências

- `[Informar as APIs utilizadas em main.py, como INMET, Open-Meteo, NASA POWER ou Embrapa, e se há necessidade de chave de acesso]`

---

## 3. Painel de Compras Públicas

Aplicação interativa em Python (`painel_compras_publicas/`) dedicada à consulta, consolidação e visualização de dados de compras públicas.

### O que o projeto faz

- Apresenta indicadores e visualizações sobre processos de compras públicas a partir de dados abertos.
- Aplica regras de filtragem, agregação e tratamento descritas na documentação interna do projeto (`painel_compras_publicas/docs/`).
- `[Completar com os recortes específicos implementados em painel_compras_publicas/app.py, como órgãos, modalidades, períodos e métricas exibidas]`.

### Tecnologias

- Python 3.10+
- Dependências listadas em `painel_compras_publicas/requirements.txt` (`[ex.: Streamlit, Requests, Pandas, Plotly, etc.]`)

### Como executar

1. Acesse a pasta do projeto e crie um ambiente virtual:

   ```bash
   cd painel_compras_publicas
   python -m venv .venv
   ```

2. Ative o ambiente virtual:

   **Windows PowerShell**

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Linux ou macOS**

   ```bash
   source .venv/bin/activate
   ```

3. Instale as bibliotecas e inicie a aplicação:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

### Documentação detalhada do projeto

Este módulo possui documentação própria organizada em `painel_compras_publicas/docs/`:

- [Índice da documentação](painel_compras_publicas/docs/README.md)
- [01 — Visão Geral](painel_compras_publicas/docs/01-visao-geral.md)
- [02 — Instalação e Uso](painel_compras_publicas/docs/02-instalacao-e-uso.md)
- [03 — Dados e Regras](painel_compras_publicas/docs/03-dados-e-regras.md)
- [04 — Fontes e Limitações](painel_compras_publicas/docs/04-fontes-e-limitacoes.md)

### Fontes e referências

- `[Informar os portais/APIs documentados em docs/04-fontes-e-limitacoes.md, como Portal Nacional de Contratações Públicas (PNCP), Compras.gov.br ou Portal da Transparência]`

---

## Estrutura do repositório

```text
APIs Externas - IV/
├── README.md                                          # Visão geral e guia dos 3 projetos
├── dashboard-indicadores-economicos-brasileiros/
│   ├── app.py                                         # Interface e visualizações
│   ├── requirements.txt                               # Bibliotecas necessárias
│   ├── .gitignore                                     # Arquivos locais ignorados pelo Git
│   └── README.md                                      # Documentação específica do dashboard
├── monitor-agro-climatico/
│   ├── main.py                                        # Script principal de coleta/análise
│   ├── requirements.txt                               # Bibliotecas necessárias
│   └── .gitignore                                     # Arquivos locais ignorados pelo Git
└── painel_compras_publicas/
    ├── app.py                                         # Aplicação principal do painel
    ├── requirements.txt                               # Bibliotecas necessárias
    ├── README.md                                      # Documentação específica do painel
    └── docs/
        ├── README.md                                  # Índice da documentação
        ├── 01-visao-geral.md                          # Escopo e objetivos
        ├── 02-instalacao-e-uso.md                     # Passo a passo de execução
        ├── 03-dados-e-regras.md                       # Tratamento e regras de negócio
        └── 04-fontes-e-limitacoes.md                  # APIs consultadas e limitações
```

## Aviso acadêmico

Estes projetos têm finalidade educativa. Órgãos públicos e provedores de dados podem atualizar endpoints, códigos, disponibilidade e valores sem aviso prévio. Consulte sempre as fontes originais ao utilizar os dados em trabalhos acadêmicos ou análises técnicas.