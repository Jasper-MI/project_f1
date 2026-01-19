import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# Page Config
st.title("Visualisierungen")

@st.cache_data
def load_data():
    return pd.read_csv('data/df_clean.csv')

# Daten laden
df = load_data()


# Daten filtern
filtered_df = df

# Visualisierung

## Heatmap | Qualifying Raceresult
st.subheader("Qulifying")
st.write("""
        Die Korrelationsmatrix visualisiert den Einfluss des Qulifyings auf das Rennergebnis.
        In die Grafik sind alle Daten eingeflossen, die neuer als 1999 sind. Es wurden außerdem nur Platzierungen bis zum 20. Platz berücksichtig.
""")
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

st.write("""
        Die Grafik zeigt einen klaren Trend. Zum einen ist festzustellen, dass die Startposition (Ergebnis des Qualifyings) oft die Zielposition ist, oder nur kleine Abweichungen zur Zielposition hat. 
Zum anderen kann man sehr klar erkennen, dass wenn man im Qualifying erster war, das Rennen oft auch gewonnen hat. Es besteht also eine Starke Korrelation aus dem Ergebnis des Qualifyings (Startposition) und dem Rennergebnis (Zielposition).
""")


## Scatter | Pit-Stop Result
st.subheader("Pit-Stop")
st.write("""
        Der Scatter Plot zeigt den Zusammenhang zwischen der PitStop-Differenz (PitStop-Delta) und dem Positionsgewinn. Damit lässt sich dann darauf schließen, ob und wie groß der Einfluss des PitStops für das Rennergebnis ist.
""")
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

st.write("""
Die Ballung der Datenpunkte um den Nullpunkt, besonders beim PitStop-Delta ist durch die Visualisierung mithilfe des Scatter Plots gut zu erkennen. 
Anhand der Trendlinie ist zu erkennen, dass zwar ein Zusammenhang zwischen den beiden Variablen besteht, dieser Jedoch nicht allzu groß ist. 
Es lässt sich also sagen, dass der PitStop druchaus einen Einfluss auf das Rennergebnis hat, dieser jedoch bspw. im Verglich zum Einfluss des Qualifyings klein ist.
""")

## Heatmap | Punkte und Zielplatzierung
st.subheader("Punkte")
st.write("""
        Die Heatmap soll den Zusammenhang zwischen den Punkten, die ein Rennfahrer in der aktuellen Saison hat, und dem Rennergebnis visualisieren. 
        Für die Grafik sind nur Daten ab 2010 eingeflossen, da es in diesem Jahr eine Regeländerung gab, wodurch die Punkte praktisch verdoppelt wurden.
""")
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

st.write("""
Auf dem ersten Blick sieht man zunächst nur, dass die allermeisten Rennfahrer in der Punktegruppe von 0-99 Punkten angesiedelt sind. 
Auf den zweiten Blick lässt sich jedoch auch ein Zusammenhang zwischen Punkten und Endplatzierung erkennen. 
In den höheren Punktegruppen ist zu erkennen, dass die Rennfahrer zunehmend bessere Platzierungen erreichen, während die unteren Punktegruppen die meisten Zielpositionen im Mittelfeld haben.
""")