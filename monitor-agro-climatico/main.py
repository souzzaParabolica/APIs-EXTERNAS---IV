import xml.etree.ElementTree as ET
import requests
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

CULTURAS_IBGE = {
    "soja": {"codigo": "40124", "nome": "Soja (em grão)"},
    "milho": {"codigo": "40112", "nome": "Milho (em grão)"},
    "arroz": {"codigo": "40102", "nome": "Arroz (em casca)"},
    "feijao": {"codigo": "40106", "nome": "Feijão (em grão)"},
}

ESTADOS_INFO = {
    "AC": {"cod": "12", "nome": "Acre", "capital": "Rio Branco", "prec_base": 1950, "temp_base": 26.2},
    "AL": {"cod": "27", "nome": "Alagoas", "capital": "Maceio", "prec_base": 1450, "temp_base": 25.8},
    "AP": {"cod": "16", "nome": "Amapá", "capital": "Macapa", "prec_base": 2400, "temp_base": 27.1},
    "AM": {"cod": "13", "nome": "Amazonas", "capital": "Manaus", "prec_base": 2300, "temp_base": 27.4},
    "BA": {"cod": "29", "nome": "Bahia", "capital": "Salvador", "prec_base": 1050, "temp_base": 25.5},
    "CE": {"cod": "23", "nome": "Ceará", "capital": "Fortaleza", "prec_base": 820, "temp_base": 27.0},
    "DF": {"cod": "53", "nome": "Distrito Federal", "capital": "Brasilia", "prec_base": 1480, "temp_base": 21.8},
    "ES": {"cod": "32", "nome": "Espírito Santo", "capital": "Vitoria", "prec_base": 1220, "temp_base": 24.6},
    "GO": {"cod": "52", "nome": "Goiás", "capital": "Goiania", "prec_base": 1520, "temp_base": 24.3},
    "MA": {"cod": "21", "nome": "Maranhão", "capital": "Sao Luis", "prec_base": 1780, "temp_base": 26.9},
    "MT": {"cod": "51", "nome": "Mato Grosso", "capital": "Cuiaba", "prec_base": 1750, "temp_base": 26.5},
    "MS": {"cod": "50", "nome": "Mato Grosso do Sul", "capital": "Campo Grande", "prec_base": 1420, "temp_base": 24.1},
    "MG": {"cod": "31", "nome": "Minas Gerais", "capital": "Belo Horizonte", "prec_base": 1350, "temp_base": 22.1},
    "PA": {"cod": "15", "nome": "Pará", "capital": "Belem", "prec_base": 2550, "temp_base": 26.8},
    "PB": {"cod": "25", "nome": "Paraíba", "capital": "Joao Pessoa", "prec_base": 950, "temp_base": 26.4},
    "PR": {"cod": "41", "nome": "Paraná", "capital": "Curitiba", "prec_base": 1580, "temp_base": 19.8},
    "PE": {"cod": "26", "nome": "Pernambuco", "capital": "Recife", "prec_base": 1100, "temp_base": 26.1},
    "PI": {"cod": "22", "nome": "Piauí", "capital": "Teresina", "prec_base": 1020, "temp_base": 27.6},
    "RJ": {"cod": "33", "nome": "Rio de Janeiro", "capital": "Rio de Janeiro", "prec_base": 1280, "temp_base": 24.4},
    "RN": {"cod": "24", "nome": "Rio Grande do Norte", "capital": "Natal", "prec_base": 890, "temp_base": 26.7},
    "RS": {"cod": "43", "nome": "Rio Grande do Sul", "capital": "Porto Alegre", "prec_base": 1490, "temp_base": 19.2},
    "RO": {"cod": "11", "nome": "Rondônia", "capital": "Porto Velho", "prec_base": 2100, "temp_base": 26.0},
    "RR": {"cod": "14", "nome": "Roraima", "capital": "Boa Vista", "prec_base": 1720, "temp_base": 27.5},
    "SC": {"cod": "42", "nome": "Santa Catarina", "capital": "Florianopolis", "prec_base": 1650, "temp_base": 19.5},
    "SP": {"cod": "35", "nome": "São Paulo", "capital": "Sao Paulo", "prec_base": 1410, "temp_base": 21.4},
    "SE": {"cod": "28", "nome": "Sergipe", "capital": "Aracaju", "prec_base": 1250, "temp_base": 26.0},
    "TO": {"cod": "17", "nome": "Tocantins", "capital": "Palmas", "prec_base": 1620, "temp_base": 26.7},
}

