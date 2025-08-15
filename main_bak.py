import datetime
import re
from email.message import EmailMessage
from jinja2 import Environment, FileSystemLoader
from content_generator import fetch_newsletter_content
# from outlook_manager import create_draft # We are disabling this for local testing

# --- CONFIGURATION (EDIT THIS SECTION WEEKLY) ---
GOOGLE_API_KEY = "AIzaSyB-WjX07YvgI9gZ4sc1mzIdvfXBdc22_v8"
BULLETIN_NUMBER = "09"  # Use a string to maintain leading zero if needed
DATE_RANGE = "August 8 - August 14, 2025" 
# This is the prompt that will guide the entire newsletter's content
NEWSLETTER_TOPIC = "The role of AI in revolutionizing restaurant operations and customer experience" 

# --- SCRIPT LOGIC (NO NEED TO EDIT BELOW) ---

def save_as_eml(subject, html_body, filename):
    """
    Creates and saves a standard .eml file from the generated HTML content.
    
    :param subject: The subject line of the email.
    :param html_body: The full HTML content of the email body.
    :param filename: The name of the file to save (e.g., 'newsletter.eml').
    """
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = 'Tech Bytes Newsletter <test@example.com>' # Placeholder From address
    msg['To'] = 'Reviewer <reviewer@example.com>' # Placeholder To address

    # Set the HTML body of the email
    msg.add_alternative(html_body, subtype='html')

    # Write the email message to a .eml file
    try:
        with open(filename, 'wb') as f:
            f.write(bytes(msg))
        print(f"\nSuccessfully saved newsletter as '{filename}'")
        print("You can open this file with Outlook or another email client to preview it.")
    except Exception as e:
        print(f"\nError saving .eml file: {e}")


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

# 3. Create the newsletter subject and save it as a local .eml file
print("Saving newsletter as a local .eml file...")
newsletter_subject = f"Tech Bytes | Bulletin {BULLETIN_NUMBER}"

# Create a clean filename from the subject
safe_filename = re.sub(r'[\\/*?:"<>|]', "", newsletter_subject) # Remove invalid filename characters
final_filename = f"{safe_filename}.eml"

save_as_eml(newsletter_subject, html_output, final_filename)

print("\nWorkflow complete!")