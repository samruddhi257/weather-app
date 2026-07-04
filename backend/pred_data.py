import requests
import pandas as pd
import numpy as np
import joblib

city_config = {
    "mumbai": {
        "latitude": 19.1167,
        "longitude": 72.85
    },
    "nashik": {
        "latitude": 20,
        "longitude": 73.7833
    },
    "pune": {
        "latitude": 18.5333,
        "longitude": 73.85
    },
    "nagpur": {
        "latitude": 21.15,
        "longitude": 79.1167
    }
}

selected_city = "nagpur"

def fetch_weather_data(latitude,longitude,start_date,end_date):

    url = (
        "https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={latitude}"
        f"&longitude={longitude}"
        f"&start_date={start_date}"
        f"&end_date={end_date}"
        "&daily=temperature_2m_max,"
        "temperature_2m_min,"
        "precipitation_sum,"
        "wind_speed_10m_max"
        "&hourly=pressure_msl"
        "&timezone=auto"
    )

    response = requests.get(url)
    data = response.json()
    return data

data = fetch_weather_data(
    latitude=city_config[selected_city]["latitude"],
    longitude=city_config[selected_city]["longitude"],
    start_date="2026-05-01",
    end_date="2026-05-21"
)

# print(data.keys())
daily_data = data["daily"]
daily_df = pd.DataFrame(daily_data)
# print(daily_df.head())
# print(daily_df.columns)

hourly_data = data["hourly"]
hourly_df = pd.DataFrame(hourly_data)
# print(f"Hourly:{hourly_df.columns}")

hourly_df["time"] = pd.to_datetime(hourly_df["time"])
hourly_df["date"] = (hourly_df["time"].dt.date)

pressure_df = (hourly_df.groupby("date")["pressure_msl"].mean().reset_index())
pressure_df = pressure_df.rename(columns={"pressure_msl": "air_pressure"})

# print(pressure_df.columns)

daily_df["time"] = pd.to_datetime(daily_df["time"]).dt.date

daily_df = daily_df.rename(
    columns={
        "time": "date",
        "temperature_2m_max": "max_temp",
        "temperature_2m_min": "min_temp",
        "precipitation_sum": "rainfall",
        "wind_speed_10m_max": "wind_speed"
    }
)

final_df = daily_df.merge(pressure_df,on="date")

# print(final_df.columns)

def preprocess_prediction_data(df):
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year

    df["month_num"] = df["date"].dt.month
    df["month_sin"] = np.sin(2 * np.pi * df["month_num"] / 12)
    df["month_cos"] = np.cos(2 * np.pi * df["month_num"] / 12)

    df["day_of_year"] = (df["date"].dt.dayofyear)
    df["day_sin"] = np.sin(2 * np.pi * df["day_of_year"] / 365)
    df["day_cos"] = np.cos(2 * np.pi * df["day_of_year"] / 365)

    return df

final_df = preprocess_prediction_data(final_df)

# print(final_df.columns)

def create_prediction_lag_features(df):
    df["max_temp_lag1"] = (df["max_temp"].shift(1))
    df["min_temp_lag1"] = (df["min_temp"].shift(1))
    df["max_temp_lag2"] = (df["max_temp"].shift(2))
    df["min_temp_lag2"] = (df["min_temp"].shift(2))
    df["max_temp_lag3"] = (df["max_temp"].shift(3))
    df["min_temp_lag3"] = (df["min_temp"].shift(3))
    df["max_temp_lag7"] = (df["max_temp"].shift(7))
    df["min_temp_lag7"] = (df["min_temp"].shift(7))
    df["max_temp_rolling7"] = (df["max_temp"].shift(1).rolling(window=7).mean())
    df["min_temp_rolling7"] = (df["min_temp"].shift(1).rolling(window=7).mean())
    return df

final_df = create_prediction_lag_features(final_df)

# print(final_df.tail())

max_model = joblib.load(f"{selected_city}_max_temp_model.pkl")
min_model = joblib.load(f"{selected_city}_min_temp_model.pkl")

latest_row = final_df.iloc[-1]

prediction_features = pd.DataFrame([
    {
        "year": latest_row["year"],
        "month_sin": latest_row["month_sin"],
        "month_cos": latest_row["month_cos"],
        "day_sin": latest_row["day_sin"],
        "day_cos": latest_row["day_cos"],
        "wind_speed": latest_row["wind_speed"],
        "air_pressure": latest_row["air_pressure"],
        "max_temp_lag1": latest_row["max_temp_lag1"],
        "min_temp_lag1": latest_row["min_temp_lag1"],
        "max_temp_lag2": latest_row["max_temp_lag2"],
        "min_temp_lag2": latest_row["min_temp_lag2"],
        "max_temp_lag3": latest_row["max_temp_lag3"],
        "min_temp_lag3": latest_row["min_temp_lag3"],
        "max_temp_lag7": latest_row["max_temp_lag7"],
        "min_temp_lag7": latest_row["min_temp_lag7"],
        "max_temp_rolling7": latest_row["max_temp_rolling7"],
        "min_temp_rolling7": latest_row["min_temp_rolling7"]
    }
])

predicted_max = max_model.predict(
    prediction_features
)
predicted_min = min_model.predict(
    prediction_features
)

print(
    "Predicted Max Temp:",
    predicted_max[0]
)
print(
    "Predicted Min Temp:",
    predicted_min[0]
)