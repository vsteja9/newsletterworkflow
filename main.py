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

# (The save_as_eml function is unchanged)
def save_as_eml(subject, html_body, filename, logo_path, hero_path):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = 'Tech Bytes Newsletter <test@example.com>'
    msg['To'] = 'Reviewer <reviewer@example.com>'
    logo_cid = make_msgid(domain='techbytes')
    hero_cid = make_msgid(domain='techbytes')
    html_with_cids = html_body.replace('cid:logoimage', f"cid:{logo_cid[1:-1]}")
    html_with_cids = html_with_cids.replace('cid:heroimage', f"cid:{hero_cid[1:-1]}")
    msg.add_alternative(html_with_cids, subtype='html')
    try:
        with open(logo_path, 'rb') as img_file:
            logo_subtype = logo_path.suffix.lstrip('.')
            msg.get_payload()[0].add_related(img_file.read(), 'image', logo_subtype, cid=logo_cid)
        with open(hero_path, 'rb') as img_file:
            hero_subtype = hero_path.suffix.lstrip('.')
            msg.get_payload()[0].add_related(img_file.read(), 'image', hero_subtype, cid=hero_cid)
    except FileNotFoundError as e:
        print(f"\nERROR: Image not found. Please make sure '{logo_path}' and '{hero_path}' exist.")
        return
    try:
        with open(filename, 'wb') as f:
            f.write(bytes(msg))
        print(f"\nSuccessfully saved newsletter as '{filename}'")
    except Exception as e:
        print(f"\nError saving .eml file: {e}")

def main():
    parser = argparse.ArgumentParser(description="Generate the Tech Bytes weekly newsletter from a date range.")
    parser.add_argument("bulletin_number", type=str, help="The bulletin number (e.g., '05').")
    parser.add_argument("start_date", type=str, help="The start date for news topics (format: YYYY-MM-DD).")
    parser.add_argument("end_date", type=str, help="The end date for news topics (format: YYYY-MM-DD).")
    args = parser.parse_args()

    print(f"Searching for top 4 trending topics between {args.start_date} and {args.end_date}...")
    try:
        content_data = fetch_newsletter_content(GOOGLE_API_KEY, args.start_date, args.end_date)
        print("Content fetched and structured successfully.")
    except Exception:
        print(f"Fatal error during content generation. Exiting.")
        exit()

    print("Generating HTML newsletter from the correct template...")
    env = Environment(loader=FileSystemLoader('.'))
    template = env.get_template("newsletter_template.html")
    formatted_date = datetime.date.today().strftime("%A, %B %d, %Y") 

    template_data = {
        "bulletin_number": args.bulletin_number,
        "date": formatted_date,
        "topics": content_data['topics']
    }
    html_output = template.render(template_data)

   
    # --- END of SIGNATURE LOGIC ---

    print("Saving newsletter as a local .eml file...")
    newsletter_subject = f"Tech Bytes | Bulletin {args.bulletin_number}"
    safe_filename = re.sub(r'[\\/*?:"<>|]', "", newsletter_subject)
    final_filename = f"{safe_filename}.eml"
    logo_file = Path("logo.png")
    hero_file = Path("hero-image.png")
    save_as_eml(newsletter_subject, html_output, final_filename, logo_file, hero_file)
    print("\nWorkflow complete!")

if __name__ == "__main__":
    main()