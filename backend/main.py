from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from utils.predict import predict_weather
# from utils.predict_recent import predict_weather

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return{"message":"Backend running successfully"}

# @app.get("/predict")
# def predict():

#     prediction_data = [
#         {
#             "day": "Monday",
#             "max": 32,
#             "min": 24
#         },
#         {
#             "day": "Tuesday",
#             "max": 30,
#             "min": 23
#         },
#         {
#             "day": "Wednesday",
#             "max": 29,
#             "min": 22
#         }
#     ]

#     return prediction_data

@app.get("/ml-prediction/{city_name}")
def get_ml_prediction(city_name):
    result = predict_weather(city_name)
    return result