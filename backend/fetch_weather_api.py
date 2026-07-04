import requests

API_KEY = "YOUR_API_KEY"

lat = 18.52
lon = 73.85

url = (
    f"https://history.openweathermap.org/data/2.5/history/city?"
    f"lat={lat}&lon={lon}"
    f"&type=hour"
    f"&start=1704067200"
    f"&end=1704153600"
    f"&appid=88874b3109e203fde6863c418fabef18"
)

response = requests.get(url)

data = response.json()

print(data)