# LinkedIn Job Application Bot

This bot automates the process of applying for "Easy Apply" jobs on LinkedIn using Python and Playwright.

## Disclaimer

**Using this bot may violate LinkedIn's Terms of Service. This is an educational project, and you assume all risks associated with its use. The creators of this bot are not responsible for any consequences, including account suspension or termination.**

## Features

-   Logs into your LinkedIn account.
-   Searches for jobs based on keywords and location.
-   Filters for "Easy Apply" jobs.
-   Iterates through job listings and fills out application forms.
-   Uploads your resume.
-   Fills in your phone number.
-   Navigates multi-step applications.
-   **Safety First:** Runs in "dry run" mode by default (does not actually submit the application).
-   Logs all applied-to jobs in `applied_jobs.txt` to prevent duplicate applications.

## Setup Instructions

1.  **Clone the repository.**
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Install Playwright browsers:** This command downloads the necessary browser binaries.
    ```bash
    playwright install
    ```
4.  **Create your configuration file:** Duplicate the `config.py.template` file and rename it to `config.py`.
5.  **Fill in your details:** Open `config.py` and carefully enter your information:
    -   `LINKEDIN_EMAIL` and `LINKEDIN_PASSWORD`: Your login credentials.
    -   `KEYWORDS` and `LOCATION`: Your desired job search terms.
    -   `RESUME_PATH`: The **absolute path** to your resume file on your computer.
    -   `PHONE_NUMBER`: Your phone number for applications.
    -   `CUSTOM_ANSWERS`: (Future feature) For now, this is not used.

## How to Run

1.  **Review your settings** in `config.py` one last time.
2.  **Execute the bot from your terminal:**
    ```bash
    python main.py
    ```
3.  The first time you run it, a browser window will open and you will see the bot in action. It will log in, search, and start cycling through applications. It will print its progress in the terminal.

## Enabling Job Submissions

By default, the bot **does not** submit the final application. This is a safety feature.

To make the bot actually apply for jobs, you need to make a small code change:

1.  Open the file `linkedin_bot.py`.
2.  Go to line `136` (approximately).
3.  You will see the following lines:
    ```python
    # UNCOMMENT THE LINE BELOW TO ACTUALLY SUBMIT
    # submit_button.click()
    print("Dry Run: Application would be submitted here.")
    ```
4.  **Uncomment** the `submit_button.click()` line by removing the `#` at the beginning.
5.  Save the file. Now, when you run `main.py`, the bot will submit the applications.
