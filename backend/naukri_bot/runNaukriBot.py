import sys
import os

# Ensure the naukri_bot package root is on sys.path regardless of CWD
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import time
import csv
import traceback
from datetime import datetime

try:
    from config.naukri_secrets import username, password, headless, browser_profile_path
    from config.naukri_search import keywords, location, experience, daily_apply_limit
except ImportError as e:
    print(f"[ERROR] Config files not found. Please save your configuration first: {e}")
    sys.exit(1)

from modules.naukri_browser import init_driver
from modules.naukri_scraper import NaukriScraper
from modules.naukri_applier import NaukriApplier


def main():
    print("=" * 60)
    print("  Naukri Auto Applier Bot  -  Starting up...")
    print("=" * 60)
    print(f"  Keywords : {keywords}")
    print(f"  Location : {location}")
    print(f"  Experience: {experience}")
    print(f"  Headless : {headless}")
    print(f"  Daily Limit: {daily_apply_limit}")
    print("=" * 60)

    driver = None
    try:
        driver = init_driver(headless=headless, profile_path=browser_profile_path)
    except Exception as e:
        print(f"\n[FATAL] Could not start Chrome browser:")
        traceback.print_exc()
        print("\n[HINT] Make sure Google Chrome is installed and up to date.")
        print("[HINT] Try unchecking 'Run Headless Mode' in Configuration.")
        sys.exit(1)

    scraper = NaukriScraper(driver)
    applier = NaukriApplier(driver)

    try:
        # Step 1: Login
        print("\n[STEP 1] Opening Naukri login page...")
        driver.get("https://www.naukri.com/nlogin/login")
        print("[INFO] Waiting 15 seconds for login. If using Chrome profile, login should be automatic.")
        time.sleep(15)

        # Quick check: are we logged in?
        current_url = driver.current_url
        if "login" in current_url.lower():
            print("[WARN] Still on login page. Attempting credential login...")
            try:
                from selenium.webdriver.common.by import By
                email_field = driver.find_element(By.CSS_SELECTOR, "input[placeholder*='mail'], input[type='email'], input#usernameField")
                email_field.clear()
                email_field.send_keys(username)
                time.sleep(1)

                pass_field = driver.find_element(By.CSS_SELECTOR, "input[type='password']")
                pass_field.clear()
                pass_field.send_keys(password)
                time.sleep(1)

                login_btn = driver.find_element(By.XPATH, "//button[contains(text(),'Login') or contains(text(),'login')]")
                login_btn.click()
                print("[INFO] Login submitted. Waiting 10 seconds...")
                time.sleep(10)
            except Exception as login_err:
                print(f"[WARN] Auto-login failed: {login_err}")
                print("[INFO] Continuing anyway - you may need to login manually in the opened browser.")

        # Step 2: Search Jobs
        print(f"\n[STEP 2] Searching for jobs: {keywords} in {location}...")
        scraper.search_jobs(keywords, location, experience)

        # Step 3: Iterate and Apply
        jobs_applied = 0
        job_cards = scraper.get_job_cards()
        print(f"\n[STEP 3] Found {len(job_cards)} jobs on this page.")

        if len(job_cards) == 0:
            print("[WARN] No job cards found. Naukri may have changed their HTML layout.")
            print("[INFO] Current URL:", driver.current_url)

        csv_path = os.path.join(SCRIPT_DIR, 'naukri_applied_jobs.csv')

        for i, card in enumerate(job_cards):
            if jobs_applied >= daily_apply_limit:
                print(f"\n[INFO] Daily limit of {daily_apply_limit} reached. Stopping.")
                break

            details = scraper.extract_job_details(card)
            if details:
                print(f"\n[{i+1}/{len(job_cards)}] Applying to: {details['title']} at {details['company']}")
                success = applier.apply(details['link'])

                if success:
                    jobs_applied += 1
                    # Log to CSV
                    with open(csv_path, 'a', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow([details['title'], details['company'], details['link'], datetime.now()])
                    print(f"   [OK] Applied successfully. Total: {jobs_applied}/{daily_apply_limit}")
                else:
                    print(f"   [SKIP] Could not apply to this job.")

                time.sleep(3)

        print(f"\n{'=' * 60}")
        print(f"  Bot finished. Total jobs applied: {jobs_applied}")
        print(f"{'=' * 60}")

    except Exception as e:
        print(f"\n[ERROR] Main loop error: {e}")
        traceback.print_exc()
    finally:
        if driver:
            driver.quit()
            print("[INFO] Browser closed.")


if __name__ == "__main__":
    main()
