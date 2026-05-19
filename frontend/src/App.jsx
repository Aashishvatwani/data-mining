import { useState, useEffect } from 'react';
import './App.css';

const API_BASE_URL = "http://127.0.0.1:8000";

function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [info, setInfo] = useState(null);
  const [predictData, setPredictData] = useState({
    login_time: "2026-05-19 11:30:00",
    usb_inserted: 0,
    failed_login_count: 0,
    download_size: 12000,
    unusual_pc: 0
  });
  const [predictionResult, setPredictionResult] = useState(null);

  useEffect(() => {
    fetch(`${API_BASE_URL}/info`)
      .then(res => res.json())
      .then(data => setInfo(data))
      .catch(err => console.error("Error fetching info", err));
  }, []);

  const handlePredictSubmit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          login_time: predictData.login_time,
          usb_inserted: Number(predictData.usb_inserted),
          failed_login_count: Number(predictData.failed_login_count),
          download_size: Number(predictData.download_size),
          unusual_pc: Number(predictData.unusual_pc)
        })
      });
      const data = await res.json();
      setPredictionResult(data);
    } catch (err) {
      console.error(err);
      alert("Make sure your FastAPI backend is running on port 8000!");
    }
  };

  const handleChange = (e) => {
    setPredictData({ ...predictData, [e.target.name]: e.target.value });
  };

  const applyPreset = (type) => {
    if (type === 'normal') {
      setPredictData({
        login_time: "2026-05-19 11:30:00",
        usb_inserted: 0,
        failed_login_count: 0,
        download_size: 12000,
        unusual_pc: 0
      });
      return;
    }
    setPredictData({
      login_time: "2026-05-19 03:30:00",
      usb_inserted: 1,
      failed_login_count: 8,
      download_size: 10000000000,
      unusual_pc: 1
    });
  };

  const pipelineSteps = [
    {
      title: 'Ingest + Normalize Logs',
      detail: 'Load raw logs, validate schema, coerce types, and output logs.csv.',
      artifacts: ['backend/datasets/logs.csv']
    },
    {
      title: 'Feature Engineering',
      detail: 'Derive late-night behavior and unusual PC usage plus core signals.',
      artifacts: ['late_night', 'usb_inserted', 'failed_login_count', 'download_size', 'unusual_pc']
    },
    {
      title: 'Supervised Training',
      detail: 'Train Decision Tree and compare accuracy with other algorithms.',
      artifacts: ['decision_tree.pkl', 'evaluation_report.txt', 'decision_tree.png']
    },
    {
      title: 'Unsupervised Detection',
      detail: 'Isolation Forest flags rare behaviors and generates alerts.',
      artifacts: ['isolation_forest.pkl', 'anomaly_distribution.png', 'recent_alerts.json']
    },
    {
      title: 'Deploy + Visualize',
      detail: 'Serve models with FastAPI and render charts in the React dashboard.',
      artifacts: ['/predict', '/info', '/preprocess', '/static/*']
    }
  ];

  const resultClass = predictionResult?.is_threat ? 'result danger' : 'result safe';

  return (
    <div className="app">
      <div className="bg-aurora" aria-hidden="true" />
      <div className="bg-grid" aria-hidden="true" />
      <div className="bg-orb orb-a" aria-hidden="true" />
      <div className="bg-orb orb-b" aria-hidden="true" />

      <header className="hero">
        <div className="hero-content">
          <div className="hero-title">
            <span className="hero-kicker">Threat Research Console</span>
            <h1>Shield Protocol: Cyber Threat System</h1>
            <p className="hero-sub">
              Live anomaly detection, supervised threat classification, and streaming telemetry for
              high-risk behavior.
            </p>
          </div>
          <div className="hero-cards">
            <div className="stat-card">
              <span className="stat-label">System Status</span>
              <span className="stat-value">Operational</span>
              <span className="stat-sub">FastAPI + React</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Model Stack</span>
              <span className="stat-value">DT + ISO</span>
              <span className="stat-sub">Supervised + Unsupervised</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Alert Scope</span>
              <span className="stat-value">Realtime</span>
              <span className="stat-sub">Behavioral signals</span>
            </div>
          </div>
        </div>

        <div className="tabs" role="tablist" aria-label="Dashboard tabs">
          <button
            className={`tab-button ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
            role="tab"
            aria-selected={activeTab === 'overview'}
          >
            Overview
          </button>
          <button
            className={`tab-button ${activeTab === 'metrics' ? 'active' : ''}`}
            onClick={() => setActiveTab('metrics')}
            role="tab"
            aria-selected={activeTab === 'metrics'}
          >
            Model Metrics
          </button>
          <button
            className={`tab-button ${activeTab === 'predict' ? 'active' : ''}`}
            onClick={() => setActiveTab('predict')}
            role="tab"
            aria-selected={activeTab === 'predict'}
          >
            Live Predictor
          </button>
        </div>
      </header>

      {activeTab === 'overview' && info && (
        <section className="section">
          <div className="section-header">
            <h2>Teacher Overview & Methodology</h2>
            <span className="section-tag">Pipeline</span>
          </div>

          <div className="grid two">
            <div className="panel">
              <h3>Preprocessing Methodology</h3>
              <p className="panel-text">{info.preprocessing}</p>
              <div className="chip-row">
                {info.features.map(f => (
                  <span key={f} className="chip">{f}</span>
                ))}
              </div>
            </div>
            <div className="panel glass">
              <h3>Behavioral Signals</h3>
              <ul className="signal-list">
                {info.features.map(f => (
                  <li key={f}>
                    <span className="signal-dot" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
              <div className="panel-note">Signals are generated from access logs and user context.</div>
            </div>
          </div>

          <div className="panel pipeline">
            <div className="panel-head">
              <h3>Pipeline Steps</h3>
              <span className="panel-tag">Workflow</span>
            </div>
            <div className="pipeline-steps">
              {pipelineSteps.map((step, idx) => (
                <div className="pipeline-step" key={step.title}>
                  <div className="step-index">0{idx + 1}</div>
                  <div className="step-body">
                    <h4>{step.title}</h4>
                    <p>{step.detail}</p>
                    <div className="step-tags">
                      {step.artifacts.map((item) => (
                        <span key={item} className="step-tag">{item}</span>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="panel table-panel">
            <div className="panel-head">
              <h3>Sample Dataset Records</h3>
              <span className="panel-tag">CSV</span>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    {info.sample_data[0] && Object.keys(info.sample_data[0]).map(k => (
                      <th key={k}>{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {info.sample_data.map((row, i) => (
                    <tr key={i}>
                      {Object.values(row).map((v, j) => (
                        <td key={j}>{v}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      )}

      {activeTab === 'metrics' && info && (
        <section className="section">
          <div className="section-header">
            <h2>Data Evaluation & Charts</h2>
            <span className="section-tag">Model Lab</span>
          </div>
          <div className="grid metrics">
            <div className="panel code-panel">
              <h3>Classification Report</h3>
              <pre>{info.eval_report}</pre>
            </div>
            <div className="panel media-panel">
              <div className="panel-head">
                <h3>Confusion Matrix</h3>
                <span className="panel-tag">Heatmap</span>
              </div>
              <img src={`${API_BASE_URL}/static/confusion_matrix.png`} alt="Confusion Matrix" />
            </div>
            <div className="panel media-panel">
              <div className="panel-head">
                <h3>Feature Importance</h3>
                <span className="panel-tag">Ranking</span>
              </div>
              <img src={`${API_BASE_URL}/static/feature_importance.png`} alt="Feature Importance" />
            </div>
            <div className="panel media-panel">
              <div className="panel-head">
                <h3>Decision Tree Diagram</h3>
                <span className="panel-tag">Structure</span>
              </div>
              <img src={`${API_BASE_URL}/static/decision_tree.png`} alt="Decision Tree Diagram" />
            </div>
            <div className="panel media-panel">
              <div className="panel-head">
                <h3>Anomaly Distribution</h3>
                <span className="panel-tag">Outliers</span>
              </div>
              <img src={`${API_BASE_URL}/static/anomaly_distribution.png`} alt="Anomaly Distribution" />
            </div>
          </div>
        </section>
      )}

      {activeTab === 'predict' && (
        <section className="section">
          <div className="section-header">
            <h2>Live Threat Predictor Workbench</h2>
            <span className="section-tag">Live</span>
          </div>
          <div className="grid predict">
            <form className="panel form-panel" onSubmit={handlePredictSubmit}>
              <div className="panel-head">
                <h3>Behavior Inputs</h3>
                <span className="panel-tag">Predict</span>
              </div>
              <div className="preset-row">
                <button type="button" className="preset-button" onClick={() => applyPreset('normal')}>
                  Normal preset
                </button>
                <button type="button" className="preset-button warning" onClick={() => applyPreset('threat')}>
                  Threat preset
                </button>
              </div>
              <label>
                Login Time
                <input name="login_time" value={predictData.login_time} onChange={handleChange} />
              </label>
              <label>
                USB Inserted (0/1)
                <input type="number" name="usb_inserted" value={predictData.usb_inserted} onChange={handleChange} />
              </label>
              <label>
                Failed Login Count
                <input type="number" name="failed_login_count" value={predictData.failed_login_count} onChange={handleChange} />
              </label>
              <label>
                Download Size (Bytes)
                <input type="number" name="download_size" value={predictData.download_size} onChange={handleChange} />
              </label>
              <label>
                Unusual PC (0/1)
                <input type="number" name="unusual_pc" value={predictData.unusual_pc} onChange={handleChange} />
              </label>
              <button type="submit" className="primary-button">Predict Threat</button>
            </form>

            <div className={`panel ${resultClass}`}>
              <div className="panel-head">
                <h3>Prediction Result</h3>
                <span className="panel-tag">Output</span>
              </div>
              {predictionResult ? (
                <div className="result-body">
                  <div>
                    <h4>Isolation Forest (Unsupervised)</h4>
                    <p>
                      Status: <strong>{predictionResult.is_anomaly ? 'ANOMALOUS (Rare Behavior)' : 'NORMAL'}</strong>
                    </p>
                  </div>
                  <div>
                    <h4>Decision Tree (Supervised)</h4>
                    <p>
                      Status: <strong>{predictionResult.is_threat ? 'THREAT SIGNATURE DETECTED' : 'CLEAN'}</strong>
                    </p>
                  </div>
                  <div className="result-message">{predictionResult.message}</div>
                </div>
              ) : (
                <div className="result-empty">
                  Awaiting telemetry. Send a prediction to open the signal feed.
                </div>
              )}
            </div>
          </div>
        </section>
      )}
    </div>
  );
}

export default App;
