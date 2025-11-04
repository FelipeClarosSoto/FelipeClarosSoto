from playwright.sync_api import sync_playwright
import time

APPLIED_JOBS_FILE = "applied_jobs.txt"

class LinkedInBot:
    def __init__(self, config):
        self.config = config
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        self.applied_jobs = self._load_applied_jobs()

    def _load_applied_jobs(self):
        """Loads the set of already applied job URLs from a file."""
        try:
            with open(APPLIED_JOBS_FILE, 'r') as f:
                return set(line.strip() for line in f)
        except FileNotFoundError:
            return set()

    def _add_to_applied_jobs(self, job_url):
        """Adds a job URL to the applied jobs file and set."""
        self.applied_jobs.add(job_url)
        with open(APPLIED_JOBS_FILE, 'a') as f:
            f.write(job_url + '\n')

    def login(self):
        """Navigates to LinkedIn and logs the user in."""
        print("Navigating to LinkedIn login page...")
        self.page.goto("https://www.linkedin.com/login")

        print("Entering credentials...")
        self.page.fill('input#username', self.config.LINKEDIN_EMAIL)
        self.page.fill('input#password', self.config.LINKEDIN_PASSWORD)

        print("Clicking login button...")
        self.page.click('button[type="submit"]')

        # Wait for the main feed to appear to confirm login
        print("Waiting for login to complete...")
        self.page.wait_for_selector('div.feed-identity-module', timeout=60000)
        print("Login successful!")

    def search_jobs(self):
        """Navigates to the jobs page and performs a search."""
        keywords = self.config.KEYWORDS
        location = self.config.LOCATION
        print(f"Navigating to jobs page and searching for '{keywords}' in '{location}'...")

        # Construct the search URL
        search_url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}"
        self.page.goto(search_url)

        # Apply "Easy Apply" filter if enabled
        if self.config.EASY_APPLY_ONLY:
            print("Applying 'Easy Apply' filter...")
            self.page.click('button:has-text("Easy Apply")')
            # Wait for the filter to be applied and results to reload
            time.sleep(2) # Using a simple sleep for now, can be improved with smarter waits

        print("Job search complete.")

    def apply_to_jobs(self):
        """Finds all 'Easy Apply' jobs on the page and applies to them."""
        print("Starting application process...")

        # Get all job listings from the left panel
        job_listings = self.page.locator('.jobs-search-results__list-item').all()
        print(f"Found {len(job_listings)} job listings on the page.")

        for job in job_listings:
            job.click()
            time.sleep(2)

            # Get the unique job URL to use for logging
            try:
                job_link_element = self.page.locator('.jobs-search-results-list__list-item--active a.job-card-container__link').first
                job_url = job_link_element.get_attribute('href').split('?')[0]
            except Exception as e:
                print(f"Could not get job URL: {e}. Skipping.")
                continue

            if job_url in self.applied_jobs:
                print(f"Already applied to {job_url}. Skipping.")
                continue

            easy_apply_button = self.page.locator('button.jobs-apply-button:has-text("Easy Apply")').first

            if easy_apply_button.is_visible():
                print(f"Applying to job: {job_url}")
                easy_apply_button.click()

                # Wait for the application modal to appear
                self.page.wait_for_selector('div.jobs-easy-apply-modal')

                self._fill_application_form(job_url)

                # Close the modal to move to the next job
                close_button = self.page.locator('button[aria-label="Dismiss"]').first
                if close_button.is_visible():
                    close_button.click()
                time.sleep(1)
            else:
                print("This is not an 'Easy Apply' job. Skipping.")

    def _fill_application_form(self, job_url):
        """Fills out the application form within the modal."""
        print("Filling out the application form...")

        # --- Resume Upload ---
        # Note: LinkedIn's behavior for resume uploads can vary.
        # This selector targets a common scenario where you choose a previously uploaded resume.
        # If it's the first time, you might need to handle a file input differently.
        resume_input = self.page.locator('input[type="file"]')
        if resume_input.is_visible():
            print("Uploading resume...")
            resume_input.set_input_files(self.config.RESUME_PATH)
            time.sleep(1) # Wait for upload to process

        # --- Phone Number ---
        phone_input = self.page.locator('input[id*="phoneNumber"]')
        if phone_input.is_visible() and not phone_input.input_value():
            print("Entering phone number...")
            phone_input.fill(self.config.PHONE_NUMBER)

        # --- Handle "Next" and "Submit" buttons ---
        # The flow can be multi-step. We'll click "Next" until we see a "Submit" button.
        while True:
            next_button = self.page.locator('button:has-text("Next")').first
            submit_button = self.page.locator('button:has-text("Submit application")').first

            if submit_button.is_visible():
                print("Submitting application...")
                # UNCOMMENT THE LINE BELOW TO ACTUALLY SUBMIT
                # submit_button.click()
                print("Dry Run: Application would be submitted here.")
                self._add_to_applied_jobs(job_url) # Log after successful submission
                break
            elif next_button.is_visible():
                print("Clicking 'Next'...")
                next_button.click()
                time.sleep(2) # Wait for next step to load
            else:
                # This could be a question page that needs a custom answer
                print("Could not find 'Next' or 'Submit'. Checking for custom questions...")
                # TODO: Add logic for custom questions from config
                break # Exit loop for now

    def close(self):
        """Closes the browser and stops Playwright."""
        print("Closing browser...")
        self.browser.close()
        self.playwright.stop()
