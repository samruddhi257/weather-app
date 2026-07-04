import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import (train_test_split, GridSearchCV)
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (mean_absolute_error,root_mean_squared_error,r2_score)
# from xgboost import XGBRegressor

city_mapping = {
    "Bombay / Santacruz": "mumbai",
    "Poona": "pune",
    "Nagpur Mayo Hospital": "nagpur",
    "Nasik": "nashik"
}

def load_data():
    df = pd.read_csv("weather.csv")
    return df

df = load_data()

def preprocess(df):
    df["date_of_record"] = pd.to_datetime(df["date_of_record"],dayfirst=True)
    df["year"] = df["date_of_record"].dt.year
    df["month_num"] = df["date_of_record"].dt.month

    df["month_sin"] = np.sin(2 * np.pi * df["month_num"] / 12)
    df["month_cos"] = np.cos(2 * np.pi * df["month_num"] / 12)

    df["day_of_year"] = (df["date_of_record"].dt.dayofyear)

    df["day_sin"] = np.sin(2 * np.pi * df["day_of_year"] / 365)
    df["day_cos"] = np.cos(2 * np.pi * df["day_of_year"] / 365)

    # df["day"] = df["date_of_record"].dt.day
    # df["max_temp"] = df["max_temp"].interpolate()
    # df["min_temp"] = df["min_temp"].interpolate()
    # df["wind_speed"] = df["wind_speed"].interpolate()
    # df["air_pressure"] = df["air_pressure"].interpolate()
    return df

df = preprocess(df)

# print(df.head())
# print(df["station_name"].unique())

def get_city_data(df, station_name):
    city_df = df[df["station_name"] == station_name]
    city_df = city_df.sort_values(by="date_of_record")
    city_df = city_df.reset_index(drop=True)

    city_df["max_temp"] = (city_df["max_temp"].interpolate())
    city_df["min_temp"] = (city_df["min_temp"].interpolate())
    city_df["wind_speed"] = (city_df["wind_speed"].interpolate())
    city_df["air_pressure"] = (city_df["air_pressure"].interpolate())

    city_df = city_df.dropna(
        subset=[
            "max_temp",
            "min_temp",
            "wind_speed",
            "air_pressure"
        ]
    )
    return city_df

def create_lag_features(df):
    # TEMPERATURE LAGS
    df["max_temp_lag1"] = df["max_temp"].shift(1)
    df["min_temp_lag1"] = df["min_temp"].shift(1)
    df["max_temp_lag2"] = df["max_temp"].shift(2)
    df["min_temp_lag2"] = df["min_temp"].shift(2)
    df["max_temp_lag3"] = df["max_temp"].shift(3)
    df["min_temp_lag3"] = df["min_temp"].shift(3)
    df["max_temp_lag7"] = df["max_temp"].shift(7)
    df["min_temp_lag7"] = df["min_temp"].shift(7)
    
    # TEMPERATURE ROLLING FEATURES  
    # df["max_temp_rolling7"] = (df["max_temp"].shift(1).rolling(window=7).mean())
    # df["min_temp_rolling7"] = (df["min_temp"].shift(1).rolling(window=7).mean())

    # WIND SPEED LAGS
    df["wind_speed_lag1"] = (df["wind_speed"].shift(1))
    df["wind_speed_lag2"] = (df["wind_speed"].shift(2))
    df["wind_speed_lag3"] = (df["wind_speed"].shift(3))
    df["wind_speed_lag7"] = (df["wind_speed"].shift(7))

    # WIND SPEED ROLLING
    # df["wind_speed_rolling7"] = (df["wind_speed"].shift(1).rolling(window=7).mean())

    # AIR PRESSURE LAGS
    df["air_pressure_lag1"] = (df["air_pressure"].shift(1))
    df["air_pressure_lag2"] = (df["air_pressure"].shift(2))
    df["air_pressure_lag3"] = (df["air_pressure"].shift(3))
    df["air_pressure_lag7"] = (df["air_pressure"].shift(7))

    # AIR PRESSURE ROLLING
    # df["air_pressure_rolling7"] = (df["air_pressure"].shift(1).rolling(window=7).mean())

    df = df.dropna(
        subset=[
            "max_temp_lag1",
            "min_temp_lag1",
            "max_temp_lag2",
            "min_temp_lag2",
            "max_temp_lag3",
            "min_temp_lag3",
            "max_temp_lag7",
            "min_temp_lag7",

            # "max_temp_rolling7",
            # "min_temp_rolling7",
            "wind_speed_lag1",
            "wind_speed_lag2",
            "wind_speed_lag3",
            "wind_speed_lag7",
            # "wind_speed_rolling7",

            "air_pressure_lag1",
            "air_pressure_lag2",
            "air_pressure_lag3",
            "air_pressure_lag7",
            # "air_pressure_rolling7"
        ]
    )
    return df

