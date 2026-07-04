import "./forecast.css";
import { useNavigate } from "react-router-dom";

const weekDays = [
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday"
];

function Forecast({ data }) {
    const navigate = useNavigate();
    return (
        <div className="prediction-container">
            <div className="prediction-header">

                <h2>
                    ML Forecast for {data.city}
                </h2>

                <button
                    className="back-button"
                    onClick={() => navigate("/weather")}
                >
                    Back
                </button>

            </div>
            <div className="prediction-cards">
                {data.predictions.map((item, index) => (
                    <div className="prediction-card" key={index}>
                        <div className="left-section">
                            <h3>
                                {weekDays[new Date(item.date).getDay()]}
                            </h3>
                        </div>
                        <div className="right-section">
                            <p className="temperature-section">
                                <span className="max-temp">
                                    {item.max}°C
                                </span>

                                <span className="slash">
                                    /
                                </span>

                                <span className="min-temp">
                                    {item.min}°C
                                </span>
                            </p>
                        </div>
                    </div>

                ))
                }
            </div>
        </div>
    );
}

export default Forecast;