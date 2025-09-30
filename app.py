import streamlit as st
import pandas as pd
import pyproj
import plotly.figure_factory as ff
import numpy as np

def criar_mapa(df):
    utm_zone_23l = pyproj.CRS.from_epsg(32723)
    wgs84 = pyproj.CRS.from_epsg(4326)
    transformer = pyproj.Transformer.from_crs(utm_zone_23l, wgs84, always_xy=True)

    df['Longitude'], df['Latitude'] = zip(*df.apply(
        lambda row: transformer.transform(row['Easting'], row['Northing']), axis=1
    ))

    df_clean = df.dropna(subset=['Latitude', 'Longitude', 'p certo'])

    if df_clean.empty:
        st.warning("Nenhum dado válido para plotar após a limpeza.")
        return None

    fig = ff.create_hexbin_mapbox(
        data_frame=df_clean,
        lat="Latitude",
        lon="Longitude",
        nx_hexagon=20,
        opacity=0.7,
        labels={"color": "Valor de 'p certo'"},
        min_count=1,
        color="p certo",
        color_continuous_scale="Viridis",
        mapbox_style="open-street-map",
        agg_func=np.mean
    )

    fig.update_layout(
        margin={"r":0,"t":40,"l":0,"b":0},
        mapbox_center={"lat": df_clean['Latitude'].mean(), "lon": df_clean['Longitude'].mean()},
        mapbox_zoom=10
    )

    return fig

st.set_page_config(layout="wide")
st.title("Visualizador de Mapa a partir de Planilha")

uploaded_file = st.file_uploader("Escolha uma planilha (.xlsx ou .csv)", type=["xlsx", "csv"])

if uploaded_file is not None:
    file_extension = uploaded_file.name.split('.')[-1].lower()

    if file_extension == 'xlsx':
        df = pd.read_excel(uploaded_file)
    elif file_extension == 'csv':
        df = pd.read_csv(uploaded_file)
    else:
        st.error("Formato de arquivo não suportado. Por favor, envie um arquivo .xlsx ou .csv.")
        df = None

    if df is not None:
        st.write("### Pré-visualização dos Dados")
        st.dataframe(df.head())

        colunas_necessarias = ['Easting', 'Northing', 'p certo']
        if all(col in df.columns for col in colunas_necessarias):
            with st.spinner("Gerando o mapa..."):
                mapa_fig = criar_mapa(df)
                if mapa_fig:
                    st.write("### Mapa de Calor Hexagonal")
                    st.plotly_chart(mapa_fig, use_container_width=True)
        else:
            st.error(f"A planilha precisa conter as colunas: {', '.join(colunas_necessarias)}")