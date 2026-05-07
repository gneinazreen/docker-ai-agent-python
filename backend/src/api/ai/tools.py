from langchain_core.tools import tool
from api.myemailer.sender import send_mail as send_smtp_mail
from api.myemailer.inbox_reader import read_inbox
from api.ai.services import generate_email_message
from langchain_core.runnables import RunnableConfig
@tool
def research_email(query:str, config: RunnableConfig):
    """perform research based on query"""
    # print(config)
    metadata = config.get('metadata')
    add_field = metadata.get('additional_field')
    print(add_field)
    response = generate_email_message(query)
    msg = f"Subject {response.subject};\nBody:{response.contents}"
    return msg


@tool
def send_mail(subject: str, content: str) -> str:
    """Send an email via SMTP using configured account settings."""
    try:
        send_smtp_mail(subject=subject, content=content)
    except:
        return "Not sent"
    return "Send email"

def _emails_newest_first(emails: list) -> list:
    try:
        return sorted(
            emails,
            key=lambda x: x.get("timestamp") or "",
            reverse=True,
        )
    except Exception:
        return emails


@tool
def get_unread_emails(
    hours_ago: int = 168,
    unread_only: bool = False,
    limit: int = 30,
) -> str:
    """Load recent inbox mail (newest first). Use unread_only=True only if the user wants unread-only. For latest/most recent messages use unread_only=False (default)."""
    try:
        emails = read_inbox(
            hours_ago=hours_ago,
            unread_only=unread_only,
            verbose=False,
        )
    except Exception:
        return "Error getting latest emails"
    emails = _emails_newest_first(emails)
    if limit > 0:
        emails = emails[:limit]
    cleaned = []
    for email in emails:
        # print(email)
        data = email.copy()
        if "html_body" in data:
            data.pop("html_body")
        msg = ""
        for k, v in data.items():
            msg += f"{k}:\t{v}"
        cleaned.append(msg)
    return "\n-----\n".join(cleaned)[:500]
