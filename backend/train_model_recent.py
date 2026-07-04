import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import (train_test_split,GridSearchCV)
from sklearn.ensemble import (RandomForestRegressor)
from sklearn.metrics import (mean_absolute_error,root_mean_squared_error,r2_score)

city_mapping = {
    "Mumbai": "mumbai",
    "Pune": "pune",
    "Nagpur": "nagpur",
    "Nashik": "nashik"
}

def load_data():
    df =  pd.read_csv("weather_recent.csv")
    return df

df = load_data()

def preprocess(df):
    df = df.copy()
    df["date"] = pd.to_datetime(
        df["date"],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )
    df = df.dropna(subset=["date"])

    df = df.rename(
        columns={
            "tmax": "max_temp",
            "tmin": "min_temp",
            "wspd": "wind_speed",
            "pres": "air_pressure"
        }
    )
    cols = [
        "max_temp",
        "min_temp",
        "wind_speed",
        "air_pressure"
    ]

    for col in cols:
        df[col] = pd.to_numeric(df[col],errors="coerce")
        # df[col] = (df[col].interpolate().bfill().ffill())

    df["year"] = (df["date"].dt.year)

    df["month_num"] = (df["date"].dt.month)
    df["month_sin"] = np.sin(2*np.pi*df["month_num"]/12)
    df["month_cos"] = np.cos(2*np.pi*df["month_num"]/12)

    df["day_of_year"] = (df["date"].dt.dayofyear)
    df["day_sin"] = np.sin(2*np.pi*df["day_of_year"]/365)
    df["day_cos"] = np.cos(2*np.pi*df["day_of_year"]/365)

    return df


def get_city_data(df,city_name):
    city_df = df[df["city"].str.strip().str.lower()==city_name.lower()]
    city_df = city_df.sort_values(by="date")
    city_df = city_df.reset_index(drop=True)

    return city_df


def create_lag_features(df):
    df = df.copy()

    # temp lags
    df["max_temp_lag1"] = (df["max_temp"].shift(1))
    df["min_temp_lag1"] = (df["min_temp"].shift(1))
    df["max_temp_lag2"] = (df["max_temp"].shift(2))
    df["min_temp_lag2"] = (df["min_temp"].shift(2))
    df["max_temp_lag3"] = (df["max_temp"].shift(3))
    df["min_temp_lag3"] = (df["min_temp"].shift(3))
    df["max_temp_lag7"] = (df["max_temp"].shift(7))
    df["min_temp_lag7"] = (df["min_temp"].shift(7))

    # rolling
    df["max_temp_rolling7"] = (df["max_temp"].shift(1).rolling(7).mean())
    df["min_temp_rolling7"] = (df["min_temp"].shift(1).rolling(7).mean())


    # wind
    df["wind_speed_lag1"] = (df["wind_speed"].shift(1))
    df["wind_speed_lag2"] = (df["wind_speed"].shift(2))
    df["wind_speed_lag3"] = (df["wind_speed"].shift(3))
    df["wind_speed_lag7"] = (df["wind_speed"].shift(7))
    df["wind_speed_rolling7"] = (df["wind_speed"].shift(1).rolling(7).mean())


    # pressure
    df["air_pressure_lag1"] = (df["air_pressure"].shift(1))
    df["air_pressure_lag2"] = (df["air_pressure"].shift(2))
    df["air_pressure_lag3"] = (df["air_pressure"].shift(3))
    df["air_pressure_lag7"] = (df["air_pressure"].shift(7))
    df["air_pressure_rolling7"] = (df["air_pressure"].shift(1).rolling(7).mean())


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
            "max_temp_rolling7",
            "min_temp_rolling7",
            "wind_speed_lag1",
            "wind_speed_lag2",
            "wind_speed_lag3",
            "wind_speed_lag7",
            "wind_speed_rolling7",
            "air_pressure_lag1",
            "air_pressure_lag2",
            "air_pressure_lag3",
            "air_pressure_lag7",
            "air_pressure_rolling7"
        ]
    )

    return df

def train_model(df,target_column):

    X = df[[
        "year",
        "month_sin",
        "month_cos",
        "day_sin",
        "day_cos",

        "wind_speed",
        "air_pressure",

        "max_temp_lag1",
        "min_temp_lag1",
        "max_temp_lag2",
        "min_temp_lag2",
        "max_temp_lag3",
        "min_temp_lag3",
        "max_temp_lag7",
        "min_temp_lag7",
        "max_temp_rolling7",
        "min_temp_rolling7",

        "wind_speed_lag1",
        "wind_speed_lag2",
        "wind_speed_lag3",
        "wind_speed_lag7",
        "wind_speed_rolling7",

        "air_pressure_lag1",
        "air_pressure_lag2",
        "air_pressure_lag3",
        "air_pressure_lag7",
        "air_pressure_rolling7"
    ]]

    y = df[target_column]

    X_train, X_test, y_train, y_test = (train_test_split(X,y,test_size=0.2,shuffle=False))

    param_grid = {
        "n_estimators":[100,200],
        "max_depth":[10,20,None],
        "min_samples_split":[2,5],
        "min_samples_leaf":[1,2]
    }

    rf = RandomForestRegressor(random_state=42)

    grid_search = GridSearchCV(
        estimator=rf,
        param_grid=param_grid,
        cv=3,
        scoring="r2",
        n_jobs=-1
    )

    grid_search.fit(X_train,y_train)
    model = (grid_search.best_estimator_)

    predictions = model.predict(X_test)

    return (
        model,
        predictions,
        y_test
    )

def evaluate_model(y_test,predictions):
    print("MAE:",mean_absolute_error(y_test,predictions))
    print("RMSE:",root_mean_squared_error(y_test,predictions))
    print("R²:",r2_score(y_test,predictions))


def save_model(model,filename):
    joblib.dump(model,filename)


for csv_city, model_city in city_mapping.items():
    print(f"\nTRAINING {model_city.upper()} MODELS")

    city_df = get_city_data(df,csv_city)
    city_df = preprocess(city_df)
    city_df = create_lag_features(city_df)

    max_model,max_pred,max_test = train_model(city_df,"max_temp")
    min_model,min_pred,min_test = train_model(city_df,"min_temp")
    wind_model,wind_pred,wind_test = train_model(city_df,"wind_speed")
    pressure_model,pressure_pred,pressure_test = train_model(city_df,"air_pressure")

    print("\nMAX TEMP")
    evaluate_model(max_test,max_pred)

    print("\nMIN TEMP")
    evaluate_model(min_test,min_pred)

    print("\nWIND")
    evaluate_model(wind_test,wind_pred)

    print("\nPRESSURE")
    evaluate_model(pressure_test,pressure_pred)


    save_model(max_model,f"models/{model_city}_max_temp_recent.pkl")
    save_model(min_model,f"models/{model_city}_min_temp_recent.pkl")
    save_model(wind_model,f"models/{model_city}_wind_speed_recent.pkl")
    save_model(pressure_model,f"models/{model_city}_air_pressure_recent.pkl")