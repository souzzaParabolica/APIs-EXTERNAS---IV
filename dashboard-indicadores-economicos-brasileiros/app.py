"""Dashboard introdutório para explorar indicadores econômicos brasileiros."""

from datetime import date
from urllib.parse import quote

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st


st.set_page_config(
    page_title="Indicadores Econômicos | Brasil",
    page_icon="📊",
    layout="wide",
)

BCB_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
IPEA_URL = "https://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{codigo}')"

CATALOGO = {
    "Selic — acumulada no mês (BCB)": ("BCB", "4390"),
    "IPCA — variação mensal (BCB)": ("BCB", "433"),
    "Dólar — venda, fim do período (BCB)": ("BCB", "1"),
    "Selic — acumulada no mês (Ipeadata)": ("IPEADATA", "BM12_TJOVER12"),
    "IPCA — variação mensal (Ipeadata)": ("IPEADATA", "PRECOS12_IPCAG12"),
    "Câmbio — média mensal (Ipeadata)": ("IPEADATA", "BM_ERV"),
}


def buscar_bcb(codigo: str, inicio: date, fim: date) -> pd.Series:
    parametros = {
        "formato": "json",
        "dataInicial": inicio.strftime("%d/%m/%Y"),
        "dataFinal": fim.strftime("%d/%m/%Y"),
    }
    resposta = requests.get(BCB_URL.format(codigo=codigo), params=parametros, timeout=30)
    resposta.raise_for_status()
    dados = resposta.json()
    if not dados:
        raise ValueError("A API do Banco Central não retornou observações nesse intervalo.")

    tabela = pd.DataFrame(dados)
    tabela["data"] = pd.to_datetime(tabela["data"], format="%d/%m/%Y", errors="coerce")
    tabela["valor"] = pd.to_numeric(tabela["valor"], errors="coerce")
    tabela = tabela.dropna(subset=["data", "valor"]).sort_values("data")
    if tabela.empty:
        raise ValueError("A série não tem valores numéricos no intervalo escolhido.")
    return pd.Series(tabela["valor"].to_numpy(), index=tabela["data"], name=codigo)


def buscar_ipea(
    codigo: str,
    inicio: date,
    fim: date,
    nivel_territorial: str,
    codigo_territorio: str,
) -> pd.Series:
    codigo_url = quote(codigo, safe="_")
    url = IPEA_URL.format(codigo=codigo_url)
    resposta = requests.get(url, timeout=30)
    resposta.raise_for_status()
    dados = resposta.json().get("value", [])
    if not dados:
        raise ValueError("A API do Ipeadata não encontrou valores para esse código.")

    tabela = pd.DataFrame(dados)
    tabela["VALDATA"] = pd.to_datetime(tabela["VALDATA"], errors="coerce", utc=True).dt.tz_convert(None)
    tabela["VALVALOR"] = pd.to_numeric(tabela["VALVALOR"], errors="coerce")

    if "NIVNOME" in tabela and tabela["NIVNOME"].fillna("").str.strip().ne("").any():
        if nivel_territorial:
            tabela = tabela[tabela["NIVNOME"].fillna("").str.casefold() == nivel_territorial.casefold()]
            if codigo_territorio and "TERCODIGO" in tabela:
                tabela = tabela[tabela["TERCODIGO"].astype(str) == codigo_territorio]
        else:
            tabela = tabela[tabela["NIVNOME"].fillna("").str.casefold().isin(["brasil", "país", "pais"])]
        if tabela.empty:
            raise ValueError(
                "Não encontrei observações para esse território. Confira o nível e o código informados."
            )

    tabela = tabela.dropna(subset=["VALDATA", "VALVALOR"])
    tabela = tabela[(tabela["VALDATA"].dt.date >= inicio) & (tabela["VALDATA"].dt.date <= fim)]
    tabela = tabela.sort_values("VALDATA").drop_duplicates("VALDATA", keep="last")
    if tabela.empty:
        raise ValueError("A série não tem valores numéricos no intervalo escolhido.")
    return pd.Series(tabela["VALVALOR"].to_numpy(), index=tabela["VALDATA"], name=codigo)


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_serie(
    fonte: str,
    codigo: str,
    inicio: date,
    fim: date,
    nivel_territorial: str,
    codigo_territorio: str,
) -> pd.Series:
    if fonte == "BCB":
        return buscar_bcb(codigo, inicio, fim)
    return buscar_ipea(codigo, inicio, fim, nivel_territorial, codigo_territorio)


def preparar_mensal(serie: pd.Series, nome: str) -> pd.Series:
    mensal = serie.sort_index().resample("ME").last().dropna()
    mensal.name = nome
    return mensal


