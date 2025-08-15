# main.py
import datetime
from jinja2 import Environment, FileSystemLoader
from content_generator import fetch_newsletter_content
from outlook_manager import create_draft # outlook_manager.py remains unchanged

# --- CONFIGURATION (EDIT THIS SECTION WEEKLY) ---
GOOGLE_API_KEY = "YOUR_GEMINI_API_KEY"
BULLETIN_NUMBER = "09"  # Use a string to maintain leading zero if needed
DATE_RANGE = "August 8 - August 14, 2025" 
# This is the prompt that will guide the entire newsletter's content
NEWSLETTER_TOPIC = "The role of AI in revolutionizing restaurant operations and customer experience" 

# --- SCRIPT LOGIC (NO NEED TO EDIT BELOW) ---

# 1. Fetch content from Gemini based on the topic
print(f"Generating content for topic: '{NEWSLETTER_TOPIC}'...")
try:
    content_data = fetch_newsletter_content(GOOGLE_API_KEY, DATE_RANGE, NEWSLETTER_TOPIC)
    print("Content fetched and structured successfully.")
except Exception as e:
    print(f"Fatal error during content generation: {e}")
    exit()

# 2. Generate the final HTML using the template
print("Generating HTML newsletter from template...")
env = Environment(loader=FileSystemLoader('.'))
template = env.get_template("newsletter_template.html")

# Prepare data for the template
today = datetime.date.today()
# Format date like "Tuesday, June 24, 2025"
formatted_date = today.strftime("%A, %B %d, %Y") 

template_data = {
    "bulletin_number": BULLETIN_NUMBER,
    "date": formatted_date,
    **content_data  # Unpacks the dict from Gemini (main_title, hero_image_url, etc.)
}

html_output = template.render(template_data)

# 3. Create the draft email in your Outlook
print("Connecting to Outlook to create the draft...")
newsletter_subject = f"Tech Bytes | Bulletin {BULLETIN_NUMBER}"
create_draft(newsletter_subject, html_output)

print("\nWorkflow complete! Your 'Tech Bytes' newsletter is ready in your Outlook drafts folder for review.")