# mumbai_df = get_city_data(df,"Bombay / Santacruz")
# print(mumbai_df[["station_name", "date_of_record"]].head())
# mumbai_df = create_lag_features(mumbai_df)
# print(mumbai_df[["date_of_record","max_temp","max_temp_lag1"]].head())

def train_model(df, target_column):
    X = df[["year",
            "month_sin",
            "month_cos",
            "day_sin",
            "day_cos",

            # current weather values
            "max_temp",
            "min_temp",
            "wind_speed",
            "air_pressure",

            # TEMP FEATURES
            "max_temp_lag1",
            "min_temp_lag1",
            "max_temp_lag2",
            "min_temp_lag2",
            "max_temp_lag3",
            "min_temp_lag3",
            "max_temp_lag7",
            "min_temp_lag7",
            # "max_temp_rolling7",
            # "min_temp_rolling7",

            # WIND FEATURES
            "wind_speed_lag1",
            "wind_speed_lag2",
            "wind_speed_lag3",
            "wind_speed_lag7",
            # "wind_speed_rolling7",

            # PRESSURE FEATURES
            "air_pressure_lag1",
            "air_pressure_lag2",
            "air_pressure_lag3",
            "air_pressure_lag7"
            # "air_pressure_rolling7"
        ]
    ]

    if target_column == "max_temp":
        X = X.drop(columns=["max_temp","min_temp"])

    if target_column == "min_temp":
        X = X.drop(columns=["min_temp","max_temp"])

    if target_column == "wind_speed":
        X = X.drop(columns=["wind_speed"])

    if target_column == "air_pressure":
        X = X.drop(columns=["air_pressure"])

    y = df[target_column]

    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2,shuffle=False)

    # model = RandomForestRegressor(
    #     n_estimators=100,
    #     random_state=42
    # )
    # model.fit(X_train, y_train)

    param_grid = {
        "n_estimators": [100, 200],
        "max_depth": [10, 20, None],
        "min_samples_split": [2, 5],
        "min_samples_leaf": [1, 2]
    }

    rf = RandomForestRegressor(random_state=42)

    grid_search = GridSearchCV(
        estimator=rf,
        param_grid=param_grid,
        cv=3,
        scoring="r2",
        n_jobs=-1
    )

    grid_search.fit(X_train, y_train)
    model = grid_search.best_estimator_
    # print(grid_search.best_params_)

    # model = XGBRegressor(
    #     n_estimators=200,
    #     learning_rate=0.05,
    #     max_depth=6,
    #     random_state=42
    # )
    # model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    return model, predictions, y_test

# max_model, max_predictions, max_y_test = train_model(mumbai_df,"max_temp")
# min_model, min_predictions, min_y_test = train_model(mumbai_df,"min_temp")

# print(predictions[:5])

def evaluate_model(y_test, predictions):
    mae = mean_absolute_error(y_test,predictions)
    rmse = root_mean_squared_error(y_test,predictions)
    r2 = r2_score(y_test,predictions)
    print("MAE:", mae)
    print("RMSE:", rmse)
    print("R²:", r2)    

# print("MAX TEMP MODEL")
# evaluate_model(max_y_test,max_predictions)
# print()
# print("MIN TEMP MODEL")
# evaluate_model(min_y_test,min_predictions)

def save_model(model, filename):
    joblib.dump(model,filename)

# save_model(max_model,"mumbai_max_temp_model.pkl")
# save_model(min_model,"mumbai_min_temp_model.pkl")

for station_name, city_name in city_mapping.items():
    print(f"\nTRAINING {city_name.upper()} MODELS")

    city_df = get_city_data(df,station_name)
    city_df = create_lag_features(city_df)

    max_model, max_predictions, max_y_test = train_model(city_df,"max_temp")
    min_model, min_predictions, min_y_test = train_model(city_df,"min_temp")
    wind_model, wind_predictions, wind_y_test = train_model(city_df,"wind_speed")
    pressure_model, pressure_predictions, pressure_y_test = train_model(city_df,"air_pressure")

    print("\nMAX TEMP MODEL")
    evaluate_model(max_y_test,max_predictions)

    print("\nMIN TEMP MODEL")
    evaluate_model(min_y_test,min_predictions)

    print("\nWIND SPEED MODEL")
    evaluate_model(wind_y_test,wind_predictions)

    print("\nAIR PRESSURE MODEL")
    evaluate_model(pressure_y_test,pressure_predictions)

    save_model(max_model,f"{city_name}_max_temp_model.pkl")
    save_model(min_model,f"{city_name}_min_temp_model.pkl")
    save_model(wind_model,f"{city_name}_wind_speed_model.pkl")
    save_model(pressure_model,f"{city_name}_air_pressure_model.pkl")