def normalizar_base_100(dados: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    resultado = pd.DataFrame(index=dados.index)
    ignoradas = []
    for nome in dados.columns:
        coluna = dados[nome]
        observacoes = coluna.dropna()
        if observacoes.empty or observacoes.iloc[0] <= 0:
            ignoradas.append(nome)
            continue
        resultado[nome] = coluna.divide(observacoes.iloc[0]).multiply(100)
    return resultado, ignoradas


def mostrar_estilo() -> None:
    st.markdown(
        """
        <style>
        .stApp { background: #f6f8fb; }
        .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1250px; }
        h1, h2, h3 { color: #14263d; }
        div[data-testid="stMetric"] {
            background: white; border: 1px solid #e4eaf2; padding: 16px;
            border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    mostrar_estilo()
    st.title("📊 Indicadores Econômicos do Brasil")
    st.caption("Explore dados do Banco Central e do Ipeadata. Compare tendências e investigue relações entre séries.")

    with st.sidebar:
        st.header("Sua consulta")
        hoje = date.today()
        inicio = st.date_input("Data inicial", value=date(2015, 1, 1), max_value=hoje)
        fim = st.date_input("Data final", value=hoje, min_value=inicio, max_value=hoje)
        nivel_territorial = st.selectbox(
            "Nível territorial do Ipeadata",
            options=["", "Brasil", "Regiões", "Estados", "Municípios"],
            format_func=lambda valor: valor or "Automático / nacional",
            help="Use esta opção para séries regionais. O código territorial é opcional, mas recomendado.",
        )
        codigo_territorio = st.text_input("Código do território (opcional)", placeholder="Ex.: 35 para São Paulo")
        st.caption("As consultas são feitas diretamente nas APIs públicas e ficam em cache por uma hora.")

    st.subheader("1. Escolha até cinco indicadores")
    escolhas = st.multiselect(
        "Indicadores do catálogo",
        options=list(CATALOGO),
        default=["Selic — acumulada no mês (BCB)", "IPCA — variação mensal (BCB)", "Câmbio — média mensal (Ipeadata)"],
        max_selections=5,
        help="Você pode combinar indicadores do Banco Central e do Ipeadata.",
    )
    codigos_livres = st.text_input(
        "Outros códigos (opcional)",
        placeholder="Ex.: BCB:432, IPEADATA:BM12_TJOVER12",
        help="Separe os códigos por vírgula. Use BCB: ou IPEADATA: antes do código.",
    )

    series_pedidas = [(nome, *CATALOGO[nome]) for nome in escolhas]
    if codigos_livres.strip():
        for item in codigos_livres.split(","):
            partes = item.strip().split(":", maxsplit=1)
            if len(partes) != 2 or partes[0].strip().upper() not in {"BCB", "IPEADATA"}:
                st.warning(f"Código ignorado: '{item.strip()}'. Use BCB:CODIGO ou IPEADATA:CODIGO.")
                continue
            fonte, codigo = partes[0].strip().upper(), partes[1].strip()
            series_pedidas.append((f"{fonte} — {codigo}", fonte, codigo))

    unicas = []
    codigos_vistos = set()
    for nome, fonte, codigo in series_pedidas:
        chave = (fonte, codigo.upper())
        if chave not in codigos_vistos:
            unicas.append((nome, fonte, codigo))
            codigos_vistos.add(chave)
    series_pedidas = unicas[:5]
    if len(unicas) > 5:
        st.info("O painel aceita até cinco séries. Foram usadas as cinco primeiras.")

    if st.button("Buscar indicadores", type="primary", use_container_width=True):
        if not series_pedidas:
            st.warning("Escolha pelo menos um indicador ou informe um código válido.")
            return
        dados = {}
        falhas = []
        barra = st.progress(0, text="Consultando as fontes públicas...")
        for posicao, (nome, fonte, codigo) in enumerate(series_pedidas, start=1):
            try:
                nivel = nivel_territorial if fonte == "IPEADATA" else ""
                territorio = codigo_territorio.strip() if fonte == "IPEADATA" else ""
                bruto = buscar_serie(fonte, codigo, inicio, fim, nivel, territorio)
                dados[nome] = preparar_mensal(bruto, nome)
            except (requests.RequestException, ValueError, KeyError) as erro:
                falhas.append(f"**{nome}**: {erro}")
            barra.progress(posicao / len(series_pedidas), text=f"Consultando {nome}...")
        barra.empty()
        st.session_state["dados_dashboard"] = dados
        st.session_state["falhas_dashboard"] = falhas
        st.session_state["consulta_dashboard"] = (inicio, fim)

    dados = st.session_state.get("dados_dashboard", {})
    falhas = st.session_state.get("falhas_dashboard", [])
    if falhas:
        st.subheader("Avisos da consulta")
        for falha in falhas:
            st.warning(falha)
    if not dados:
        st.info("Escolha alguns indicadores e clique em **Buscar indicadores** para começar.")
        st.markdown("#### Ideia do projeto\nCada curva começa em 100 para comparar a direção e o tamanho relativo das mudanças, mesmo quando as unidades são diferentes.")
        return

    tabela = pd.concat(dados.values(), axis=1).sort_index()
    tabela = tabela.loc[:, ~tabela.columns.duplicated()].dropna(how="all")
    normalizado, ignoradas = normalizar_base_100(tabela)
    primeira_data = tabela.dropna(how="all").index.min()
    ultima_data = tabela.dropna(how="all").index.max()

    st.subheader("2. Comparação de tendências")
    if ignoradas:
        st.warning(
            "Não foi possível normalizar em base 100 porque o primeiro valor precisa ser positivo: "
            + ", ".join(ignoradas)
        )
    if normalizado.empty:
        st.info("Nenhuma série tem um valor inicial positivo para o gráfico de base 100.")
        return
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Indicadores carregados", len(dados))
    col_b.metric("Primeiro mês disponível", primeira_data.strftime("%m/%Y"))
    col_c.metric("Último mês disponível", ultima_data.strftime("%m/%Y"))

    figura_linha = go.Figure()
    for nome in normalizado.columns:
        figura_linha.add_trace(
            go.Scatter(
                x=normalizado.index,
                y=normalizado[nome],
                mode="lines",
                name=nome,
                connectgaps=False,
                hovertemplate="%{x|%m/%Y}<br>Índice: %{y:.2f}<extra>%{fullData.name}</extra>",
            )
        )
    figura_linha.add_hline(y=100, line_dash="dot", line_color="#8190a5")
    figura_linha.update_layout(
        template="plotly_white",
        height=470,
        hovermode="x unified",
        xaxis_title="Mês",
        yaxis_title="Índice (início = 100)",
        legend_title="Indicadores",
        margin=dict(l=10, r=10, t=25, b=10),
    )
    st.plotly_chart(figura_linha, use_container_width=True)
    st.caption("Base 100: 110 significa que a série está 10% acima do próprio primeiro valor observado no período.")

    st.subheader("3. Correlação entre dois indicadores")
    nomes = list(tabela.columns)
    if len(nomes) < 2:
        st.info("Carregue pelo menos dois indicadores para calcular a correlação.")
        return
    seletor_a, seletor_b = st.columns(2)
    serie_a = seletor_a.selectbox("Indicador A", nomes, index=0)
    serie_b = seletor_b.selectbox("Indicador B", nomes, index=1)

    if serie_a == serie_b:
        st.info("Selecione dois indicadores diferentes.")
        return
    pares = tabela[[serie_a, serie_b]].dropna()
    if len(pares) < 2:
        st.warning("Não há meses suficientes em comum para calcular a correlação.")
        return
    correlacao = pares[serie_a].corr(pares[serie_b])
    st.metric("Correlação de Pearson", f"{correlacao:.3f}", help="Varia de -1 a 1 e mede associação linear, não causalidade.")

    x = pares[serie_a].to_numpy(dtype=float)
    y = pares[serie_b].to_numpy(dtype=float)
    inclinacao, intercepto = np.polyfit(x, y, 1)
    linha_x = pd.Series([x.min(), x.max()])
    linha_y = inclinacao * linha_x + intercepto
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(x, y, color="#2374ab", alpha=0.75, s=42, edgecolors="white", linewidths=0.5)
    ax.plot(linha_x, linha_y, color="#e76f51", linewidth=2, label="Tendência linear")
    ax.set_xlabel(serie_a)
    ax.set_ylabel(serie_b)
    ax.set_title(f"{serie_a} × {serie_b}")
    ax.grid(alpha=0.2)
    ax.legend(frameon=False)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    st.caption(f"A correlação usa {len(pares)} meses com observações para os dois indicadores. Cada ponto é um mês em comum.")

    with st.expander("Ver tabela mensal"):
        st.dataframe(tabela.rename_axis("Data"), use_container_width=True)
        csv = tabela.to_csv(index_label="data").encode("utf-8-sig")
        st.download_button("Baixar dados em CSV", data=csv, file_name="indicadores_economicos.csv", mime="text/csv")

    st.divider()
    st.caption("Fontes: Banco Central do Brasil (SGS) e Ipeadata. Dados carregados no intervalo escolhido.")


if __name__ == "__main__":
    main()
