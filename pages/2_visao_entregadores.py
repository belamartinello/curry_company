# Libraries
import pandas as pd
import datetime
import plotly.express as px
import streamlit as st
from PIL import Image
import folium
from streamlit_folium import folium_static

st.set_page_config(page_title='Visão Entregadores', page_icon='🛵', layout='wide')

# ---------------------------------------------
# Funções
# ---------------------------------------------
def clean_code(df1):
    """ Esta funcao tem a responsabilidade de limpar o dataframe 

        Tipos de limpeza:
        1. Remocao dos dados NaN
        2. Mudanca do tipo da coluna de dados
        3. Remocao dos espacos das variaveis de texto
        4. Formatacao de coluna de datas
        5. Limpeza da coluna de tempo (remocao do texto da variavel numerica)

        Input: dataframe
        Output: dataframe    
    """
    # Convertendo a coluna "Delivery_person_Age" para inteiro
    linhas_selecionadas = df1["Delivery_person_Age"] != "NaN "
    df1 = df1.loc[linhas_selecionadas, :].copy()
    df1["Delivery_person_Age"] = df1["Delivery_person_Age"].astype(int)
    
    # Convertendo a coluna "Delivery_person_Ratings" para decimal
    linhas_selecionadas = df1["Delivery_person_Ratings"] != "NaN "
    df1 = df1.loc[linhas_selecionadas, :].copy()
    df1["Delivery_person_Ratings"] = df1["Delivery_person_Ratings"].astype(float)
    
    # Retirando os NAs da coluna Weatherconditions
    linhas_selecionadas = df1["Weatherconditions"] != "conditions NaN"
    df1 = df1.loc[linhas_selecionadas, :].copy()
    
    # Trasnformando a coluna Order_Date em coluna de data
    df1["Order_Date"] = pd.to_datetime(df1["Order_Date"], format="%d-%m-%Y")
    
    # Removendo os NAs da coluna City
    linhas_selecionadas = df1["City"] != "NaN "
    df1 = df1.loc[linhas_selecionadas, :].copy()

    # Removendo os NAs da coluna Road traffic density
    linhas_selecionadas = df1["Road_traffic_density"] != "NaN "
    df1 = df1.loc[linhas_selecionadas, :].copy()
    
    # Retirar espaços nos tipos de tráfego nas coluna Road_traffic_density, ID, Type_of_order, Type_of_vehicle e City com a função strip
    df1.loc[:, "Road_traffic_density"] = df1.loc[:, "Road_traffic_density"].str.strip()
    df1.loc[:, "ID"] = df1.loc[:, "ID"].str.strip()
    df1.loc[:, "Type_of_order"] = df1.loc[:, "Type_of_order"].str.strip()
    df1.loc[:, "Type_of_vehicle"] = df1.loc[:, "Type_of_vehicle"].str.strip()
    df1.loc[:, "City"] = df1.loc[:, "City"].str.strip()
    df1.loc[:, "Festival"] = df1.loc[:, "Festival"].str.strip()
    
    # Limpando a coluna de time taken
    df1['Time_taken(min)'] = df1['Time_taken(min)'].apply(lambda x: x.split('(min) ')[1])
    df1['Time_taken(min)'] = df1['Time_taken(min)'].astype(int)

    return df1

def top_delivers(df1, top_asc):          
    df2 = df1.loc[ :, ["Delivery_person_ID", "City", "Time_taken(min)"]].groupby(["City", "Delivery_person_ID"]).mean().sort_values(["City", "Time_taken(min)"], ascending=top_asc).reset_index()
    df_aux01 = df2.loc[df2['City'] == 'Metropolitian', :].head(10)
    df_aux02 = df2.loc[df2['City'] == 'Urban', :].head(10)
    df_aux03 = df2.loc[df2['City'] == 'Semi-urban', :].head(10)
    df3 = pd.concat([df_aux01, df_aux02, df_aux03]).reset_index(drop=True)

    return df3

# --------------------------------- Inicio da Estrutura Logica do Código -------------------------------------------------------------------
# -----------------
# Import dataset
# -----------------
df = pd.read_csv('dashboards/train.csv')

# -----------------
# Data Cleaning
# -----------------
df1 = clean_code(df)

# =============================================
# Barra Lateral
# =============================================
st.header('Marketplace - Visão Entregadores')

