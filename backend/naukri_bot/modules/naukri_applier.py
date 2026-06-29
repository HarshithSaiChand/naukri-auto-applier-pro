import time
import random
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class NaukriApplier:
    def __init__(self, driver, click_gap=2):
        self.driver = driver
        self.click_gap = click_gap

    # ------------------------------------------------------------------ #
    #  Public entry point                                                 #
    # ------------------------------------------------------------------ #
    def apply(self, job_link):
        '''
        Opens the job page in a new tab, tries to click the Apply button,
        handles any follow-up modals or multi-step forms, then closes the tab.
        '''
        original_window = self.driver.current_window_handle

        # Open in new tab
        self.driver.execute_script(f"window.open('{job_link}', '_blank');")
        self.driver.switch_to.window(self.driver.window_handles[-1])
        self._random_wait(2, 4)

        try:
            self._dismiss_overlays()
            apply_btn = self._find_apply_button()

            if apply_btn is None:
                print(f"[APPLIER] Apply button not found: {job_link}")
                return False

            btn_text = apply_btn.text.strip()
            if "company site" in btn_text.lower():
                print(f"[APPLIER] External redirect detected, skipping: {job_link}")
                return False

            # Scroll into view and click
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block:'center'});", apply_btn
            )
            self._random_wait(0.3, 0.6)

            try:
                apply_btn.click()
            except ElementClickInterceptedException:
                self.driver.execute_script("arguments[0].click();", apply_btn)

            print(f"[APPLIER] Clicked Apply for: {job_link}")
            self._random_wait(1.5, 3)

            # Handle post-click: chatbot questionnaire, multi-step form, etc.
            self._handle_post_apply_flow()
            return True

        except Exception as e:
            print(f"[APPLIER] Error applying to {job_link}: {e}")
            return False
        finally:
            self.driver.close()
            self.driver.switch_to.window(original_window)

    # ------------------------------------------------------------------ #
    #  Private helpers                                                    #
    # ------------------------------------------------------------------ #
    def _find_apply_button(self):
        '''Tries a cascade of selectors to locate the Apply button.'''
        selectors = [
            (By.ID, "apply-button"),
            (By.CSS_SELECTOR, "button.apply-button"),
            (By.CSS_SELECTOR, "button.apply-btn"),
            (By.XPATH, "//button[contains(@class,'apply')]"),
            (By.XPATH, "//button[contains(text(), 'Apply')]"),
            (By.XPATH, "//a[contains(text(), 'Apply')]"),
            (By.XPATH, "//button[contains(text(), 'Apply on company site')]"),
        ]
        for by, val in selectors:
            try:
                btn = self.driver.find_element(by, val)
                if btn.is_displayed() and btn.is_enabled():
                    return btn
            except NoSuchElementException:
                continue
        return None

    def _dismiss_overlays(self):
        '''Clicks away common popups / promotional modals that cover the page.'''
        overlay_close_selectors = [
            "button.close",
            "button.crossIcon",
            "span.crossIcon",
            "div.chatbot_closeBtn",
            "div.styles_LBclosebtn__2DRXC",
        ]
        for sel in overlay_close_selectors:
            try:
                el = self.driver.find_element(By.CSS_SELECTOR, sel)
                if el.is_displayed():
                    el.click()
                    time.sleep(0.5)
            except (NoSuchElementException, StaleElementReferenceException):
                continue

    def _handle_post_apply_flow(self):
        '''
        After the initial Apply click Naukri sometimes shows a chatbot-style
        questionnaire or multi-step form. Walk through it:
        1. Fill text inputs with sensible defaults.
        2. Select first option on radio / dropdowns.
        3. Click Next / Submit buttons until the flow ends.
        '''
        max_steps = 6
        for step in range(max_steps):
            self._random_wait(1, 2)

            # Check for success / confirmation messages
            try:
                success = self.driver.find_element(
                    By.XPATH,
                    "//*[contains(text(), 'successfully') or contains(text(), 'Applied') or contains(text(), 'Thank you')]",
                )
                if success.is_displayed():
                    print("[APPLIER] Application submitted successfully.")
                    return
            except NoSuchElementException:
                pass

            # Try to fill any visible text inputs
            self._fill_text_inputs()

            # Try to select first radio / dropdown where needed
            self._select_defaults()

            # Click Next / Submit / Continue buttons
            next_btn = self._find_next_button()
            if next_btn:
                try:
                    self.driver.execute_script(
                        "arguments[0].scrollIntoView({block:'center'});", next_btn
                    )
                    next_btn.click()
                    print(f"[APPLIER]   Step {step+1}: clicked '{next_btn.text.strip()}'")
                except (ElementClickInterceptedException, StaleElementReferenceException):
                    try:
                        self.driver.execute_script("arguments[0].click();", next_btn)
                    except Exception:
                        pass
            else:
                # Nothing left to click, probably done
                break

    def _fill_text_inputs(self):
        '''Fills empty text / number inputs with sensible placeholder values.'''
        try:
            inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='number'], textarea")
            for inp in inputs:
                if not inp.is_displayed():
                    continue
                val = inp.get_attribute("value") or ""
                if val.strip():
                    continue
                placeholder = (inp.get_attribute("placeholder") or "").lower()
                label_text = self._get_label_for(inp).lower()
                context = placeholder + " " + label_text

                answer = self._guess_answer(context)
                if answer:
                    inp.clear()
                    inp.send_keys(answer)
        except Exception:
            pass

    def _guess_answer(self, context):
        '''Returns a sensible default answer based on keywords in the label / placeholder.'''
        if any(w in context for w in ["experience", "years", "year"]):
            return "0"
        if any(w in context for w in ["notice", "period"]):
            return "15"
        if any(w in context for w in ["ctc", "salary", "compensation", "lpa"]):
            return "3"
        if any(w in context for w in ["location", "city"]):
            return "Bangalore"
        if any(w in context for w in ["name"]):
            return ""  # skip name fields — usually pre-filled
        return ""

    def _get_label_for(self, element):
        '''Attempts to find the associated <label> text for an input.'''
        try:
            eid = element.get_attribute("id")
            if eid:
                label = self.driver.find_element(By.CSS_SELECTOR, f"label[for='{eid}']")
                return label.text
        except NoSuchElementException:
            pass
        try:
            parent = element.find_element(By.XPATH, "./..")
            return parent.text
        except Exception:
            return ""

    def _select_defaults(self):
        '''Clicks the first visible radio button or selects the first dropdown option.'''
        # Radios
        try:
            radios = self.driver.find_elements(By.CSS_SELECTOR, "input[type='radio']")
            checked_groups = set()
            for r in radios:
                name = r.get_attribute("name") or ""
                if name in checked_groups:
                    continue
                if r.is_displayed() and not r.is_selected():
                    try:
                        r.click()
                        checked_groups.add(name)
                    except Exception:
                        pass
        except Exception:
            pass

        # Select dropdowns — pick first non-blank option
        try:
            selects = self.driver.find_elements(By.TAG_NAME, "select")
            for sel in selects:
                if not sel.is_displayed():
                    continue
                from selenium.webdriver.support.ui import Select
                s = Select(sel)
                if len(s.options) > 1:
                    s.select_by_index(1)
        except Exception:
            pass

    def _find_next_button(self):
        '''Locates the Next / Submit / Continue button in the apply flow.'''
        labels = ["Submit", "Next", "Continue", "Apply", "Proceed", "Save"]
        for label in labels:
            try:
                btn = self.driver.find_element(
                    By.XPATH,
                    f"//button[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'{label.lower()}')]",
                )
                if btn.is_displayed() and btn.is_enabled():
                    return btn
            except NoSuchElementException:
                continue
        return None

    def _random_wait(self, lo, hi):
        '''Sleeps for a random interval to mimic human behaviour.'''
        time.sleep(random.uniform(lo, hi))