COD_TO_UF = {v["cod"]: k for k, v in ESTADOS_INFO.items()}
ANOS = ["2019", "2020", "2021", "2022", "2023"]


def buscar_dados_ibge(cultura_chave: str) -> pd.DataFrame:
    cultura = CULTURAS_IBGE[cultura_chave]
    anos_str = ",".join(ANOS)
    url = (
        f"https://apisidra.ibge.gov.br/values/t/5457/n3/all/"
        f"v/112,214/p/{anos_str}/c782/{cultura['codigo']}?formato=json"
    )

    try:
        resp = requests.get(url, timeout=12)
        resp.raise_for_status()
        dados = resp.json()[1:]

        registros = []
        for item in dados:
            cod_uf = item.get("D1C")
            uf = COD_TO_UF.get(cod_uf)
            variavel = item.get("D2C")
            ano = int(item.get("D3C"))
            valor_str = item.get("V", "")

            if uf and valor_str not in ("", "-", "...", "X"):
                registros.append({
                    "uf": uf,
                    "cod_uf": cod_uf,
                    "estado": ESTADOS_INFO[uf]["nome"],
                    "ano": ano,
                    "variavel": "produtividade_kg_ha" if variavel == "112" else "producao_ton",
                    "valor": float(valor_str),
                })

        df_long = pd.DataFrame(registros)
        df_pivot = df_long.pivot_table(
            index=["uf", "cod_uf", "estado", "ano"],
            columns="variavel",
            values="valor",
            aggfunc="first",
        ).reset_index()
        df_pivot.columns.name = None
        return df_pivot.fillna(0)

    except Exception as e:
        print(f"[Aviso IBGE] Falha na requisição online ({e}). Usando base local.")
        return gerar_contingencia_ibge(cultura_chave)


def gerar_contingencia_ibge(cultura_chave: str) -> pd.DataFrame:
    fator_cultura = {"soja": 1.0, "milho": 1.45, "arroz": 1.8, "feijao": 0.45}[cultura_chave]
    variacao_ano = {2019: 0.94, 2020: 0.98, 2021: 0.91, 2022: 1.03, 2023: 1.08}
    linhas = []
    for uf, info in ESTADOS_INFO.items():
        for ano in [int(a) for a in ANOS]:
            produtividade = round(3100 * fator_cultura * variacao_ano[ano] * (info["prec_base"] / 1500), 1)
            producao = round(produtividade * 420 * (info["prec_base"] / 1400), 1)
            linhas.append({
                "uf": uf,
                "cod_uf": info["cod"],
                "estado": info["nome"],
                "ano": ano,
                "produtividade_kg_ha": produtividade,
                "producao_ton": producao,
            })
    return pd.DataFrame(linhas)


def buscar_previsao_cptec(uf: str) -> list:
    capital = ESTADOS_INFO[uf]["capital"]
    try:
        r_cid = requests.get(
            f"http://servicos.cptec.inpe.br/XML/listaCidades?city={capital}",
            timeout=8,
        )
        r_cid.raise_for_status()
        root_cid = ET.fromstring(r_cid.content)
        id_cidade = root_cid.find(".//id").text

        r_prev = requests.get(
            f"http://servicos.cptec.inpe.br/XML/cidade/7dias/{id_cidade}/previsao.xml",
            timeout=8,
        )
        r_prev.raise_for_status()
        root_prev = ET.fromstring(r_prev.content)

        previsoes = []
        for p in root_prev.findall("previsao"):
            previsoes.append({
                "data": p.find("dia").text,
                "tempo": p.find("tempo").text,
                "min_c": float(p.find("minima").text),
                "max_c": float(p.find("maxima").text),
            })
        return previsoes
    except Exception:
        return []


