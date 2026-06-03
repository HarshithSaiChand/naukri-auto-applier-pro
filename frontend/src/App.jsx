import React, { useState } from 'react'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  return (
    <div className="app-container">
      <nav className="sidebar">
        <div className="logo">
          <h2>AutoApplier</h2>
        </div>
        <ul className="nav-links">
          <li className={activeTab === 'dashboard' ? 'active' : ''} onClick={() => setActiveTab('dashboard')}>Dashboard</li>
          <li className={activeTab === 'config' ? 'active' : ''} onClick={() => setActiveTab('config')}>Configuration</li>
          <li className={activeTab === 'logs' ? 'active' : ''} onClick={() => setActiveTab('logs')}>Bot Terminal</li>
        </ul>
      </nav>
      <main className="content">
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'config' && <Configuration />}
        {activeTab === 'logs' && <BotTerminal />}
      </main>
    </div>
  )
}

function Dashboard() {
  return (
    <div className="tab-pane">
      <h1>Dashboard</h1>
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Jobs Applied</h3>
          <p className="stat-value">124</p>
        </div>
        <div className="stat-card">
          <h3>Success Rate</h3>
          <p className="stat-value">92%</p>
        </div>
        <div className="stat-card">
          <h3>Interviews</h3>
          <p className="stat-value">3</p>
        </div>
      </div>
      <div className="recent-activity">
        <h3>Recent Activity</h3>
        <p>Applied: Frontend Developer at TechCorp - Just now</p>
        <p>Applied: React Engineer at StartUp Inc - 5 mins ago</p>
      </div>
    </div>
  )
}

function Configuration() {
  const [status, setStatus] = useState("")

  const handleStart = async (e) => {
    e.preventDefault();
    setStatus("Starting bot...")
    try {
      const res = await fetch("http://localhost:8000/api/start-bot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          linkedin_username: "user@example.com",
          linkedin_password: "password123",
          job_titles: ["Frontend Developer"],
          locations: ["Remote"],
          openai_api_key: "sk-xxxx"
        })
      });
      const data = await res.json();
      setStatus(data.status);
    } catch (err) {
      setStatus("Error starting bot");
    }
  }

  return (
    <div className="tab-pane">
      <h1>Configuration</h1>
      <form className="config-form" onSubmit={handleStart}>
        <div className="form-group">
          <label>LinkedIn Username</label>
          <input type="email" placeholder="Email" />
        </div>
        <div className="form-group">
          <label>LinkedIn Password</label>
          <input type="password" placeholder="Password" />
        </div>
        <div className="form-group">
          <label>Job Titles (comma separated)</label>
          <input type="text" placeholder="Frontend Developer, React Engineer" />
        </div>
        <div className="form-group">
          <label>OpenAI API Key</label>
          <input type="password" placeholder="sk-..." />
        </div>
        <button type="submit" className="primary-btn">Start Auto Applier</button>
      </form>
      {status && <p className="status-msg">{status}</p>}
    </div>
  )
}

function BotTerminal() {
  const [logs, setLogs] = useState("[INFO] Waiting for bot to start...");

  React.useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const res = await fetch("http://localhost:8000/api/logs");
        const data = await res.json();
        if (data.logs) {
          setLogs(data.logs);
        }
      } catch (err) {
        // Ignore fetch errors if backend is down
      }
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="tab-pane">
      <h1>Live Terminal</h1>
      <div className="terminal-window">
        {logs.split('\n').map((line, i) => (
          <p key={i} className="terminal-line">{line}</p>
        ))}
        <p className="terminal-line blink">_</p>
      </div>
    </div>
  )
}

export default App
