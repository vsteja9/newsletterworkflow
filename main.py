
import datetime
import re
import argparse
from pathlib import Path
from email.message import EmailMessage
from email.utils import make_msgid
from jinja2 import Environment, FileSystemLoader
from content_generator import fetch_newsletter_content

# --- CONFIGURATION (EDIT THIS SECTION ONLY FOR API KEY) ---
GOOGLE_API_KEY = "AIzaSyB-WjX07YvgI9gZ4sc1mzIdvfXBdc22_v8"
# All other settings are now dynamic!

# --- SCRIPT LOGIC (NO NEED TO EDIT BELOW) ---

def save_as_eml(subject, html_body, filename, logo_path, hero_path):
    """
    Creates and saves a .eml file with embedded local images.
    
    :param subject: The subject line of the email.
    :param html_body: The full HTML content of the email body.
    :param filename: The name of the file to save.
    :param logo_path: Path to the local logo image.
    :param hero_path: Path to the local hero image.
    """
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = 'Tech Bytes Newsletter <test@example.com>'
    msg['To'] = 'Reviewer <reviewer@example.com>'

    # Create unique Content-IDs for each image
    logo_cid = make_msgid(domain='techbytes')
    hero_cid = make_msgid(domain='techbytes')

    # Replace the cid placeholders in the HTML with the real CIDs
    # We remove the '<' and '>' from the generated CID for use in the HTML src
    html_with_cids = html_body.replace('cid:logoimage', f"cid:{logo_cid[1:-1]}")
    html_with_cids = html_with_cids.replace('cid:heroimage', f"cid:{hero_cid[1:-1]}")

    msg.add_alternative(html_with_cids, subtype='html')

    # Attach the images
    try:
        with open(logo_path, 'rb') as img_file:
            msg.get_payload()[0].add_related(img_file.read(), 'image', 'png', cid=logo_cid)
        
        with open(hero_path, 'rb') as img_file:
            msg.get_payload()[0].add_related(img_file.read(), 'image', 'jpeg', cid=hero_cid) # Assuming hero is a jpg
            
    except FileNotFoundError as e:
        print(f"\nERROR: Image not found. Please make sure the image files exist.")
        print(f"Details: {e}")
        return

    # Write the complete email message to a .eml file
    try:
        with open(filename, 'wb') as f:
            f.write(bytes(msg))
        print(f"\nSuccessfully saved newsletter as '{filename}'")
        print("You can open this file with Outlook or another email client to preview it.")
    except Exception as e:
        print(f"\nError saving .eml file: {e}")

def main():
    # --- Part 1: Handle Dynamic Inputs from Command Line ---
    parser = argparse.ArgumentParser(description="Generate the Tech Bytes weekly newsletter.")
    parser.add_argument("bulletin_number", type=str, help="The bulletin number for this issue (e.g., '10').")
    parser.add_argument("newsletter_topic", type=str, help="The main topic for the newsletter in quotes (e.g., 'The future of AI in healthcare').")
    args = parser.parse_args()

    bulletin_number = args.bulletin_number
    newsletter_topic = args.newsletter_topic
    date_range = f"{datetime.date.today() - datetime.timedelta(days=7)} to {datetime.date.today()}"  # this also should be dynamic

    # --- Part 2: Fetch content from Gemini ---
    print(f"Generating content for topic: '{newsletter_topic}'...")
    try:
        # NOTE: Gemini now provides the hero image URL, but we will use our local one.
        # This can be a good fallback if you decide to switch back.
        content_data = fetch_newsletter_content(GOOGLE_API_KEY, date_range, newsletter_topic)
        print("Content fetched and structured successfully.")
    except Exception as e:
        print(f"Fatal error during content generation: {e}")
        exit()

    # --- Part 3: Generate HTML from template ---
    print("Generating HTML newsletter from template...")
    env = Environment(loader=FileSystemLoader('.'))
    template = env.get_template("newsletter_template.html")

    formatted_date = datetime.date.today().strftime("%A, %B %d, %Y") 

    template_data = {
        "bulletin_number": bulletin_number,
        "date": formatted_date,
        **content_data
    }
    html_output = template.render(template_data)

    # --- Part 4: Save the final .eml file with local images ---
    print("Saving newsletter as a local .eml file with embedded images...")
    newsletter_subject = f"Tech Bytes | Bulletin {bulletin_number}"
    safe_filename = re.sub(r'[\\/*?:"<>|]', "", newsletter_subject)
    final_filename = f"{safe_filename}.eml"
    
    # Define local image paths
    logo_file = Path("logo.png")
    hero_file = Path("hero-image.png")

    save_as_eml(newsletter_subject, html_output, final_filename, logo_file, hero_file)
    print("\nWorkflow complete!")

if __name__ == "__main__":
    main()