from linkedin_bot import LinkedInBot
import sys
import os

# --- Configuration Check ---
# The user needs to create a config.py file from the template
try:
    import config
except ImportError:
    print("Error: Configuration file 'config.py' not found.")
    print("Please duplicate 'config.py.template', rename it to 'config.py', and fill in your details.")
    sys.exit(1)

def main():
    """Main function to initialize and run the LinkedIn bot."""
    bot = LinkedInBot(config)
    try:
        bot.login()
        bot.search_jobs()
        bot.apply_to_jobs()
        print("Bot has finished its tasks.")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()
