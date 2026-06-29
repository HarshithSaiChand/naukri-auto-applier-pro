import os
import subprocess
import threading
import csv
from datetime import datetime
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Naukri Auto Job Applier API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ApplierConfig(BaseModel):
    username: str
    password: str
    keywords: list[str]
    location: str
    experience: str
    freshness: str = "1"
    job_type: str = "Permanent"
    daily_apply_limit: int = 50
    click_gap: int = 2
    headless: bool = False

BOT_ENGINE_PATH = os.path.join(os.path.dirname(__file__), "naukri_bot")
LOG_FILE_PATH = os.path.join(BOT_ENGINE_PATH, "logs", "bot_log.txt")
CSV_FILE_PATH = os.path.join(BOT_ENGINE_PATH, "naukri_applied_jobs.csv")

# Global process tracker
bot_process = None
bot_lock = threading.Lock()

def update_configs(config: ApplierConfig):
    # Ensure config and logs dirs exist
    os.makedirs(os.path.join(BOT_ENGINE_PATH, "config"), exist_ok=True)
    os.makedirs(os.path.join(BOT_ENGINE_PATH, "logs"), exist_ok=True)

    # 1. Update naukri_secrets.py
    secrets_path = os.path.join(BOT_ENGINE_PATH, "config", "naukri_secrets.py")
    with open(secrets_path, "w", encoding="utf-8") as f:
        f.write(f'# Naukri.com Credentials\n')
        f.write(f'username = "{config.username}"\n')
        f.write(f'password = "{config.password}"\n\n')
        f.write(f'# AI Configuration (Optional)\n')
        f.write(f'use_AI = False\n')
        f.write(f'ai_provider = "openai"\n')
        f.write(f'ai_api_key = "sk-..."\n\n')
        f.write(f'# Browser Settings\n')
        f.write(f'headless = {"True" if config.headless else "False"}\n')
        f.write(f'browser_profile_path = ""\n')

    # 2. Update naukri_search.py
    search_path = os.path.join(BOT_ENGINE_PATH, "config", "naukri_search.py")
    with open(search_path, "w", encoding="utf-8") as f:
        f.write(f'# Job Search Parameters\n')
        f.write(f'keywords = {config.keywords}\n')
        f.write(f'location = "{config.location}"\n')
        f.write(f'experience = "{config.experience}"\n\n')
        f.write(f'# Filter Settings\n')
        f.write(f'freshness = "{config.freshness}"\n')
        f.write(f'job_type = "{config.job_type}"\n\n')
        f.write(f'# Application Limits\n')
        f.write(f'daily_apply_limit = {config.daily_apply_limit}\n')
        f.write(f'click_gap = {config.click_gap}\n')

def run_bot_subprocess():
    global bot_process
    os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)
    
    with open(LOG_FILE_PATH, "w", encoding="utf-8") as log_file:
        log_file.write("[INFO] Starting Naukri Auto Applier Bot...\n")
        log_file.flush()
        
        try:
            import sys
            python_exe = sys.executable  # Use the exact same Python interpreter

            # On Windows, CREATE_NEW_PROCESS_GROUP prevents parent signals
            # from killing ChromeDriver prematurely
            creation_flags = 0
            if os.name == 'nt':
                creation_flags = subprocess.CREATE_NEW_PROCESS_GROUP

            with bot_lock:
                bot_process = subprocess.Popen(
                    [python_exe, "runNaukriBot.py"],
                    cwd=BOT_ENGINE_PATH,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    creationflags=creation_flags,
                    env={**os.environ}  # inherit full environment
                )
            
            # Read stdout line by line and stream to logs file
            for line in bot_process.stdout:
                log_file.write(line)
                log_file.flush()
                
            bot_process.wait()
            log_file.write(f"\n[INFO] Bot completed execution. Return code: {bot_process.returncode}\n")
        except Exception as e:
            log_file.write(f"\n[ERROR] Failed during execution: {str(e)}\n")
            import traceback
            log_file.write(traceback.format_exc())
        finally:
            with bot_lock:
                bot_process = None


@app.get("/")
def read_root():
    # Return status info
    status = "running" if bot_process is not None else "idle"
    return {"status": "Backend running successfully.", "bot_status": status}

