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

def fetch_weather_data(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "past_days": 21,
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "wind_speed_10m_max"
        ),
        "hourly": "pressure_msl",
        "timezone": "auto"
    }

    try:
        response = requests.get(url,params=params,timeout=15)
        response.raise_for_status() 
        return response.json()

    except Exception as e:
        print("\nERROR:")
        print(type(e))
        print(e)
        return None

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

def create_prediction_lag_features(df):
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
    return df

def predict_weather(city_name):
    latitude = city_config[city_name]["latitude"]
    longitude = city_config[city_name]["longitude"]
    # data = fetch_weather_data(
    #     latitude=latitude,
    #     longitude=longitude,
    #     start_date="2026-05-01",
    #     end_date="2026-05-21"
    # )

    data = fetch_weather_data(latitude=latitude,longitude=longitude)

    if data is None:
        return {
            "city": city_name,
            "predictions": [],
            "error": "Unable to fetch weather data"
        }
    
    daily_data = data["daily"]
    daily_df = pd.DataFrame(daily_data)

    hourly_data = data["hourly"]
    hourly_df = pd.DataFrame(hourly_data)
    hourly_df["time"] = pd.to_datetime(hourly_df["time"])
    hourly_df["date"] = (hourly_df["time"].dt.date)

    pressure_df = (hourly_df.groupby("date")["pressure_msl"].mean().reset_index())
    pressure_df = pressure_df.rename(columns={"pressure_msl": "air_pressure"})

    daily_df["time"] = pd.to_datetime(daily_df["time"]).dt.date
    daily_df = daily_df.rename(columns={"time": "date",
                                        "temperature_2m_max": "max_temp",
                                        "temperature_2m_min": "min_temp",
                                        "precipitation_sum": "rainfall",
                                        "wind_speed_10m_max": "wind_speed"})

    final_df = daily_df.merge(pressure_df,on="date")
    final_df = preprocess_prediction_data(final_df)
    final_df = create_prediction_lag_features(final_df)

    # latest_row = final_df.iloc[-1]

    # prediction_features = pd.DataFrame([
    #     {
    #         "year": latest_row["year"],
    #         "month_sin": latest_row["month_sin"],
    #         "month_cos": latest_row["month_cos"],
    #         "day_sin": latest_row["day_sin"],
    #         "day_cos": latest_row["day_cos"],
    #         "wind_speed": latest_row["wind_speed"],
    #         "air_pressure": latest_row["air_pressure"],
    #         "max_temp_lag1": latest_row["max_temp_lag1"],
    #         "min_temp_lag1": latest_row["min_temp_lag1"],
    #         "max_temp_lag2": latest_row["max_temp_lag2"],
    #         "min_temp_lag2": latest_row["min_temp_lag2"],
    #         "max_temp_lag3": latest_row["max_temp_lag3"],
    #         "min_temp_lag3": latest_row["min_temp_lag3"],
    #         "max_temp_lag7": latest_row["max_temp_lag7"],
    #         "min_temp_lag7": latest_row["min_temp_lag7"],
    #         "max_temp_rolling7": latest_row["max_temp_rolling7"],
    #         "min_temp_rolling7": latest_row["min_temp_rolling7"]
    #     }
    # ])

    # max_model = joblib.load(f"models/{city_name}_max_temp_model.pkl")
    # min_model = joblib.load(f"models/{city_name}_min_temp_model.pkl")

    # predicted_max = max_model.predict(prediction_features)[0]
    # predicted_min = min_model.predict(prediction_features)[0]

    # return {
    #     "city": city_name,
    #     "predicted_max_temp": round(predicted_max,1),
    #     "predicted_min_temp": round(predicted_min,1)
    # }

    max_model = joblib.load(f"models/{city_name}_max_temp_model.pkl")
    min_model = joblib.load(f"models/{city_name}_min_temp_model.pkl")
    wind_model = joblib.load(f"models/{city_name}_wind_speed_model.pkl")
    pressure_model = joblib.load(f"models/{city_name}_air_pressure_model.pkl")

    future_predictions = []

    future_df = final_df.copy()

    for i in range(7):
        latest_row = future_df.iloc[-1]
        next_date = (latest_row["date"] + pd.Timedelta(days=1))

        year = next_date.year
        month_num = next_date.month
        month_sin = np.sin(2 * np.pi * month_num / 12)
        month_cos = np.cos(2 * np.pi * month_num / 12)
        day_of_year = next_date.timetuple().tm_yday
        day_sin = np.sin(2 * np.pi * day_of_year / 365)
        day_cos = np.cos(2 * np.pi * day_of_year / 365)
        base_features = {
            "year": year,
            "month_sin": month_sin,
            "month_cos": month_cos,
            "day_sin": day_sin,
            "day_cos": day_cos,

            "max_temp": latest_row["max_temp"],
            "min_temp": latest_row["min_temp"],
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
            # "max_temp_rolling7": latest_row["max_temp_rolling7"],
            # "min_temp_rolling7": latest_row["min_temp_rolling7"],

            "wind_speed_lag1": latest_row["wind_speed_lag1"],
            "wind_speed_lag2": latest_row["wind_speed_lag2"],
            "wind_speed_lag3": latest_row["wind_speed_lag3"],
            "wind_speed_lag7": latest_row["wind_speed_lag7"],
            # "wind_speed_rolling7": latest_row["wind_speed_rolling7"],

            "air_pressure_lag1": latest_row["air_pressure_lag1"],
            "air_pressure_lag2": latest_row["air_pressure_lag2"],
            "air_pressure_lag3": latest_row["air_pressure_lag3"],
            "air_pressure_lag7": latest_row["air_pressure_lag7"]
            # "air_pressure_rolling7": latest_row["air_pressure_rolling7"]
        }

        max_features = pd.DataFrame([base_features]).drop(
            columns=["max_temp","min_temp"]
        )
        min_features = pd.DataFrame([base_features]).drop(
            columns=["min_temp","max_temp"]
        )
        wind_features = pd.DataFrame([base_features]).drop(
            columns=["wind_speed"]
        )
        pressure_features = pd.DataFrame([base_features]).drop(
            columns=["air_pressure"]
        )

        predicted_max = max_model.predict(max_features)[0]
        predicted_min = min_model.predict(min_features)[0]
        predicted_wind = wind_model.predict(wind_features)[0]
        predicted_pressure = pressure_model.predict(pressure_features)[0]

        # print("Predicted Max Temp:", predicted_max)
        # print("Predicted Min Temp:", predicted_min)
        # print("Predicted Wind Speed:", predicted_wind)
        # print("Predicted Air Pressure:", predicted_pressure)

        future_predictions.append({
        "date": str(next_date.date()),
        "max": round(predicted_max, 1),
        "min": round(predicted_min, 1),
        "wind_speed": round(predicted_wind, 1),
        "air_pressure": round(predicted_pressure, 1)
        }
        )

        future_row = {
            "date": next_date,
            "max_temp": predicted_max,
            "min_temp": predicted_min,
            "wind_speed": predicted_wind,
            "air_pressure": predicted_pressure
            }

        future_df = pd.concat([future_df,pd.DataFrame([future_row])],ignore_index=True)

        future_df = preprocess_prediction_data(future_df)
        future_df = create_prediction_lag_features(future_df)

    return {
    "city": city_name,
    "predictions": future_predictions
    }