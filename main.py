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

def save_as_eml(subject, html_body, filename, logo_path, hero_path):
    msg = EmailMessage()
    msg['Subject'], msg['From'], msg['To'] = subject, 'saitejasagar190@gmail.com', 'vs185268@ncr.com'
    logo_cid, hero_cid = make_msgid(domain='techbytes'), make_msgid(domain='techbytes')
    html_with_cids = html_body.replace('cid:logoimage', f"cid:{logo_cid[1:-1]}").replace('cid:heroimage', f"cid:{hero_cid[1:-1]}")
    
    msg.add_alternative(html_with_cids, subtype='html')
    
    try:
        html_part = msg.get_payload()[0]
        
        with open(logo_path, 'rb') as img:
            html_part.add_related(img.read(), 'image', logo_path.suffix.lstrip('.'), cid=logo_cid)
        with open(hero_path, 'rb') as img:
            html_part.add_related(img.read(), 'image', hero_path.suffix.lstrip('.'), cid=hero_cid)
            
    except FileNotFoundError as e:
        print(f"\nERROR: Image not found: {e}")
        return
    try:
        with open(filename, 'wb') as f:
            f.write(bytes(msg))
        print(f"\nSuccessfully saved newsletter as '{filename}'")
    except Exception as e:
        print(f"\nError saving .eml file: {e}")

def main():
    parser = argparse.ArgumentParser(description="Generate the Tech Bytes weekly newsletter.")
    parser.add_argument("bulletin_number", help="The bulletin number.")
    parser.add_argument("start_date", help="Start date for news (YYYY-MM-DD).")
    parser.add_argument("end_date", help="End date for news (YYYY-MM-DD).")
    parser.add_argument("--winners", required=True, nargs=2, help="Two last week winners' names.")
    parser.add_argument("--topics", nargs=3, help="Optional: Three specific topic titles.")
    args = parser.parse_args()

    print("Fetching content from Gemini...")
    try:
        content_data = fetch_newsletter_content(GOOGLE_API_KEY, args.start_date, args.end_date, args.topics)
        print("Content fetched successfully.")
    except Exception:
        print(f"Fatal error during content generation.")
        exit()

    print("Generating HTML newsletter...")
    env = Environment(loader=FileSystemLoader('.'))
    template = env.get_template("newsletter_template.html")
    formatted_date = datetime.date.today().strftime("%A, %B %d, %Y")

    # --- *** THIS IS THE CORRECTED DATA HANDLING *** ---
    # The 'topics' list from the AI is now correctly split into the
    # two variables that the template expects.
    template_data = {
        "bulletin_number": args.bulletin_number,
        "date": formatted_date,
        "left_topics": content_data['topics'][0:2],  # The first two topics
        "right_topic": content_data['topics'][2],    # The third (longer) topic
        "fun_zone": content_data['fun_zone'],
        "last_week_winners": args.winners
    }
    # --- *** END OF FIX *** ---

    html_output = template.render(template_data)

    print("Saving newsletter as a local .eml file...")
    newsletter_subject = f"Tech Bytes #{args.bulletin_number}"
    safe_filename = f"{re.sub(r'[\\/*?:\"<>|]', '', newsletter_subject)}.eml"
    logo_file, hero_file = Path("logo.png"), Path("hero-image.png")
    save_as_eml(newsletter_subject, html_output, safe_filename, logo_file, hero_file)
    print("\nWorkflow complete!")

if __name__ == "__main__":
    main()