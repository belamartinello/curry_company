# Libraries
import pandas as pd
import datetime
import plotly.express as px
import streamlit as st
from PIL import Image
import folium
from streamlit_folium import folium_static

st.set_page_config(page_title='Visão Empresa', page_icon='📈', layout='wide')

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

def order_metric(df1):
    # selecao de linhas
    df_aux = df1.loc[ :, ["ID", "Order_Date"]].groupby("Order_Date").count().reset_index()
    df_aux.columns = ['order_date', 'qtde_entregas']
    # desenhar o grafico de linhas
    fig = px.bar(df_aux, x = 'order_date', y = 'qtde_entregas')

    return fig

def traffic_order_share(df1):
    df_aux = df1.loc[ :, ["Road_traffic_density", "ID"]].groupby('Road_traffic_density').count().reset_index()
    df_aux['perc_entregas'] = (df_aux['ID'] / df_aux['ID'].sum()) * 100
    fig = px.pie(df_aux, values = 'perc_entregas', names = 'Road_traffic_density')
    
    return fig

def traffic_order_city(df1):
    columns = ['ID', 'City', 'Road_traffic_density']
    df_aux = df1.loc[ :, columns].groupby(['City', 'Road_traffic_density']).count().reset_index()
    fig = px.scatter(df_aux, x = 'City', y = 'Road_traffic_density', size = 'ID', color = 'City')
                
    return fig

def order_by_week(df1):
    df1['week_of_year'] = df1["Order_Date"].dt.strftime("%U")
    df_aux = df1.loc[ :, ["ID", "week_of_year"]].groupby("week_of_year").count().reset_index()
    fig = px.line(df_aux, x = 'week_of_year', y = 'ID')

    return fig

def order_share_by_week(df1):
    df_aux1 = df1.loc[:, ['ID', 'week_of_year']].groupby( 'week_of_year' ).count().reset_index()
    df_aux2 = df1.loc[:, ['Delivery_person_ID', 'week_of_year']].groupby( 'week_of_year').nunique().reset_index()
    df_aux = pd.merge( df_aux1, df_aux2, how='inner' )
    df_aux['order_by_delivery'] = df_aux['ID'] / df_aux['Delivery_person_ID']
    fig = px.line( df_aux, x='week_of_year', y='order_by_delivery' )

    return fig

def country_map(df1):
    columns = ['City', 'Road_traffic_density', 'Delivery_location_latitude', 'Delivery_location_longitude']
    columns_grouped = ['City', 'Road_traffic_density']
    data_plot = df1.loc[:, columns].groupby( columns_grouped ).median().reset_index()
    # Desenhar o mapa
    map = folium.Map( zoom_start=11 )
    for index, location_info in data_plot.iterrows():
      folium.Marker( [location_info['Delivery_location_latitude'],
                      location_info['Delivery_location_longitude']],
                        popup=location_info[['City', 'Road_traffic_density']] ).add_to( map )

    folium_static(map, width=1024, height=600)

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
st.sidebar.markdown('### Powered by Isabela Martinello')

# Filtro de data
linhas_selecionadas = df1['Order_Date'].dt.date < date_slider
df1 = df1.loc[linhas_selecionadas, :]

# Filtro de transito
linhas_selecionadas = df1['Road_traffic_density'].isin(traffic_options)
df1 = df1.loc[linhas_selecionadas, :]

# =============================================
# Layout no Streamlit
# =============================================
st.header('Marketplace - Visão Cliente')
tab1, tab2, tab3 = st.tabs(['Visão Gerencial', 'Visão Tática', 'Visão Geográfica'])

with tab1:
    with st.container():
        st.markdown('# Orders by Day')
        fig = order_metric(df1)
        st.plotly_chart(fig, use_container_width=True)

    with st.container():
        col1, col2 = st.columns(2)
        with col1:
            st.header('Traffic Order Share')
            fig = traffic_order_share(df1)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.header('Traffic Order City')
            fig = traffic_order_city(df1)
            st.plotly_chart(fig, use_container_width=True)            
            
with tab2:
    with st.container():
        st.markdown('# Order by Week')
        fig = order_by_week(df1)
        st.plotly_chart(fig, use_container_width=True)
    
    with st.container(): 
        st.markdown('# Order Share by Week')
        fig = order_share_by_week(df1)
        st.plotly_chart(fig, use_container_width=True)
            
    
with tab3:
    st.markdown("# Country Map")
    country_map(df1)
    