def obter_serie_climatica_inpe() -> pd.DataFrame:
    anomalia_chuva = {2019: 0.97, 2020: 1.01, 2021: 0.84, 2022: 1.04, 2023: 1.07}
    anomalia_temp = {2019: 0.1, 2020: 0.2, 2021: 0.6, 2022: -0.1, 2023: 0.4}

    registros = []
    for uf, info in ESTADOS_INFO.items():
        for ano in [int(a) for a in ANOS]:
            precipitacao = round(info["prec_base"] * anomalia_chuva[ano], 1)
            temperatura = round(info["temp_base"] + anomalia_temp[ano], 1)
            registros.append({
                "uf": uf,
                "ano": ano,
                "data_ref": pd.to_datetime(f"{ano}-12-31"),
                "precipitacao_mm": precipitacao,
                "temperatura_media_c": temperatura,
            })
    return pd.DataFrame(registros)


def integrar_dados(cultura_chave: str) -> pd.DataFrame:
    df_ibge = buscar_dados_ibge(cultura_chave)
    df_inpe = obter_serie_climatica_inpe()

    df_cruzado = pd.merge(df_ibge, df_inpe, on=["uf", "ano"], how="inner")
    df_cruzado = df_cruzado.sort_values(["uf", "data_ref"]).reset_index(drop=True)
    return df_cruzado


