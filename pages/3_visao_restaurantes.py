# Libraries

import pandas as pd
import datetime
import plotly.express as px
import streamlit as st
from PIL import Image
import folium
import numpy as np
import plotly.graph_objects as go
from streamlit_folium import folium_static
from haversine import haversine

st.set_page_config(page_title='Visão Restaurantes', page_icon='🍽️', layout='wide')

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

def distance(df1, fig):
    if fig == False:
        cols = ['Restaurant_latitude', 'Restaurant_longitude', 'Delivery_location_latitude', 'Delivery_location_longitude']
        df1['distance'] = df1.loc[ :, cols].apply(lambda x: haversine((x['Restaurant_latitude'], x['Restaurant_longitude']), (x['Delivery_location_latitude'], x['Delivery_location_longitude'])), axis=1)
        avg_distance = np.round((df1['distance'].mean()), 2)
        return avg_distance
    else:
        cols = ['Restaurant_latitude', 'Restaurant_longitude', 'Delivery_location_latitude', 'Delivery_location_longitude']
        df1['distance'] = df1.loc[ :, cols].apply(lambda x: haversine((x['Restaurant_latitude'], x['Restaurant_longitude']), (x['Delivery_location_latitude'], x['Delivery_location_longitude'])), axis=1)
        avg_distance = df1.loc[ :, ['City', 'distance']].groupby('City').mean().reset_index()
        fig = go.Figure(data=[go.Pie(labels=avg_distance['City'], values=avg_distance['distance'], pull=[0, 0.1, 0])])
        return fig
  
def avg_std_time_delivery(df1, festival, op):
    """
        Esta função calcula o tempo médio e o desvio padrão do tempo de entrega.
        Parâmeros:
            Input: 
                - df: Dataframe com os dados necessários para o cálculo
                - op: Tipo de operação que precisa ser calculado
                    'avg_time': Calcula o tempo médio
                    'std_time': Calcula o desvio padrão do tempo
            Output:
                - df: Dataframe com 2 colunas e 1 linha.
    """
    df_aux = df1.loc[(df1['Festival'] == festival), ['Time_taken(min)', 'Festival']].groupby('Festival').agg({'Time_taken(min)': ['mean', 'std']}).reset_index()
    df_aux.columns = ['Festival', 'avg_time', 'std_time']
    df_aux = np.round(df_aux[op], 2)

    return df_aux

def avg_std_time_graph(df1):
    df_aux = df1.loc[:, ['City', 'Time_taken(min)']].groupby('City').agg({'Time_taken(min)': ['mean', 'std']}).reset_index()
    df_aux.columns = ['City', 'avg_time', 'std_time']
    fig = go.Figure()
    fig.add_trace(go.Bar(name='Control', x=df_aux['City'], y=df_aux['avg_time'], error_y=dict(type='data', array=df_aux['std_time'])))
    fig.update_layout(barmode='group')
            
    return fig

def avg_std_time_on_traffic(df1):
    df_aux = df1.loc[:, ['Time_taken(min)', 'City', 'Road_traffic_density']].groupby(['City', 'Road_traffic_density']).agg({'Time_taken(min)': ['mean', 'std']}).reset_index()
    df_aux.columns = ['City', 'Road_traffic_density', 'mean', 'std']
    fig =px.sunburst(df_aux, path=['City', 'Road_traffic_density'], values='mean', color='std', color_continuous_scale='RdBu', color_continuous_midpoint=np.average(df_aux['std']))

    return fig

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

st.header(date_slider)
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

        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            delivery_unique = len(df1.loc[ :, 'Delivery_person_ID'].unique())
            col1.metric('Entregadores únicos', delivery_unique)
            
        with col2:
            avg_distance = distance(df1, fig=False)
            col2.metric('Distancia media', avg_distance)            
        
        with col3:         
            df_aux = avg_std_time_delivery(df1, 'Yes', 'avg_time')
            col3.metric('Tempo Medio Festival', df_aux )
        
        with col4:
            df_aux = avg_std_time_delivery(df1, 'Yes', 'std_time')
            col4.metric('STD Tempo Festival', df_aux)
        
        with col5:
            df_aux = avg_std_time_delivery(df1, 'No', 'avg_time')
            col5.metric('Tempo Medio', df_aux)
        
        with col6:
            df_aux = avg_std_time_delivery(df1, 'No', 'std_time')
            col6.metric('STD Tempo', df_aux)

    with st.container():
        st.markdown("""---""")
        st.title('Distancia media de entrega por cidade')
        col1, col2 = st.columns(2)
        with col1:
            fig = avg_std_time_graph(df1)
            st.plotly_chart(fig)
        with col2:
            df_aux = df1.loc[:, ['Time_taken(min)', 'City', 'Type_of_order']].groupby(['City', 'Type_of_order']).agg({'Time_taken(min)': ['mean', 'std']}).reset_index()
            df_aux.columns = ['City', 'Type_of_order', 'mean', 'std']
            st.dataframe(df_aux)
        
    with st.container():
        st.markdown("""---""")
        st.title('Distribuição do Tempo')
        col1, col2 = st.columns(2)
        with col1:
            fig = distance(df1, fig=True)
            st.plotly_chart(fig)            
        with col2:
            fig = avg_std_time_on_traffic(df1)
            st.plotly_chart(fig)                                    

