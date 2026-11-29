import json
from datetime import date

import folium
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from streamlit_folium import st_folium


API_BASE = "https://dadosabertos.compras.gov.br"
CONTRATOS_URL = f"{API_BASE}/modulo-contratos/1_consultarContratos"
FORNECEDORES_URL = f"{API_BASE}/modulo-fornecedor/1_consultarFornecedor"
UASG_URL = f"{API_BASE}/modulo-uasg/1_consultarUasg"
GEOJSON_URL = "https://raw.githubusercontent.com/codeforgermany/click_that_hood/main/public/data/brazil-states.geojson"
UF_COORDENADAS = {
    "AC": (-9.02, -70.81), "AL": (-9.57, -36.78), "AP": (1.41, -51.77),
    "AM": (-3.47, -65.10), "BA": (-12.96, -41.70), "CE": (-5.20, -39.53),
    "DF": (-15.79, -47.88), "ES": (-19.19, -40.34), "GO": (-15.98, -49.86),
    "MA": (-5.42, -45.44), "MT": (-12.64, -55.42), "MS": (-20.51, -54.54),
    "MG": (-18.51, -44.56), "PA": (-3.79, -52.48), "PB": (-7.24, -36.78),
    "PR": (-24.89, -51.55), "PE": (-8.38, -37.86), "PI": (-7.72, -42.73),
    "RJ": (-22.25, -42.66), "RN": (-5.81, -36.59), "RS": (-30.17, -53.50),
    "RO": (-10.83, -63.34), "RR": (2.05, -61.40), "SC": (-27.45, -50.95),
    "SP": (-22.19, -48.79), "SE": (-10.57, -37.45), "TO": (-10.25, -48.25),
}
UF_NOMES = {
    "Acre": "AC", "Alagoas": "AL", "Amapá": "AP", "Amazonas": "AM",
    "Bahia": "BA", "Ceará": "CE", "Distrito Federal": "DF", "Espírito Santo": "ES",
    "Goiás": "GO", "Maranhão": "MA", "Mato Grosso": "MT", "Mato Grosso do Sul": "MS",
    "Minas Gerais": "MG", "Pará": "PA", "Paraíba": "PB", "Paraná": "PR",
    "Pernambuco": "PE", "Piauí": "PI", "Rio de Janeiro": "RJ",
    "Rio Grande do Norte": "RN", "Rio Grande do Sul": "RS", "Rondônia": "RO",
    "Roraima": "RR", "Santa Catarina": "SC", "São Paulo": "SP", "Sergipe": "SE",
    "Tocantins": "TO",
}


def requisitar(url, parametros):
    resposta = requests.get(url, params=parametros, timeout=40)
    resposta.raise_for_status()
    dados = resposta.json()
    if isinstance(dados, list):
        return dados, len(dados)
    registros = dados.get("resultado", dados.get("results", []))
    if isinstance(registros, dict):
        registros = [registros]
    return registros or [], int(dados.get("totalPaginas", 1) or 1)


def buscar_paginas(url, filtros, limite_paginas):
    registros = []
    paginas = max(1, min(int(limite_paginas), 20))
    for pagina in range(1, paginas + 1):
        parametros = {**filtros, "pagina": pagina, "tamanhoPagina": 500}
        lote, total_paginas = requisitar(url, parametros)
        registros.extend(lote)
        if not lote or pagina >= total_paginas:
            break
    return pd.DataFrame(registros)


@st.cache_data(ttl=1800, show_spinner=False)
def carregar_contratos(data_inicio, data_fim, limite_paginas):
    return buscar_paginas(
        CONTRATOS_URL,
        {"dataVigenciaInicialMin": data_inicio, "dataVigenciaInicialMax": data_fim},
        limite_paginas,
    )


@st.cache_data(ttl=3600, show_spinner=False)
def carregar_fornecedores(cnpj, cnae, limite_paginas):
    filtros = {"ativo": "true"}
    if cnpj:
        filtros["cnpj"] = cnpj
    if cnae:
        filtros["codigoCnae"] = cnae
    return buscar_paginas(FORNECEDORES_URL, filtros, limite_paginas)


