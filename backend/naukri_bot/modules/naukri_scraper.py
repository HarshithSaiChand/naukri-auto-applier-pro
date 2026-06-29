import time
import urllib.parse
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException


class NaukriScraper:
    def __init__(self, driver):
        self.driver = driver

    def search_jobs(self, keywords, location, experience, freshness="1", job_type=""):
        '''
        Navigates to a Naukri search URL built from the supplied filters.
        `keywords` is a list — each keyword spawns its own search page; this
        method navigates to the first one and returns the URL.
        '''
        if isinstance(keywords, str):
            keywords = [keywords]

        query = keywords[0].strip().lower().replace(" ", "-")
        loc = location.strip().lower().replace(" ", "-")

        # Build the search URL with query params for tighter filtering
        base = f"https://www.naukri.com/{query}-jobs-in-{loc}"
        params = {"experience": experience}
        if freshness:
            params["jobAge"] = freshness
        if job_type:
            params["jobType"] = job_type.lower()

        url = f"{base}?{urllib.parse.urlencode(params)}"
        print(f"[SCRAPER] Navigating to: {url}")
        self.driver.get(url)
        time.sleep(5)
        return url

    def get_job_cards(self):
        '''
        Returns all visible job-card wrapper elements on the current page.
        Tries multiple selectors to cope with Naukri DOM changes.
        '''
        selectors = [
            (By.CSS_SELECTOR, "div.srp-jobtuple-wrapper"),
            (By.CSS_SELECTOR, "article.jobTuple"),
            (By.CSS_SELECTOR, "div.cust-job-tuple"),
            (By.CSS_SELECTOR, "div.list"),        # fallback
        ]
        for by, sel in selectors:
            cards = self.driver.find_elements(by, sel)
            if cards:
                print(f"[SCRAPER] Found {len(cards)} job cards with selector '{sel}'")
                return cards

        print("[SCRAPER] No job cards detected with any known selector.")
        return []

    def extract_job_details(self, card):
        '''
        Pulls title, link, company, location, and experience from a card element.
        Returns a dict or None if the card is stale / malformed.
        '''
        try:
            # Title + link
            title_selectors = ["a.title", "a.title.ellipsis", "a.cust-job-title"]
            title_ele = None
            for sel in title_selectors:
                try:
                    title_ele = card.find_element(By.CSS_SELECTOR, sel)
                    break
                except NoSuchElementException:
                    continue

            if not title_ele:
                return None

            title = title_ele.text.strip()
            link = title_ele.get_attribute("href") or ""

            # Company
            company = ""
            for sel in ["a.comp-name", "span.comp-name", "a.subTitle"]:
                try:
                    company = card.find_element(By.CSS_SELECTOR, sel).text.strip()
                    break
                except NoSuchElementException:
                    continue
            if not company:
                company = "Verified Employer"

            # Location (optional)
            loc = ""
            for sel in ["span.loc", "span.locWdth", "li.location"]:
                try:
                    loc = card.find_element(By.CSS_SELECTOR, sel).text.strip()
                    break
                except NoSuchElementException:
                    continue

            # Experience (optional)
            exp = ""
            for sel in ["span.exp", "span.expwdth", "li.experience"]:
                try:
                    exp = card.find_element(By.CSS_SELECTOR, sel).text.strip()
                    break
                except NoSuchElementException:
                    continue

            return {
                "title": title,
                "link": link,
                "company": company,
                "location": loc,
                "experience": exp,
            }
        except (NoSuchElementException, StaleElementReferenceException) as e:
            print(f"[SCRAPER] Error extracting card: {e}")
            return None

    def get_total_pages(self):
        '''Returns the number of pagination pages visible on the current search.'''
        try:
            pages = self.driver.find_elements(By.CSS_SELECTOR, "div.srp-pager a")
            if pages:
                return len(pages)
        except Exception:
            pass
        return 1

    def go_to_page(self, page_num):
        '''Clicks the pagination link for the given page number.'''
        try:
            pager = self.driver.find_element(
                By.CSS_SELECTOR, f"div.srp-pager a[data-page='{page_num}']"
            )
            pager.click()
            time.sleep(4)
            return True
        except NoSuchElementException:
            print(f"[SCRAPER] Pagination link for page {page_num} not found.")
            return False
