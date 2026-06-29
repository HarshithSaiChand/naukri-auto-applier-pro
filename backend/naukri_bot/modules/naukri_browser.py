import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def init_driver(headless=False, profile_path=None):
    chrome_options = Options()

    # Modern headless syntax for Chrome 109+
    if headless:
        chrome_options.add_argument("--headless=new")

    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    if profile_path and os.path.exists(profile_path):
        chrome_options.add_argument(f"user-data-dir={profile_path}")

    print("[INFO] Starting Chrome Browser... (first run may take 1-2 min to download ChromeDriver)")
    print(f"[INFO] Headless mode: {headless}")

    # Selenium 4.6+ has built-in Selenium Manager — no webdriver-manager needed
    driver = webdriver.Chrome(options=chrome_options)

    # Anti-bot detection bypass
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    print("[INFO] Chrome Browser started successfully!")
    return driver


def wait_for_element(driver, locator, timeout=10):
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located(locator))
