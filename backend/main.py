import os
import subprocess
import threading
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Auto Job Applier LinkedIn")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ApplierConfig(BaseModel):
    linkedin_username: str
    linkedin_password: str
    job_titles: list[str]
    locations: list[str]
    openai_api_key: str

BOT_ENGINE_PATH = os.path.join(os.path.dirname(__file__), "bot_engine")
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "bot_log.txt")

def update_configs(config: ApplierConfig):
    # Update secrets.py
    secrets_path = os.path.join(BOT_ENGINE_PATH, "config", "secrets.py")
    if os.path.exists(secrets_path):
        with open(secrets_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        with open(secrets_path, "w", encoding="utf-8") as f:
            for line in lines:
                if line.startswith("username ="):
                    f.write(f'username = "{config.linkedin_username}"\n')
                elif line.startswith("password ="):
                    f.write(f'password = "{config.linkedin_password}"\n')
                elif line.startswith("ai_api_key ="):
                    f.write(f'ai_api_key = "{config.openai_api_key}"\n')
                elif line.startswith("use_AI ="):
                    # Enable AI if key is provided
                    val = "True" if config.openai_api_key else "False"
                    f.write(f'use_AI = {val}\n')
                else:
                    f.write(line)
                    
    # Update search.py
    search_path = os.path.join(BOT_ENGINE_PATH, "config", "search.py")
    if os.path.exists(search_path):
        with open(search_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        with open(search_path, "w", encoding="utf-8") as f:
            for line in lines:
                if line.startswith("job_titles ="):
                    f.write(f'job_titles = {config.job_titles}\n')
                elif line.startswith("location ="):
                    f.write(f'location = {config.locations}\n')
                elif line.startswith("search_location ="):
                    loc = config.locations[0] if config.locations else ""
                    f.write(f'search_location = "{loc}"\n')
                else:
                    f.write(line)

def run_bot_subprocess():
    with open(LOG_FILE_PATH, "w", encoding="utf-8") as log_file:
        log_file.write("[INFO] Starting LinkedIn Auto Applier Bot...\n")
        
        try:
            # Run the python bot script in the bot_engine directory
            process = subprocess.Popen(
                ["python", "runAiBot.py"],
                cwd=BOT_ENGINE_PATH,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            # Read line by line and stream to log file
            for line in process.stdout:
                log_file.write(line)
                log_file.flush()
                
            process.wait()
            log_file.write(f"\n[INFO] Bot finished with return code {process.returncode}\n")
        except Exception as e:
            log_file.write(f"\n[ERROR] Failed to run bot: {str(e)}\n")

@app.get("/")
def read_root():
    return {"status": "Backend is running smoothly."}

@app.get("/api/logs")
def get_logs():
    if not os.path.exists(LOG_FILE_PATH):
        return {"logs": "No logs available yet."}
    with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
        return {"logs": f.read()}

@app.post("/api/start-bot")
def start_bot(config: ApplierConfig, background_tasks: BackgroundTasks):
    try:
        # 1. Update the local python config files with the new payload
        update_configs(config)
        
        # 2. Launch the bot in a background task so it doesn't block FastAPI
        background_tasks.add_task(run_bot_subprocess)
        
        return {"status": "Bot successfully started in the background", "jobs_targeted": config.job_titles}
    except Exception as e:
        return {"status": f"Error starting bot: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
