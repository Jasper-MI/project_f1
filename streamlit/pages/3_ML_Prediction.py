import streamlit as st
import pandas as pd
import numpy as np
import matplotlib as plt
import pickle

st.title("Machine Learning")
@st.cache_data
def load_data():
    return pd.read_csv('data/df_clean.csv')
df = load_data()
# Zwei Spalten: Training | Vorhersage
col1, col2 = st.columns(2)
with col1:
    st.header("Regression Modell Training")

    # AB HIER OPTIONAL - Falls ihr die ML-Übung gemacht habt:
    if st.button("Regression Modell trainieren"):
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import accuracy_score

        # Daten vorbereiten
        df = df.drop(df[df.grid < 1].index)
        df = df.drop(df[df.year < 1999].index)
        df = df.drop(df[df.grid > 20].index)
        df = df.drop(df[df.positionOrder > 20].index)
        
        # 1. Create a binary 'is_win' column (1 if positionOrder is 1, 0 otherwise)
        df['is_win'] = (df['positionOrder'] == 1).astype(int)

        # 2. Group by year and driverId, and calculate total wins and races entered
        driver_season_stats = df.groupby(['year', 'driverId']).agg(
            total_wins=('is_win', 'sum'),
            races_entered=('raceId', 'size')
        ).reset_index()

        # 3. Calculate the win rate in percent
        # Formula: (Total Wins / Races Entered) * 100
        driver_season_stats['win_rate_percent'] = (
            driver_season_stats['total_wins'] / driver_season_stats['races_entered']
        ) * 100

        # 4. Merge the win rate back to the original DataFrame
        df = pd.merge(
            df,
            driver_season_stats[['year', 'driverId', 'win_rate_percent']],
            on=['year', 'driverId'],
            how='left'
        )
        
        df['pitStopDelta'] = df.groupby(['raceId', 'code'])['duration'].transform('median') - df.groupby(['raceId'])['duration'].transform('median') 
        df = df.sort_values(by='raceId').reset_index(drop=True)
        df['avg_pitstop_delta_last_10_races'] = df.groupby('code')['pitStopDelta'].rolling(
            window=10, 
            min_periods=1
        ).median().reset_index(level=0, drop=True)
        
        X = df[['grid', 'position', 'win_rate_percent', 'avg_pitstop_delta_last_10_races']]
        y = df['positionOrder']

        # Fehlende Werte entfernen
        df_model = df[['grid', 'position', 'win_rate_percent', 'positionOrder', 'avg_pitstop_delta_last_10_races']].dropna()
        X = df_model[['grid', 'position', 'win_rate_percent', 'avg_pitstop_delta_last_10_races']]
        y = df_model['positionOrder']

        # Modell trainieren
        ## Train/Test Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=0.2,      # 20% für Testing
            random_state=42     # Reproduzierbarkeit
        )
        
        rf = RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42)
        rf.fit(X_train, y_train)
        y_pred_rf = rf.predict(X_test)
        mse_rf = mean_squared_error(y_test, y_pred_rf)
        rmse_rf = np.sqrt(mse_rf)
        r2_rf = r2_score(y_test, y_pred_rf)

        # Evaluation

        # Modell speichern
        
        st.session_state["trained_model"] = rf
        
    with col2:
        st.header("Vorhersage")

        if "trained_model" in st.session_state:
            st.write("Gib Eingabedaten ein:")

            grid = st.number_input("Grid ", min_value=1, max_value=20, value=5)
            position = st.number_input("Current poistion in the Championship ", min_value=1, max_value=20, value=5)
            win_rate = st.number_input("Win Rate (%) ", value=10.0)
            pitstop_delta = st.number_input("Ø Pitstop Delta (letzte 10 Rennen) ", value=0.0)

            if st.button("Vorhersage starten "):
                model = st.session_state["trained_model"]

                X_new = pd.DataFrame([[
                    grid,
                    position,
                    win_rate,
                    pitstop_delta
                ]], columns=[
                    'grid',
                    'position',
                    'win_rate_percent',
                    'avg_pitstop_delta_last_10_races'
                ])

                prediction = model.predict(X_new)
                st.success(f"Vorhergesagte Zielposition: {prediction[0]:.2f}")

        else:
            st.info("Bitte zuerst links ein Modell trainieren.")