image_path = 'alvo.png'
image = Image.open(image_path)
st.sidebar.image(image, width=120)

st.sidebar.markdown('# Curry Company')
st.sidebar.markdown('## Fastest Delivery in Town')
st.sidebar.markdown("""---""")

st.sidebar.markdown('## Selecione uma data limite')
date_slider = st.sidebar.slider(
    'Até qual valor?',
    value=datetime.date(2022, 4, 6),    
    min_value=datetime.date(2022, 2, 11),
    max_value=datetime.date(2022, 4, 6),
    format='DD-MM-YYYY')

st.sidebar.markdown("""---""")

traffic_options = st.sidebar.multiselect(
    'Quais as condições do trânsito?',
    ['Low', 'Medium', 'High', 'Jam'],
    default=['Low', 'Medium', 'High', 'Jam'])

st.sidebar.markdown("""---""")
weather_options = st.sidebar.multiselect(
    'Quais as condições de clima?',
    ['conditions Sunny', 'conditions Stormy', 'conditions Sandstorms', 'conditions Cloudy', 'conditions Fog', 'conditions Windy'],
    default=['conditions Sunny', 'conditions Stormy', 'conditions Sandstorms', 'conditions Cloudy', 'conditions Fog', 'conditions Windy'])

st.sidebar.markdown("""---""")
st.sidebar.markdown('### Powered by Isabela Martinello')

# Filtro de data
linhas_selecionadas = df1['Order_Date'].dt.date < date_slider
df1 = df1.loc[linhas_selecionadas, :]

# Filtro de transito
linhas_selecionadas = df1['Road_traffic_density'].isin(traffic_options)
df1 = df1.loc[linhas_selecionadas, :]

# Filtro de clima
linhas_selecionadas = df1['Weatherconditions'].isin(weather_options)
df1 = df1.loc[linhas_selecionadas, :]

# =============================================
# Layout no Streamlit
# =============================================
tab1, tab2, tab3 = st.tabs(['Visão Gerencial', '_', '_'])

with tab1:
    with st.container():
        st.title('Overall Metrics')
        col1, col2, col3, col4 = st.columns(4, gap='large')
        with col1:
            maior_idade = df1.loc[:, 'Delivery_person_Age'].max()
            col1.metric('Maior Idade', maior_idade)

        with col2:
            menor_idade = df1.loc[:, 'Delivery_person_Age'].min()
            col2.metric('Menor Idade', menor_idade)
        with col3:
            melhor_condicao = df1.loc[:, 'Vehicle_condition'].max()
            col3.metric('Melhor condiçao', melhor_condicao)
        with col4:
            pior_condicao = df1.loc[:, 'Vehicle_condition'].min()
            col4.metric('Pior condiçao', pior_condicao)
    
    with st.container():
        st.markdown("""---""")
        st.title('Avaliacoes')

        col1, col2, = st.columns(2)
        with col1:
            st.markdown('##### Avaliacao media por entregador')
            df_aux = df1.loc[ :, ['Delivery_person_Ratings', 'Delivery_person_ID']].groupby('Delivery_person_ID').mean().reset_index()
            st.dataframe(df_aux)
        with col2:
            st.markdown('##### Avaliacao media por transito')
            df_aux = df1.loc[ :, ['Delivery_person_Ratings', 'Road_traffic_density']].groupby('Road_traffic_density').agg({'Delivery_person_Ratings': ['mean', 'std']})
            df_aux.columns = ['delivery_mean', 'delivery_std']
            df_aux = df_aux.reset_index()
            st.dataframe(df_aux)
            st.markdown('##### Avaliacao media por clima')
            df_aux = df1.loc[ :, ['Delivery_person_Ratings', 'Weatherconditions']].groupby('Weatherconditions').agg({'Delivery_person_Ratings': ['mean', 'std']})
            df_aux.columns = ['weather_mean', 'weather_std']
            df_aux = df_aux.reset_index()
            st.dataframe(df_aux)

    with st.container():
        st.markdown("""---""")
        st.title('Velocidade de entrega')

        col1, col2, = st.columns(2)
        with col1:
            st.markdown('##### Top Entregadores mais rapidos')
            df3 = top_delivers(df1, top_asc=True)
            st.dataframe(df3)
        with col2:
            st.markdown('##### Top Entregadores mais lentos')
            df3 = top_delivers(df1, top_asc=False)
            st.dataframe(df3)

               
        
            