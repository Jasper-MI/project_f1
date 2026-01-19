import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page Config
st.set_page_config(page_title='Heart Disease Dashboard', page_icon='🏎️', layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv('data/df_clean.csv')

def main():
    # Titel
    st.title('Formular 1 Analysis')
    st.write('Interaktive Datenanalyse')
    st.write("""
            Dieses Projekt beschäftig sich mit der Formel 1. 
            Da dieser Sport extrem von Zahlen und Technik lebt, eignet er sich perfekt für eine Datenanalyse.
            In diesem Projekt soll genauer betrachtet werden, welche Faktoren eine Einfluss auf den Rennsieg haben. 
    """)
    
    # Daten laden
    df = load_data()
    
    
    # Daten filtern
    filtered_df = df
    
    # Main: Anzeige
    st.subheader('Gefilterte Daten')
    st.write(f'Zeige **{len(filtered_df)}** von {len(df)} Dateneinträge')
    
    # Metrics
    # col1, col2, col3 = st.columns(3)
    # col1.metric('Patienten', len(filtered_df))
    # col2.metric('Ø Alter', f"{filtered_df['age'].mean():.1f}")
    # col3.metric('Ø Cholesterin', f"{filtered_df['chol'].mean():.0f}")
    
    # Daten anzeigen
    if st.checkbox('Zeige Rohdaten'):
        st.dataframe(filtered_df)
    
    # Visualisierung

    ## Heatmap | Qualifying Raceresult
    df_f_2 = df.drop(df[df.grid < 1].index)
    df_f_2 = df_f_2.drop(df_f_2[df_f_2.year < 1999].index)
    df_f_2 = df_f_2.drop(df_f_2[df_f_2.grid > 20].index)
    df_f_2 = df_f_2.drop(df_f_2[df_f_2.positionOrder > 20].index)
    
    pivot = df_f_2.pivot_table(index="grid", columns="positionOrder", aggfunc="size", fill_value=0)

    fig = px.imshow(pivot,
                text_auto=True,
                color_continuous_scale='RdBu_r',
                title='Korrelationsmatrix: Grid - Result',
                width=700,
                height=700
                )

    fig.update_layout(
        xaxis_title='Zielposition', 
        yaxis_title='Pitstop-Startposition' 
    )

    st.plotly_chart(fig)
    

    ## Scatter | Pit-Stop Result
    df_f_4 = df.dropna(subset=['duration']) # NaN Spalten löschen -> können hier nicht verwendet werden

    df_f_4['pitStopDelta'] = df_f_4.groupby(['raceId', 'code'])['duration'].transform('median') - df_f_4.groupby(['raceId'])['duration'].transform('median') 
    df_f_4['gained_positions'] = df_f_4['grid'] -  df_f_4['positionOrder'] 
    
    fig = px.scatter(df_f_4, 
                x='pitStopDelta', 
                y='gained_positions',
                #color="diag_color",
                color_continuous_scale='Viridis',
                opacity=0.6,
                trendline="ols",
                trendline_color_override="green",
                #color='kategoriale_spalte',
                #size='spalte3',  # optional: Größe nach dritter Variable
                hover_data=['pitStopDelta', 'gained_positions'],  # zusätzliche Infos beim Hovern
                title='Zusammenhang: Pitstop-Differenz vs. Positionsgewinn',
                height=480,
                width=900)

    fig.update_layout(
        xaxis_title='Pitstop-Delta: Pitstopzeit - Durchschnitt (negativ = schneller)', 
        yaxis_title='Positionsveränderung (positiv = Positionen gewonnen)' 
    )
    
    st.plotly_chart(fig)
    
    ## Heatmap | Punkte und Zielplatzierung

    bins = [0, 100, 200, 300, np.inf]
    labels = ['0-99', '100-199', '200-299', '300+']

    df_f_6 = df.dropna(subset='points')
    df_f_6 = df_f_6.drop(df_f_6[df_f_6.year < 2010].index)
    df_f_6 = df_f_6.drop(df_f_6[df_f_6.positionOrder > 20].index)

    df_f_6['points_group'] = pd.cut(df_f_6['points'],
                                    bins=bins,
                                    labels=labels,
                                    right=False,
                                    include_lowest=True)

    pivot_2_grouped = df_f_6.pivot_table(index="positionOrder",
                                        columns="points_group",
                                        aggfunc="size",
                                        fill_value=0)


    fig_grouped = px.imshow(pivot_2_grouped,
                            text_auto=True,
                            color_continuous_scale='RdBu_r',
                            title='Korrelationsmatrix: Position - Punkte-Gruppen',
                            width=800
                            )

    fig_grouped.update_layout(
        xaxis_title='Punkte (gruppiert)', 
        yaxis_title='Zielposition' 
    )

    st.plotly_chart(fig_grouped)
    
    # Footer
    st.markdown('---')
    st.write('Datenquelle: Formula 1 World Championship (1950 - 2024)')

if __name__ == '__main__':
    main()