@st.cache_data(ttl=3600, show_spinner=False)
def carregar_uasgs(limite_paginas):
    return buscar_paginas(UASG_URL, {"statusUasg": "true"}, limite_paginas)


@st.cache_data(ttl=86400, show_spinner=False)
def carregar_geojson():
    resposta = requests.get(GEOJSON_URL, timeout=30)
    resposta.raise_for_status()
    return resposta.json()


def formatar_reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def coluna(df, candidatas, padrao=""):
    for nome in candidatas:
        if nome in df.columns:
            return df[nome]
    return pd.Series([padrao] * len(df), index=df.index)


def uf_da_feature(feature):
    propriedades = feature.get("properties", {})
    for chave in ("sigla", "SIGLA", "uf", "UF", "postal", "code", "id"):
        valor = str(propriedades.get(chave, "")).upper()
        if valor in UF_COORDENADAS:
            return valor
    for chave in ("name", "name_pt", "nome", "NM_UF", "NAME_1"):
        valor = propriedades.get(chave)
        if valor in UF_NOMES:
            return UF_NOMES[valor]
    return ""


def mapa_por_uf(resumo):
    geojson = carregar_geojson()
    valores = resumo.set_index("UF")["Valor contratado"].to_dict()
    mapa = folium.Map(location=(-14.2, -51.9), zoom_start=4, tiles="cartodbpositron")
    folium.GeoJson(
        geojson,
        name="Valor dos contratos por UF",
        style_function=lambda feature: {
            "fillColor": px.colors.sample_colorscale(
                "YlOrRd",
                min(1, max(0, valores.get(uf_da_feature(feature), 0) / max(max(valores.values(), default=0), 1))),
            )[0],
            "color": "#ffffff",
            "weight": 1,
            "fillOpacity": 0.75 if uf_da_feature(feature) in valores else 0.15,
        },
        tooltip=folium.GeoJsonTooltip(fields=list(geojson["features"][0]["properties"].keys())),
    ).add_to(mapa)
    for _, linha in resumo.iterrows():
        uf = linha["UF"]
        if uf in UF_COORDENADAS:
            folium.CircleMarker(
                location=UF_COORDENADAS[uf],
                radius=5,
                color="#172554",
                fill=True,
                fill_opacity=0.9,
                tooltip=f"{uf}: {formatar_reais(linha['Valor contratado'])}",
            ).add_to(mapa)
    folium.LayerControl().add_to(mapa)
    return mapa


st.set_page_config(page_title="Compras Públicas Federais", page_icon="🏛️", layout="wide")
st.title("Painel de Compras Públicas Federais")
st.caption("Contratos e fornecedores com dados abertos do Compras.gov.br")

with st.sidebar:
    st.header("Filtros")
    hoje = date.today()
    intervalo = st.date_input("Vigência inicial do contrato", value=(date(hoje.year, 1, 1), hoje))
    limite_paginas = st.slider("Páginas por consulta", min_value=1, max_value=20, value=5)
    st.caption("Cada página pode retornar até 500 registros. Os resultados ficam em cache por 30 minutos.")

if isinstance(intervalo, (tuple, list)) and len(intervalo) == 2:
    inicio, fim = intervalo
else:
    inicio, fim = date(hoje.year, 1, 1), hoje

abas = st.tabs(["Contratos", "Fornecedores SICAF"])

