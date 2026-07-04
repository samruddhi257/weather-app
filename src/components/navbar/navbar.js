import "./navbar.css";
import { useLocation } from "react-router-dom";

function Navbar() {
    const location = useLocation();

    return (
        <div className="navbar">
            <h1>
                Weather Forecast AI
            </h1>
            <div className="nav-links">
                
                <span
                    className={
                        location.pathname === "/"
                        ? "active-link"
                        : ""
                    }
                >
                    Home
                </span>

                <span
                    className={
                        location.pathname === "/weather"
                        ? "active-link"
                        : ""
                    }
                >
                    Current Weather
                </span>

                <span
                    className={
                        location.pathname === "/forecast"
                        ? "active-link"
                        : ""
                    }
                >
                    ML Forecast
                </span>

            </div>

        </div>
    );
}

export default Navbar;