import { useState } from "react";
import "./App.css";

import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  LineElement,
  CategoryScale,
  LinearScale,
  PointElement
} from "chart.js";

ChartJS.register(LineElement, CategoryScale, LinearScale, PointElement);

function App() {
  const [workload, setWorkload] = useState(5);
  const [fatigue, setFatigue] = useState(5);
  const [designation, setDesignation] = useState(2);
  const [wfh, setWfh] = useState(1);

  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(false);

  // -----------------------------
  // Fetch History
  // -----------------------------
  const fetchHistory = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/history");
      const data = await response.json();
      setHistory(data.history.reverse());
    } catch (err) {
      console.error("Error fetching history", err);
    }
  };

  // -----------------------------
  // Fetch Forecast
  // -----------------------------
  const fetchForecast = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/forecast");
      const data = await response.json();
      setForecast(data);
    } catch (err) {
      console.error("Error fetching forecast", err);
    }
  };

  // -----------------------------
  // Predict Risk
  // -----------------------------
  const predictRisk = async () => {
    setLoading(true);
    try {
      const response = await fetch("http://127.0.0.1:8001/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          workload: parseFloat(workload),
          mental_fatigue: parseFloat(fatigue),
          designation: parseInt(designation),
          wfh: parseInt(wfh)
        })
      });

      const data = await response.json();
      setResult(data);

      // Refresh analytics
      fetchHistory();
      fetchForecast();
    } catch (err) {
      alert("Error connecting to HFPS backend");
      console.error(err);
    }
    setLoading(false);
  };

  // -----------------------------
  // Chart Data
  // -----------------------------
  const chartData = {
    labels: history.map((h, idx) => `#${idx + 1}`),
    datasets: [
      {
        label: "Risk Probability %",
        data: history.map(h => h.risk_probability),
        fill: false,
        borderColor: "blue",
        tension: 0.3
      }
    ]
  };

  return (
    <div style={{ padding: "40px", fontFamily: "Arial" }}>
      <h1>🧠 Human Failure Prediction System</h1>
      <p>Full-Stack ML Dashboard</p>

      {/* Inputs */}
      <div>
        <label>Workload: {workload}</label><br />
        <input type="range" min="0" max="10" value={workload}
          onChange={(e) => setWorkload(e.target.value)} />
      </div>

      <div>
        <label>Mental Fatigue: {fatigue}</label><br />
        <input type="range" min="0" max="10" value={fatigue}
          onChange={(e) => setFatigue(e.target.value)} />
      </div>

      <div>
        <label>Designation</label><br />
        <input type="number" value={designation}
          onChange={(e) => setDesignation(e.target.value)} />
      </div>

      <div>
        <label>Work From Home</label><br />
        <select value={wfh} onChange={(e) => setWfh(e.target.value)}>
          <option value="1">Yes</option>
          <option value="0">No</option>
        </select>
      </div>

      <br />
      <button onClick={predictRisk} disabled={loading}>
        {loading ? "Predicting..." : "🔍 Predict Risk"}
      </button>

      {/* Prediction Result */}
      {result && (
        <div style={{ marginTop: "30px" }}>
          <h2>Risk Probability: {result.risk_probability}%</h2>
          <h2>Risk Level: {result.risk_level}</h2>

          <h3>Top Risk Factors:</h3>
          <ul>
            {result.top_factors.map((f, i) => (
              <li key={i}>{f}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Forecast */}
      {forecast && forecast.future_risk_estimate !== null && (
        <div style={{ marginTop: "30px", border: "2px solid #444", padding: "15px" }}>
          <h2>🔮 Future Risk Forecast</h2>
          <p><b>Estimated Future Risk:</b> {forecast.future_risk_estimate}%</p>
          <p><b>Trend Change:</b> {forecast.trend_change}%</p>

          {forecast.trend_change > 0 && (
            <p style={{ color: "red" }}>📈 Risk is trending UP — take action</p>
          )}

          {forecast.trend_change <= 0 && (
            <p style={{ color: "green" }}>📉 Risk is stable or decreasing</p>
          )}
        </div>
      )}

      {/* Chart */}
      {history.length > 0 && (
        <>
          <hr />
          <h2>📈 Risk Trend</h2>
          <div style={{ width: "600px", margin: "auto" }}>
            <Line data={chartData} />
          </div>
        </>
      )}

      {/* History Table */}
      {history.length > 0 && (
        <>
          <h2>📜 Prediction History</h2>
          <table border="1" cellPadding="6" style={{ margin: "auto" }}>
            <thead>
              <tr>
                <th>#</th>
                <th>Workload</th>
                <th>Fatigue</th>
                <th>Risk %</th>
                <th>Level</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              {history.map((h, idx) => (
                <tr key={idx}>
                  <td>{idx + 1}</td>
                  <td>{h.workload}</td>
                  <td>{h.mental_fatigue}</td>
                  <td>{h.risk_probability}</td>
                  <td>{h.risk_level}</td>
                  <td>{h.timestamp.split("T")[0]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default App;