with abas[0]:
    try:
        with st.spinner("Consultando contratos e unidades gestoras..."):
            contratos = carregar_contratos(inicio.isoformat(), fim.isoformat(), limite_paginas)
            uasgs = carregar_uasgs(limite_paginas)
        if contratos.empty:
            st.info("Nenhum contrato encontrado no período selecionado.")
        else:
            contratos["Valor contratado"] = pd.to_numeric(coluna(contratos, ["valorGlobal", "valorAcumulado"], 0), errors="coerce").fillna(0)
            contratos["Fornecedor"] = coluna(contratos, ["nomeRazaoSocialFornecedor"], "Não informado").fillna("Não informado")
            contratos["CNPJ/CPF"] = coluna(contratos, ["niFornecedor"], "").fillna("").astype(str)
            contratos["Órgão"] = coluna(contratos, ["nomeOrgao", "nomeUnidadeGestora"], "Não informado").fillna("Não informado")
            contratos["Categoria"] = coluna(contratos, ["nomeCategoria", "nomeSubcategoria"], "Não informada").fillna("Não informada")
            contratos["Data inicial"] = pd.to_datetime(coluna(contratos, ["dataVigenciaInicial"]), errors="coerce")
            uasg_codigo = coluna(uasgs, ["codigoUasg"], "").astype(str)
            uasg_uf = coluna(uasgs, ["siglaUf"], "").astype(str).str.upper()
            mapa_uf = dict(zip(uasg_codigo, uasg_uf))
            contratos["UF"] = coluna(contratos, ["codigoUnidadeGestora"], "").astype(str).map(mapa_uf)
            if "contratoExcluido" in contratos.columns:
                contratos = contratos[contratos["contratoExcluido"].astype(str).str.lower() != "true"]
            c1, c2, c3 = st.columns(3)
            c1.metric("Contratos consultados", f"{len(contratos):,}".replace(",", "."))
            c2.metric("Valor global", formatar_reais(contratos["Valor contratado"].sum()))
            c3.metric("Fornecedores", f"{contratos['CNPJ/CPF'].replace('', pd.NA).nunique():,}".replace(",", "."))

            categorias = sorted(contratos["Categoria"].dropna().astype(str).unique())
            col_categoria, col_cnae_ranking = st.columns(2)
            categoria_escolhida = col_categoria.selectbox("Categoria do contrato", ["Todas"] + categorias)
            cnae_ranking = col_cnae_ranking.text_input("CNAE do fornecedor para o ranking (opcional)", max_chars=7)
            filtrados = contratos if categoria_escolhida == "Todas" else contratos[contratos["Categoria"].astype(str) == categoria_escolhida]
            cnae_ranking_limpo = "".join(caractere for caractere in cnae_ranking if caractere.isdigit())
            if cnae_ranking_limpo:
                try:
                    cadastro_cnae = carregar_fornecedores("", cnae_ranking_limpo, limite_paginas)
                    cnpjs_cnae = set(coluna(cadastro_cnae, ["cnpj"], "").dropna().astype(str))
                    filtrados = filtrados[filtrados["CNPJ/CPF"].isin(cnpjs_cnae)]
                except (requests.RequestException, ValueError, KeyError) as erro:
                    st.warning(f"Não foi possível aplicar o filtro CNAE: {erro}")
            ranking = filtrados.groupby(["CNPJ/CPF", "Fornecedor"], dropna=False)["Valor contratado"].sum().sort_values(ascending=False).head(10).reset_index()
            if not ranking.empty:
                st.subheader("10 fornecedores com maior valor contratado")
                figura = px.bar(ranking, x="Valor contratado", y="Fornecedor", orientation="h", hover_data=["CNPJ/CPF"], text_auto=".2s")
                figura.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_title="Valor global dos contratos", yaxis_title="")
                st.plotly_chart(figura, use_container_width=True)

            contratos_validos = contratos.dropna(subset=["Data inicial"])
            if not contratos_validos.empty:
                serie = contratos_validos.groupby(contratos_validos["Data inicial"].dt.to_period("M"))["Valor contratado"].sum().reset_index()
                serie["Mês"] = serie["Data inicial"].astype(str)
                st.subheader("Valores contratados por mês de início de vigência")
                grafico_tempo = px.line(serie, x="Mês", y="Valor contratado", markers=True)
                st.plotly_chart(grafico_tempo, use_container_width=True)

            resumo_uf = contratos.dropna(subset=["UF"]).groupby("UF")["Valor contratado"].sum().reset_index()
            st.subheader("Distribuição do valor contratado por UF do órgão")
            if resumo_uf.empty:
                st.info("Não foi possível associar os contratos às UFs das unidades gestoras consultadas. Aumente o número de páginas para ampliar a cobertura.")
            else:
                st_folium(mapa_por_uf(resumo_uf), use_container_width=True, height=520, returned_objects=[])
                st.dataframe(resumo_uf.sort_values("Valor contratado", ascending=False), use_container_width=True, hide_index=True)

            st.subheader("Órgãos com maior valor contratado")
            ranking_orgaos = filtrados.groupby("Órgão")["Valor contratado"].sum().nlargest(10).reset_index()
            st.dataframe(ranking_orgaos, use_container_width=True, hide_index=True)
            st.download_button("Baixar contratos consultados (CSV)", contratos.to_csv(index=False).encode("utf-8-sig"), "contratos_compras_publicas.csv", "text/csv")
            st.caption("A consulta limita a quantidade de páginas selecionada. O mapa usa a UF da unidade gestora, obtida no cadastro de UASGs.")
    except (requests.RequestException, ValueError, KeyError, json.JSONDecodeError) as erro:
        st.error(f"Não foi possível carregar os contratos: {erro}")

