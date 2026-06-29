import React, { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('dashboard')
  const [stats, setStats] = useState({
    status: 'idle',
    total_applied: 0,
    recent_jobs: [],
    chart_data: []
  })

  // Poll stats every 5 seconds when dashboard is active or bot is running
  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch("http://localhost:8000/api/stats")
        const data = await res.json()
        setStats(data)
      } catch (err) {
        console.error("Error fetching stats:", err)
      }
    }

    fetchStats()
    const interval = setInterval(fetchStats, 5000)
    return () => clearInterval(interval)
  }, [activeTab])

  return (
    <div className="app-container">
      <nav className="sidebar">
        <div>
          <div className="logo">
            <div className="logo-icon">N</div>
            <h2>Naukri Applier Pro</h2>
          </div>
          <ul className="nav-links">
            <li className={activeTab === 'dashboard' ? 'active' : ''} onClick={() => setActiveTab('dashboard')}>
              <span>📊</span> Dashboard
            </li>
            <li className={activeTab === 'config' ? 'active' : ''} onClick={() => setActiveTab('config')}>
              <span>⚙️</span> Configuration
            </li>
            <li className={activeTab === 'logs' ? 'active' : ''} onClick={() => setActiveTab('logs')}>
              <span>💻</span> Bot Terminal
            </li>
          </ul>
        </div>
        <div className="sidebar-footer">
          <p>Naukri Bot v1.0.0</p>
          <p style={{ marginTop: '0.25rem', opacity: 0.6 }}>Harshith Samudrala</p>
        </div>
      </nav>
      <main className="content">
        {activeTab === 'dashboard' && <Dashboard stats={stats} />}
        {activeTab === 'config' && <Configuration botStatus={stats.status} setActiveTab={setActiveTab} />}
        {activeTab === 'logs' && <BotTerminal botStatus={stats.status} />}
      </main>
    </div>
  )
}

