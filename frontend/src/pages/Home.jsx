import { useNavigate } from "react-router-dom";
import "./Home.css";

function Home() {
  const navigate = useNavigate();

  return (
    <div className="home-container">

      <div className="float-card float-card-1">
        <span>Detection Accuracy</span>
        <strong>95.4%</strong>
      </div>

      <div className="float-card float-card-2">
        <span>Alerts</span>
        <strong>Real-time</strong>
      </div>

      <div className="float-card float-card-3">
        <span>Monitoring</span>
        <strong>24/7</strong>
      </div>

      <div className="overlay">

        <div className="logo">DF</div>

        <h1>Driver Fatigue Monitoring System</h1>

        <p>
          AI Powered Driver Safety & Monitoring
        </p>

        <div className="buttons">

          <button
            onClick={() => navigate("/driver")}
          >
            Driver Login
          </button>

          <button
            onClick={() => navigate("/authority")}
          >
            Authority Login
          </button>

        </div>

      </div>

    </div>
  );
}

export default Home;