with abas[1]:
    st.subheader("Consulta cadastral de fornecedores")
    with st.form("filtro_fornecedor"):
        col_cnpj, col_cnae, col_paginas = st.columns(3)
        cnpj = col_cnpj.text_input("CNPJ (opcional)", max_chars=18)
        cnae = col_cnae.text_input("Código CNAE (opcional)", max_chars=7)
        paginas_fornecedor = col_paginas.slider("Páginas de fornecedores", 1, 20, 2)
        buscar = st.form_submit_button("Consultar fornecedores")
    if buscar:
        cnpj_limpo = "".join(caractere for caractere in cnpj if caractere.isdigit())
        cnae_limpo = "".join(caractere for caractere in cnae if caractere.isdigit())
        if cnpj and len(cnpj_limpo) not in (11, 14):
            st.error("Informe um CPF com 11 dígitos ou um CNPJ com 14 dígitos.")
        elif cnae and not cnae_limpo:
            st.error("O código CNAE deve conter apenas números.")
        else:
            try:
                with st.spinner("Consultando o cadastro de fornecedores..."):
                    fornecedores = carregar_fornecedores(cnpj_limpo, cnae_limpo, paginas_fornecedor)
                if fornecedores.empty:
                    st.info("Nenhum fornecedor encontrado para os filtros informados.")
                else:
                    apresentacao = fornecedores.rename(columns={
                        "nomeRazaoSocialFornecedor": "Fornecedor",
                        "cnpj": "CNPJ",
                        "codigoCnae": "CNAE",
                        "municipio": "Município",
                        "naturezaJuridica": "Natureza jurídica",
                        "porteEmpresaNome": "Porte",
                        "ativo": "Ativo",
                    })
                    colunas = [nome for nome in ["Fornecedor", "CNPJ", "CNAE", "Município", "Natureza jurídica", "Porte", "Ativo"] if nome in apresentacao.columns]
                    st.metric("Fornecedores encontrados", f"{len(fornecedores):,}".replace(",", "."))
                    st.dataframe(apresentacao[colunas], use_container_width=True, hide_index=True)
                    st.download_button("Baixar fornecedores (CSV)", apresentacao.to_csv(index=False).encode("utf-8-sig"), "fornecedores_sicaf.csv", "text/csv")
            except (requests.RequestException, ValueError, KeyError) as erro:
                st.error(f"Não foi possível consultar os fornecedores: {erro}")

st.divider()
st.caption("Fonte: API de Dados Abertos do Compras.gov.br. Os valores são apresentados conforme os registros retornados pela API.")
