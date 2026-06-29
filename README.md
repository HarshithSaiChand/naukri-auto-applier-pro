# High-End Naukri Auto Job Applier 🚀

A full-stack, automated job application bot built specifically for Naukri.com. The project uses a **FastAPI** backend orchestrating a Selenium WebDriver, connected to a premium **React (Vite)** frontend featuring dark glassmorphism aesthetics.

---

## 1. Tutorials (Getting Started)

### Prerequisites
- Node.js (v18+)
- Python 3.10+
- Google Chrome browser installed
- A valid Naukri.com account

### Installation
1. **Clone & Setup Backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
2. **Setup Frontend**
   ```bash
   cd frontend
   npm install
   ```

### Running the Applier
1. Start the FastAPI backend:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```
2. Start the React frontend in another terminal:
   ```bash
   cd frontend
   npm run dev
   ```
3. Open your browser to the local Vite URL (typically `http://localhost:5173`).
4. Enter your Naukri credentials, set your target job location (e.g., `Bangalore`), and hit **Start Auto Apply**.

---

## 2. How-To Guides

### How to use Chrome Profile Sharing (Recommended)
Instead of typing your password into the UI, you can share your existing Chrome profile where you are already logged into Naukri.
1. Locate your Chrome User Data directory (e.g., `%LOCALAPPDATA%\Google\Chrome\User Data`).
2. Point the Selenium driver to this directory in `backend/naukri_bot/modules/naukri_scraper.py`.
3. The bot will automatically bypass the login phase and proceed directly to searching and applying.

### How to customize job search keywords
Currently, the UI allows setting the `Location`. To add specific skills (e.g., `React`, `Python`):
- Open the UI.
- (Future Feature): Add a "Keywords" field.
- For now, edit the payload sent in `frontend/src/App.jsx` to include `keywords: "React Developer"`.

---

## 3. Reference

### API Endpoints
- `GET /api/config`
  - Returns the current bot configuration (status, location, username).
- `POST /api/start-bot`
  - Body: `{ username, password, location }`
  - Action: Writes config, spawns a new Selenium sub-process.
- `POST /api/stop-bot`
  - Action: Terminates the running bot sub-process.

### Architecture Map
```
high-end-auto-applier/
├── backend/
│   ├── main.py                # FastAPI Orchestrator
│   └── naukri_bot/            # Core Bot Logic
│       ├── config/            # Generated configs
│       └── modules/           # Scraper & Applier Selenium scripts
└── frontend/
    ├── src/
    │   ├── App.jsx            # React Dashboard UI
    │   └── index.css          # Glassmorphism Styles
```

---

## 4. Explanation

### Why separate FastAPI and Selenium?
Selenium is a blocking, synchronous tool. If run directly inside the FastAPI thread, it would block all incoming HTTP requests (like fetching the current status or sending a stop signal). By using `subprocess.Popen`, FastAPI acts as an asynchronous orchestrator, allowing the frontend to poll for live updates while the bot does the heavy lifting in a completely separate OS process.

### Anti-Detection Strategies
Naukri uses basic bot detection. To circumvent this, the bot employs:
- **Human-like Delays:** Randomized `time.sleep()` intervals between clicks.
- **Scroll Simulation:** The scraper scrolls down the page before interacting with the next job card.
- **Dynamic Selectors:** Fallback XPath selectors are used if the primary ID/Class selectors fail due to A/B testing on Naukri's end.