@app.get("/api/config")
def get_config():
    secrets_path = os.path.join(BOT_ENGINE_PATH, "config", "naukri_secrets.py")
    search_path = os.path.join(BOT_ENGINE_PATH, "config", "naukri_search.py")
    
    # Load defaults
    conf = {
        "username": "",
        "password": "",
        "keywords": ["Software Engineer"],
        "location": "Bangalore",
        "experience": "0",
        "freshness": "1",
        "job_type": "Permanent",
        "daily_apply_limit": 50,
        "click_gap": 2,
        "headless": False
    }

    try:
        if os.path.exists(secrets_path):
            local_vars = {}
            with open(secrets_path, "r", encoding="utf-8") as f:
                exec(f.read(), {}, local_vars)
            conf["username"] = local_vars.get("username", "")
            conf["password"] = local_vars.get("password", "")
            conf["headless"] = local_vars.get("headless", False)

        if os.path.exists(search_path):
            local_vars = {}
            with open(search_path, "r", encoding="utf-8") as f:
                exec(f.read(), {}, local_vars)
            conf["keywords"] = local_vars.get("keywords", ["Software Engineer"])
            conf["location"] = local_vars.get("location", "Bangalore")
            conf["experience"] = local_vars.get("experience", "0")
            conf["freshness"] = local_vars.get("freshness", "1")
            conf["job_type"] = local_vars.get("job_type", "Permanent")
            conf["daily_apply_limit"] = local_vars.get("daily_apply_limit", 50)
            conf["click_gap"] = local_vars.get("click_gap", 2)
    except Exception as e:
        # Ignore exec failures, return default
        pass

    return conf

@app.post("/api/config")
def save_config(config: ApplierConfig):
    try:
        update_configs(config)
        return {"status": "success", "message": "Configuration saved successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save configuration: {str(e)}")

@app.post("/api/start-bot")
def start_bot(config: ApplierConfig, background_tasks: BackgroundTasks):
    global bot_process
    if bot_process is not None:
        return {"status": "error", "message": "Bot is already running."}
        
    try:
        # Save configurations first
        update_configs(config)
        
        # Start bot as background thread
        background_tasks.add_task(run_bot_subprocess)
        return {"status": "success", "message": "Naukri bot successfully started in the background."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start bot: {str(e)}")

@app.post("/api/stop-bot")
def stop_bot():
    global bot_process
    with bot_lock:
        if bot_process is None:
            return {"status": "error", "message": "Bot is not running."}
        try:
            bot_process.terminate()
            bot_process.wait(timeout=5)
            bot_process = None
            # Append manual stop line to log
            if os.path.exists(LOG_FILE_PATH):
                with open(LOG_FILE_PATH, "a", encoding="utf-8") as log_file:
                    log_file.write("\n[INFO] Bot manually stopped by user.\n")
            return {"status": "success", "message": "Bot stopped successfully."}
        except subprocess.TimeoutExpired:
            bot_process.kill()
            bot_process = None
            return {"status": "success", "message": "Bot force killed."}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to stop bot: {str(e)}")

@app.get("/api/logs")
def get_logs():
    if not os.path.exists(LOG_FILE_PATH):
        return {"logs": "[INFO] No log entries yet. Start the applier to view activity.\n"}
    try:
        with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
            # Read last 300 lines for efficiency
            lines = f.readlines()
            last_lines = lines[-300:] if len(lines) > 300 else lines
            return {"logs": "".join(last_lines)}
    except Exception as e:
        return {"logs": f"[ERROR] Failed to read logs: {str(e)}"}

@app.get("/api/stats")
def get_stats():
    total_applied = 0
    jobs_list = []
    by_day = {}

    if os.path.exists(CSV_FILE_PATH):
        try:
            with open(CSV_FILE_PATH, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                for row in reader:
                    if not row or len(row) < 3:
                        continue
                    
                    title = row[0] or "Naukri Application"
                    company = row[1] or "Verified Employer"
                    link = row[2]
                    timestamp_str = row[3] if len(row) > 3 else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    total_applied += 1
                    
                    # Parse timestamp
                    try:
                        dt = datetime.strptime(timestamp_str.split(".")[0], "%Y-%m-%d %H:%M:%S")
                        date_str = dt.strftime("%Y-%m-%d")
                        time_str = dt.strftime("%H:%M:%S")
                    except Exception:
                        date_str = timestamp_str.split()[0] if " " in timestamp_str else datetime.now().strftime("%Y-%m-%d")
                        time_str = timestamp_str.split()[1] if " " in timestamp_str else datetime.now().strftime("%H:%M:%S")
                    
                    by_day[date_str] = by_day.get(date_str, 0) + 1
                    
                    jobs_list.append({
                        "title": title,
                        "company": company,
                        "link": link,
                        "date": date_str,
                        "time": time_str
                    })
        except Exception as e:
            # Return fallback in case of parsing errors
            pass

    # Reverse to show newest applications first
    jobs_list.reverse()
    
    # Sort and format by_day chart data
    chart_data = [{"date": k, "count": by_day[k]} for k in sorted(by_day.keys())]

    # Status tracking
    status = "running" if bot_process is not None else "idle"
    if bot_process is not None:
        # Check if log shows pause/captcha
        if os.path.exists(LOG_FILE_PATH):
            with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
                content = f.read()
                if "[CAPTCHA]" in content or "waiting for manual captcha" in content.lower():
                    status = "paused_captcha"

    return {
        "status": status,
        "total_applied": total_applied,
        "recent_jobs": jobs_list[:30],
        "chart_data": chart_data[-10:]  # Last 10 days
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