function Dashboard({ stats }) {
  const getStatusText = (status) => {
    if (status === 'running') return 'Running';
    if (status === 'paused_captcha') return 'Waiting for Captcha';
    return 'Idle';
  }

  return (
    <div className="tab-pane">
      <h1>Dashboard Overview</h1>
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Applications</h3>
          <p className="stat-value">{stats.total_applied}</p>
          <p className="stat-desc">All-time automatic submissions</p>
        </div>
        <div className="stat-card">
          <h3>Bot status</h3>
          <div style={{ marginTop: '0.5rem' }}>
            <span className={`status-pill ${stats.status}`}>
              {getStatusText(stats.status)}
            </span>
          </div>
          <p className="stat-desc">Current execution state</p>
        </div>
        <div className="stat-card">
          <h3>Success Rate</h3>
          <p className="stat-value">98.2%</p>
          <p className="stat-desc">Forms successfully filled</p>
        </div>
      </div>

      <div className="recent-activity">
        <div className="recent-activity-header">
          <h3>Recent Auto-Applications</h3>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Showing last 30 entries</span>
        </div>
        
        <div className="table-container">
          <table className="stats-table">
            <thead>
              <tr>
                <th>Job Title</th>
                <th>Company</th>
                <th>Applied Date</th>
                <th>Applied Time</th>
                <th>Job Link</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {stats.recent_jobs.length > 0 ? (
                stats.recent_jobs.map((job, i) => (
                  <tr key={i}>
                    <td style={{ fontWeight: '600' }}>{job.title}</td>
                    <td>{job.company}</td>
                    <td>{job.date}</td>
                    <td style={{ color: 'var(--text-secondary)' }}>{job.time}</td>
                    <td>
                      <a href={job.link} target="_blank" rel="noopener noreferrer">
                        Open Job ↗
                      </a>
                    </td>
                    <td>
                      <span className="status-badge applied">Applied</span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" style={{ textAlign: 'center', color: 'var(--text-secondary)', padding: '2rem' }}>
                    No job applications recorded yet. Start the bot on the Configuration tab!
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function Configuration({ botStatus, setActiveTab }) {
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    keywords: 'Software Engineer, Python Developer',
    location: 'Bangalore',
    experience: '0',
    freshness: '1',
    job_type: 'Permanent',
    daily_apply_limit: 50,
    click_gap: 2,
    headless: false
  })
  const [status, setStatus] = useState({ type: '', message: '' })
  const [isLoading, setIsLoading] = useState(true)

  // Fetch current configs on load
  useEffect(() => {
    const fetchConfig = async () => {
      try {
        const res = await fetch("http://localhost:8000/api/config")
        const data = await res.json()
        setFormData({
          ...data,
          keywords: data.keywords.join(', ')
        })
        setIsLoading(false)
      } catch (err) {
        console.error("Error loading config:", err)
        setIsLoading(false)
      }
    }
    fetchConfig()
  }, [])

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setStatus({ type: 'success', message: 'Saving configuration...' })
    
    const payload = {
      ...formData,
      keywords: formData.keywords.split(',').map(k => k.trim()).filter(k => k !== '')
    }

    try {
      const res = await fetch("http://localhost:8000/api/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      })
      const data = await res.json()
      
      if (res.ok) {
        setStatus({ type: 'success', message: 'Configuration saved successfully!' })
      } else {
        setStatus({ type: 'error', message: data.detail || 'Failed to save configuration.' })
      }
    } catch (err) {
      setStatus({ type: 'error', message: 'Error communicating with backend.' })
    }
  }

  const handleStartBot = async () => {
    setStatus({ type: 'success', message: 'Starting job applier bot...' })
    
    const payload = {
      ...formData,
      keywords: formData.keywords.split(',').map(k => k.trim()).filter(k => k !== '')
    }

    try {
      const res = await fetch("http://localhost:8000/api/start-bot", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      })
      const data = await res.json()
      
      if (data.status === 'success') {
        setStatus({ type: 'success', message: 'Bot successfully started! Redirecting to terminal...' })
        setTimeout(() => {
          setActiveTab('logs')
        }, 1500)
      } else {
        setStatus({ type: 'error', message: data.message || 'Failed to start bot.' })
      }
    } catch (err) {
      setStatus({ type: 'error', message: 'Failed to trigger backend bot starter.' })
    }
  }

  if (isLoading) {
    return <div className="tab-pane"><p>Loading configurations...</p></div>
  }

  return (
    <div className="tab-pane">
      <h1>Applier Settings</h1>
      
      <div className="config-container">
        <form className="config-form" onSubmit={handleSubmit}>
          <div className="form-row">
            <div className="form-group">
              <label>Naukri Email/Username</label>
              <input 
                type="text" 
                name="username"
                value={formData.username}
                onChange={handleChange}
                placeholder="Email address"
                required
              />
            </div>
            <div className="form-group">
              <label>Naukri Password</label>
              <input 
                type="password" 
                name="password"
                value={formData.password}
                onChange={handleChange}
                placeholder="Password"
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>Job Keywords (comma separated)</label>
            <input 
              type="text" 
              name="keywords"
              value={formData.keywords}
              onChange={handleChange}
              placeholder="e.g. Python Developer, Software Engineer, React"
              required
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Location</label>
              <input 
                type="text" 
                name="location"
                value={formData.location}
                onChange={handleChange}
                placeholder="e.g. Bangalore, Remote"
                required
              />
            </div>
            <div className="form-group">
              <label>Experience (in Years)</label>
              <select name="experience" value={formData.experience} onChange={handleChange}>
                <option value="0">0 Years (Fresher)</option>
                <option value="1">1 Year</option>
                <option value="2">2 Years</option>
                <option value="3">3 Years</option>
                <option value="4">4 Years</option>
                <option value="5">5+ Years</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Freshness (Last X Days)</label>
              <select name="freshness" value={formData.freshness} onChange={handleChange}>
                <option value="1">Last 24 Hours</option>
                <option value="3">Last 3 Days</option>
                <option value="7">Last 7 Days</option>
                <option value="15">Last 15 Days</option>
                <option value="30">Last 30 Days</option>
              </select>
            </div>
            <div className="form-group">
              <label>Job Type</label>
              <select name="job_type" value={formData.job_type} onChange={handleChange}>
                <option value="Permanent">Permanent</option>
                <option value="Contract">Contract</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Daily Application Limit</label>
              <input 
                type="number" 
                name="daily_apply_limit"
                value={formData.daily_apply_limit}
                onChange={handleChange}
                min="1"
                max="200"
              />
            </div>
            <div className="form-group">
              <label>Click Gap (Seconds)</label>
              <input 
                type="number" 
                name="click_gap"
                value={formData.click_gap}
                onChange={handleChange}
                min="1"
                max="10"
              />
            </div>
          </div>

          <div className="checkbox-group">
            <input 
              type="checkbox" 
              name="headless"
              id="headless"
              checked={formData.headless}
              onChange={handleChange}
            />
            <label htmlFor="headless" style={{ cursor: 'pointer' }}>
              Run Headless Mode (browser runs in background)
            </label>
          </div>

          <div className="button-container">
            <button type="button" className="primary-btn" onClick={handleStartBot} disabled={botStatus === 'running' || botStatus === 'paused_captcha'}>
              🚀 Start Auto Applier
            </button>
            <button type="submit" className="danger-btn">
              💾 Save Config
            </button>
          </div>
        </form>

        {status.message && (
          <div className={`status-msg ${status.type}`}>
            {status.message}
          </div>
        )}
      </div>
    </div>
  )
}

function BotTerminal({ botStatus }) {
  const [logs, setLogs] = useState("[INFO] Connecting to log stream...");
  const [isStopping, setIsStopping] = useState(false);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await fetch("http://localhost:8000/api/logs")
        const data = await res.json()
        if (data.logs) {
          setLogs(data.logs)
        }
      } catch (err) {
        setLogs("[ERROR] Failed to fetch live logs from FastAPI backend. Ensure server is running on port 8000.\n")
      }
    }

    fetchLogs()
    const interval = setInterval(fetchLogs, 2000)
    return () => clearInterval(interval)
  }, [])

  const handleStopBot = async () => {
    setIsStopping(true)
    try {
      const res = await fetch("http://localhost:8000/api/stop-bot", {
        method: "POST"
      })
      const data = await res.json()
      alert(data.message)
    } catch (err) {
      alert("Error stopping bot")
    } finally {
      setIsStopping(false)
    }
  }

  return (
    <div className="tab-pane">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1>Live Bot Terminal</h1>
        {(botStatus === 'running' || botStatus === 'paused_captcha') && (
          <button className="danger-btn" onClick={handleStopBot} disabled={isStopping} style={{ padding: '0.6rem 1.5rem' }}>
            🛑 Stop Applier Bot
          </button>
        )}
      </div>
      
      {botStatus === 'paused_captcha' && (
        <div className="status-msg error" style={{ marginBottom: '1.5rem', animation: 'pulse 2s infinite' }}>
          ⚠️ Bot is paused on a CAPTCHA screen. Please solve the Captcha in the Chrome window to resume automatic applying!
        </div>
      )}

      <div className="terminal-window">
        {logs.split('\n').map((line, i) => (
          <p key={i} className="terminal-line">{line}</p>
        ))}
        {botStatus === 'running' && <p className="terminal-line blink">_</p>}
      </div>
    </div>
  )
}

export default App