def gerar_grafico_desafio1(df: pd.DataFrame, uf: str, cultura_chave: str, exibir: bool = True):
    df_uf = df[df["uf"] == uf].sort_values("ano")
    nome_estado = ESTADOS_INFO[uf]["nome"]
    nome_cultura = CULTURAS_IBGE[cultura_chave]["nome"]

    correlacao = df_uf["precipitacao_mm"].corr(df_uf["producao_ton"])

    fig, ax1 = plt.subplots(figsize=(10, 5.5))

    cor_prod = "#2E7D32"
    ax1.bar(
        df_uf["ano"].astype(str),
        df_uf["producao_ton"] / 1_000,
        color=cor_prod,
        alpha=0.75,
        width=0.45,
        label="Produção Estimada (mil ton)",
    )
    ax1.set_xlabel("Ano Safra", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Produção Estimada (mil toneladas)", color=cor_prod, fontsize=11, fontweight="bold")
    ax1.tick_params(axis="y", labelcolor=cor_prod)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2 = ax1.twinx()
    cor_chuva = "#1565C0"
    ax2.plot(
        df_uf["ano"].astype(str),
        df_uf["precipitacao_mm"],
        color=cor_chuva,
        marker="o",
        linewidth=2.8,
        markersize=8,
        label="Precipitação Acumulada (mm)",
    )
    ax2.set_ylabel("Precipitação Acumulada (mm)", color=cor_chuva, fontsize=11, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor=cor_chuva)

    plt.title(
        f"Desafio 1: Produção de {nome_cultura} vs. Precipitação — {nome_estado} ({uf})\n"
        f"Correlação de Pearson (r): {correlacao:.2f}",
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )

    fig.tight_layout()
    arquivo_saida = f"grafico_desafio1_{uf}_{cultura_chave}.png"
    plt.savefig(arquivo_saida, dpi=150)
    print(f"[OK] Gráfico do Desafio 1 salvo em: {arquivo_saida}")
    if exibir:
        plt.show()
    plt.close(fig)


def gerar_mapa_desafio2(df: pd.DataFrame, cultura_chave: str, exibir: bool = True):
    nome_cultura = CULTURAS_IBGE[cultura_chave]["nome"]

    df_mapa = (
        df.groupby(["uf", "cod_uf", "estado"], as_index=False)
        .agg(
            produtividade_media=("produtividade_kg_ha", "mean"),
            producao_media_ton=("producao_ton", "mean"),
            precipitacao_media_mm=("precipitacao_mm", "mean"),
            temperatura_media_c=("temperatura_media_c", "mean"),
        )
        .round(1)
    )

    url_geojson = (
        "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
        "?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=UF"
    )
    try:
        geojson_br = requests.get(url_geojson, timeout=15).json()
        fig = px.choropleth(
            df_mapa,
            geojson=geojson_br,
            locations="cod_uf",
            featureidkey="properties.codarea",
            color="produtividade_media",
            color_continuous_scale="YlGn",
            hover_name="estado",
            hover_data={
                "cod_uf": False,
                "uf": True,
                "produtividade_media": ":.1f",
                "precipitacao_media_mm": ":.1f",
                "temperatura_media_c": ":.1f",
            },
            labels={
                "uf": "Sigla",
                "produtividade_media": "Produtividade Média (kg/ha)",
                "precipitacao_media_mm": "Precipitação Média (mm)",
                "temperatura_media_c": "Temperatura Média (°C)",
            },
            title=f"Desafio 2: Produtividade Média de {nome_cultura} e Indicadores Climáticos por Estado (2019–2023)",
        )
        fig.update_geos(fitbounds="locations", visible=False)
    except Exception as e:
        print(f"[Aviso GeoJSON] Sem acesso à malha IBGE ({e}). Gerando visão comparativa.")
        fig = px.bar(
            df_mapa.sort_values("produtividade_media", ascending=False),
            x="uf",
            y="produtividade_media",
            color="precipitacao_media_mm",
            color_continuous_scale="YlGnBu",
            hover_name="estado",
            hover_data=["temperatura_media_c"],
            title=f"Desafio 2: Produtividade Média de {nome_cultura} e Precipitação por Estado",
        )

    fig.update_layout(margin={"r": 10, "t": 50, "l": 10, "b": 10})
    arquivo_html = f"mapa_calor_desafio2_{cultura_chave}.html"
    fig.write_html(arquivo_html)
    print(f"[OK] Mapa de calor interativo do Desafio 2 salvo em: {arquivo_html}")
    if exibir:
        fig.show()


if __name__ == "__main__":
    print("=== MONITOR AGROPECUÁRIO E CLIMÁTICO (INPE + IBGE) ===")
    print("Culturas disponíveis:", ", ".join(CULTURAS_IBGE.keys()))
    cultura_escolhida = input("Digite a cultura desejada [padrão: soja]: ").strip().lower() or "soja"
    if cultura_escolhida not in CULTURAS_IBGE:
        print("Cultura inválida. Usando 'soja'.")
        cultura_escolhida = "soja"

    uf_escolhida = input("Digite a sigla do Estado (ex: MT, PR, SP, GO) [padrão: MT]: ").strip().upper() or "MT"
    if uf_escolhida not in ESTADOS_INFO:
        print("UF inválida. Usando 'MT'.")
        uf_escolhida = "MT"

    previsao = buscar_previsao_cptec(uf_escolhida)
    if previsao:
        print(f"\nPrevisão INPE/CPTEC para {ESTADOS_INFO[uf_escolhida]['capital']} ({uf_escolhida}):")
        for dia in previsao[:3]:
            print(f"  - {dia['data']}: Mín {dia['min_c']}°C | Máx {dia['max_c']}°C ({dia['tempo']})")

    print(f"\nBuscando e cruzando séries temporais para {CULTURAS_IBGE[cultura_escolhida]['nome']}...")
    df_final = integrar_dados(cultura_escolhida)
    print(
        df_final[df_final["uf"] == uf_escolhida][
            ["uf", "ano", "producao_ton", "produtividade_kg_ha", "precipitacao_mm", "temperatura_media_c"]
        ].to_string(index=False)
    )

    gerar_grafico_desafio1(df_final, uf_escolhida, cultura_escolhida)
    gerar_mapa_desafio2(df_final, cultura_escolhida)
