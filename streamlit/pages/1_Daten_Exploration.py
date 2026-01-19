import streamlit as st
import pandas as pd
st.title("Daten Exploration")
@st.cache_data
def load_data():
    return pd.read_csv('data/df_clean.csv')
df = load_data()

# reorder dataframe
df = df.iloc[:, [6, 7, 8, 9, 10 , 11, 12, 13 , 14, 15, 0, 1, 2, 3, 4, 5]]

# Sidebar: Filter
st.sidebar.header("Filter Optionen")
year_col = 'year' # hier: Ihre eigene Spalte

if year_col in df.columns:
    age_range = st.sidebar.slider(
    "Jahr:",
    int(df[year_col].min()),
    int(df[year_col].max()),
    (int(df[year_col].min()), int(df[year_col].max()))
    )
    df = df[(df[year_col] >= age_range[0]) & (df[year_col] <=
age_range[1])]
    
name_col = 'surname'
if name_col in df.columns:
    list_of_driver = ['All'] + list(df[name_col].unique())
    name_select = st.sidebar.selectbox(
        "Fahrer",
        list_of_driver
    )
    if name_select != 'All':
        df = df[df[name_col] == name_select]
        
grid_col = 'grid'
if grid_col in df.columns:
    grid_range = st.sidebar.slider(
    "Startposition:",
    int(df[grid_col].min()),
    int(df[grid_col].max()),
    (int(df[grid_col].min()), int(df[grid_col].max()))
    )
    df = df[(df[grid_col] >= grid_range[0]) & (df[grid_col] <=
        grid_range[1])]
    
positionOrder_col = 'positionOrder'
if positionOrder_col in df.columns:
    positionOrder_range = st.sidebar.slider(
    "Zielposition:",
    int(df[positionOrder_col].min()),
    int(df[positionOrder_col].max()),
    (int(df[positionOrder_col].min()), int(df[positionOrder_col].max()))
    )
    df = df[(df[positionOrder_col] >= positionOrder_range[0]) & (df[positionOrder_col] <=
        positionOrder_range[1])]
    
points_col = 'points'
if points_col in df.columns:
    points_range = st.sidebar.slider(
    "Aktuelle Punkte in der Saison:",
    int(df[points_col].min()),
    int(df[points_col].max()),
    (int(df[points_col].min()), int(df[points_col].max()))
    )
    df = df[(df[points_col] >= points_range[0]) & (df[points_col] <=
        points_range[1])]

position_col = 'position'
if position_col in df.columns:
    position_range = st.sidebar.slider(
    "Position in der aktuelln Saison:",
    int(df[position_col].min()),
    int(df[position_col].max()),
    (int(df[position_col].min()), int(df[position_col].max()))
    )
    df = df[(df[position_col] >= position_range[0]) & (df[position_col] <=
        position_range[1])]

# Tabelle Stylen
# df_styled = st.dataframe(
#     df,
#     column_config={
#         "grid": st.column_config.TextColumn(
#             "grid",
#             help="Startposition im Rennen"
#         ),
#         "positionOrder": st.column_config.TextColumn(
#             "Zielposition im Rennen",
#             help="Startposition im Rennen"
#         ),
#     }
# )


# Tabs
tab1, tab2, tab3 = st.tabs(["📊 Übersicht", "📈 Statistiken", "🔢Rohdaten"])
with tab1:
    col1, col2 = st.columns(2)
    col1.metric("Gefilterte Zeilen", len(df))
    col2.metric("Spalten", len(df.columns))
with tab2:
    st.dataframe(df.describe())
with tab3:
    st.dataframe(df)
    