### Classification 

col1, col2 = st.columns(2)
with col1:
    st.header("Classification Modell Training")

    # AB HIER OPTIONAL - Falls ihr die ML-Übung gemacht habt:
    if st.button("Classification Modell trainieren"):
        from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import accuracy_score
        from sklearn.linear_model import LogisticRegression

        # Daten vorbereiten
        df = df.drop(df[df.grid < 1].index)
        df = df.drop(df[df.year < 1999].index)
        df = df.drop(df[df.grid > 20].index)
        df = df.drop(df[df.positionOrder > 20].index)
        
        # 1. Create a binary 'is_win' column (1 if positionOrder is 1, 0 otherwise)
        df['is_win'] = (df['positionOrder'] == 1).astype(int)

        # 2. Group by year and driverId, and calculate total wins and races entered
        driver_season_stats = df.groupby(['year', 'driverId']).agg(
            total_wins=('is_win', 'sum'),
            races_entered=('raceId', 'size')
        ).reset_index()

        # 3. Calculate the win rate in percent
        # Formula: (Total Wins / Races Entered) * 100
        driver_season_stats['win_rate_percent'] = (
            driver_season_stats['total_wins'] / driver_season_stats['races_entered']
        ) * 100

        # 4. Merge the win rate back to the original DataFrame
        df = pd.merge(
            df,
            driver_season_stats[['year', 'driverId', 'win_rate_percent']],
            on=['year', 'driverId'],
            how='left'
        )
        
        df['pitStopDelta'] = df.groupby(['raceId', 'code'])['duration'].transform('median') - df.groupby(['raceId'])['duration'].transform('median') 
        df = df.sort_values(by='raceId').reset_index(drop=True)
        df['avg_pitstop_delta_last_10_races'] = df.groupby('code')['pitStopDelta'].rolling(
            window=10, 
            min_periods=1
        ).median().reset_index(level=0, drop=True)
        
        X = df[['grid', 'position', 'win_rate_percent', 'avg_pitstop_delta_last_10_races']]
        y = df['positionOrder']

        # Fehlende Werte entfernen
        df_model = df[['grid', 'position', 'win_rate_percent', 'positionOrder', 'avg_pitstop_delta_last_10_races']].dropna()
        X = df_model[['grid', 'position', 'win_rate_percent', 'avg_pitstop_delta_last_10_races']]
        y = df_model['positionOrder']

        # Modell trainieren
        ## Train/Test Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=0.2,      # 20% für Testing
            random_state=42     # Reproduzierbarkeit
        )
        
        logreg = LogisticRegression(max_iter=1000, random_state=42)
        logreg.fit(X_train, y_train)
        y_pred_logreg = logreg.predict(X_test)
        accuracy_logreg = accuracy_score(y_test, y_pred_logreg)

        # Evaluation

        # Modell speichern
        
        st.session_state["trained_model"] = logreg
        
    with col2:
        st.header("Vorhersage")

        if "trained_model" in st.session_state:
            st.write("Gib Eingabedaten ein:")

            grid = st.number_input("Startposition", min_value=1, max_value=20, value=5)
            position = st.number_input("Aktueller Platz in der Meisterschaft", min_value=1, max_value=20, value=5)
            win_rate = st.number_input("Gewinnrate (%)", value=10.0)
            pitstop_delta = st.number_input("Ø PitStop-Differenz (letzte 10 Rennen)", value=0.0)

            if st.button("Vorhersage starten"):
                model = st.session_state["trained_model"]

                X_new = pd.DataFrame([[
                    grid,
                    position,
                    win_rate,
                    pitstop_delta
                ]], columns=[
                    'grid',
                    'position',
                    'win_rate_percent',
                    'avg_pitstop_delta_last_10_races'
                ])

                prediction = model.predict(X_new)
                print(prediction)
                if prediction < 2 :
                    st.write("Fahrer wird das Rennen gewinnen :)")
                else:
                    st.write("Fahrer wird das Rennen nicht gewinnen :-(")

        else:
            st.info("Bitte zuerst links ein Modell trainieren.")
