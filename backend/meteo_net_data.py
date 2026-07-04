import requests
import pandas as pd

API_KEY = "YOUR_RAPID_API_KEY"

url = "https://meteostat.p.rapidapi.com/point/daily"

headers = {
    "X-RapidAPI-Key": '2259faeb06msh4b54b39ca53a394p179570jsn84a0595a5427',
    "X-RapidAPI-Host": "meteostat.p.rapidapi.com"
}

cities = [
    {
        "name": "Mumbai",
        "lat": "19.1167",
        "lon": "72.85",
        "start": "2016-02-11",
        "end": "2026-02-07"
    },
    {
        "name": "Nashik",
        "lat": "20",
        "lon": "73.7833",
        "start": "2021-01-02",
        "end": "2026-01-31"
    },
    {
        "name": "Pune",
        "lat": "18.5333",
        "lon": "73.85",
        "start": "2021-01-02",
        "end": "2026-01-31"
    },
    {
        "name": "Nagpur",
        "lat": "21.15",
        "lon": "79.1167",
        "start": "2017-04-08",
        "end": "2026-01-31"
    }
]

all_data = []
for city in cities:
    params = {
        "lat": city["lat"],
        "lon": city["lon"],
        "start": city["start"],
        "end": city["end"],
        "units": "metric"
    }
    try:

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30
        )

        if response.status_code == 200:
            json_data = response.json()
            if "data" in json_data and len(json_data["data"]) > 0:
                df = pd.DataFrame(json_data["data"])
                df["city"] = city["name"]

                filename = f"{city['name']}_weather.csv"
                df.to_csv(filename,index=False)
                all_data.append(df)

            else:
                print(f"No data found for {city['name']}")

        else:
            print(f"Error {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"Exception for {city['name']}: {e}")

if len(all_data) > 0:
    combined_df = pd.concat(all_data,ignore_index=True)
    combined_df.to_csv("all_cities_weather.csv",index=False)

else:
    print("\nNo data downloaded.")