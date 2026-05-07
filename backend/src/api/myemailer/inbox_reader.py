import os
from api.myemailer.gmail_imap_parser import GmailImapParser

# pip install python-dotenv
# from dotenv import load_dotenv
# load_dotenv()

EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")

def read_inbox(hours_ago=24, unread_only=False, verbose=False):
    parser = GmailImapParser(
        email_address=EMAIL_ADDRESS,
        app_password=EMAIL_PASSWORD,
    )
    emails = parser.fetch_emails(
        hours=hours_ago,
        unread_only=unread_only,
        search_all_folders=True,
    )

    if verbose:
        for email in emails:
            print(f"From: {email['from']}")
            print(f"Subject: {email['subject']}")
            print(f"Date: {email['timestamp']}")
            print("---")
    return emails