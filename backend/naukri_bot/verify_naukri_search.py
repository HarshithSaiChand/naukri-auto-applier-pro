import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'naukri_bot'))

from modules.naukri_browser import init_driver
from modules.naukri_scraper import NaukriScraper
from config.naukri_search import keywords, location, experience
import time

def test_search():
    driver = init_driver(headless=False)
    scraper = NaukriScraper(driver)
    
    try:
        scraper.search_jobs(keywords, location, experience)
        time.sleep(5)
        
        job_cards = scraper.get_job_cards()
        print(f"Test Status: Found {len(job_cards)} job cards.")
        
        if len(job_cards) > 0:
            details = scraper.extract_job_details(job_cards[0])
            print(f"Sample Job Details: {details}")
            print("Search and Scraping Logic: PASSED")
        else:
            print("Search and Scraping Logic: FAILED (No jobs found)")
            
    except Exception as e:
        print(f"Test Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    test_search()
