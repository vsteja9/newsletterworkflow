import msal
import requests
import json
import webbrowser

# --- CONFIGURATION ---
# IMPORTANT: You must get this from your Azure App Registration.
# Go to Azure Active Directory -> App registrations -> Your App -> Overview
CLIENT_ID = "YOUR_AZURE_APP_CLIENT_ID"

# These settings are standard for most personal and work/school accounts.
AUTHORITY = "https://login.microsoftonline.com/common"
SCOPES = ["Mail.ReadWrite"] # Permission to read and write mail (needed for creating drafts)

def get_access_token():
    """
    Acquires an access token for Microsoft Graph API.
    It first tries to get a token from a local cache. If that fails
    or is expired, it will open a web browser for you to log in.
    """
    # Create a PublicClientApplication instance
    app = msal.PublicClientApplication(CLIENT_ID, authority=AUTHORITY)

    result = None
    
    # 1. First, try to get a token from the cache
    accounts = app.get_accounts()
    if accounts:
        print("Found an account in the cache. Attempting to acquire token silently...")
        result = app.acquire_token_silent(SCOPES, account=accounts[0])

    # 2. If no token is available in the cache, start the interactive login flow
    if not result:
        print("No cached token found. Starting interactive login flow...")
        # This will open a browser window for you to log in and give consent.
        # It will listen on http://localhost for the redirect.
        result = app.acquire_token_interactive(scopes=SCOPES)

    # 3. Check if a token was successfully acquired
    if "access_token" in result:
        return result["access_token"]
    else:
        print("Could not acquire access token.")
        print("Error:", result.get("error"))
        print("Error Description:", result.get("error_description"))
        raise Exception("Authentication failed!")

def create_draft(subject, html_body, to_recipients=None):
    """
    Creates a draft email in the user's Outlook account.

    :param subject: The subject line of the email.
    :param html_body: The full HTML content of the email body.
    :param to_recipients: Optional list of recipient email addresses.
    """
    if to_recipients is None:
        to_recipients = []

    try:
        access_token = get_access_token()
        print("Access token acquired successfully.")
    except Exception as e:
        print(f"Failed to get access token: {e}")
        return

    headers = {
        'Authorization': 'Bearer ' + access_token,
        'Content-Type': 'application/json'
    }

    # Format recipient list if provided
    recipient_list = [{"emailAddress": {"address": email}} for email in to_recipients]

    # Structure the email data according to Microsoft Graph API specification
    email_data = {
        "subject": subject,
        "body": {
            "contentType": "HTML",
            "content": html_body
        },
        "toRecipients": recipient_list
    }

    # The API endpoint for creating a draft is POST /me/messages
    # The message is saved as a draft by default when created this way.
    graph_api_endpoint = "https://graph.microsoft.com/v1.0/me/messages"

    print("Sending request to Microsoft Graph API to create draft...")
    response = requests.post(
        graph_api_endpoint,
        headers=headers,
        data=json.dumps(email_data)
    )

    # Check the response from the server
    if response.status_code == 201: # 201 Created indicates success
        print("Draft created successfully in your Outlook drafts folder!")
    else:
        print("Error creating draft.")
        print("Status Code:", response.status_code)
        # Print the error details from the API response
        print("Response:", response.json())