import argparse
import csv
import os
import re
import smtplib
import time
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
TEST_EMAIL = os.getenv("TEST_EMAIL")
RESUME_FILE = Path("Harsh Selokar.pdf")

CSV_FILE = Path("contacts.csv")
OUTPUT_DIR = Path("output")

CLEAN_FILE = OUTPUT_DIR / "cleaned_contacts.csv"
INVALID_FILE = OUTPUT_DIR / "invalid_contacts.csv"

TEMPLATE_FILE = Path("template.txt")

DAILY_LIMIT = 100
SEND_DELAY_SECONDS = 30
RESULTS_FILE = OUTPUT_DIR / "results.csv"

TEMPLATE_FILE = Path("template.txt")


EMAIL_REGEX = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)


def clean(value):
    return " ".join(value.strip().split())


def is_email(value):
    return bool(EMAIL_REGEX.match(clean(value)))


def find_email(row):
    for i, value in enumerate(row):
        value = clean(value)

        if is_email(value):
            return i, value.lower()

    return None, None


def meaningful(value):
    """
    Ignore CSV corruption fragments such as:
    n, I, i, r, .
    """

    value = clean(value)

    if not value:
        return False

    if len(value) <= 1:
        return False

    if value in {".", ",", "-", "_"}:
        return False

    return True


def clean_company(parts):
    """
    Remove obvious one-character corruption fragments
    and combine the remaining company text.
    """

    parts = [
        clean(value)
        for value in parts
        if meaningful(value)
    ]

    return " ".join(parts).strip()


def process_row(row, line_number):

    row = [clean(value) for value in row]

    email_index, email = find_email(row)

    if email is None:
        return None, "INVALID", "No valid email"

    # --------------------------------------------------
    # Name
    # --------------------------------------------------

    name = ""

    if len(row) > 1:
        name = clean(row[1])

    if not name or len(name) <= 1:
        return None, "INVALID", "Missing name"

    # --------------------------------------------------
    # Everything after email
    # --------------------------------------------------

    after_email = [
        clean(value)
        for value in row[email_index + 1:]
        if clean(value)
    ]

    if not after_email:
        return None, "INVALID", "Missing title/company"

    # --------------------------------------------------
    # Title
    # --------------------------------------------------

    title = after_email[0]

    # --------------------------------------------------
    # Company
    # --------------------------------------------------

    company = clean_company(after_email[1:])

    # Don't block the contact if company is weird.
    # Just leave it blank.
    if company in {"HR", "n", "I", "i", "r", "."}:
        company = ""

    contact = {
        "source_line": line_number,
        "name": name,
        "email": email,
        "title": title,
        "company": company,
    }

    return contact, "VALID", ""


def check_contacts():

    OUTPUT_DIR.mkdir(exist_ok=True)

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)
        rows = list(reader)

    valid = []
    invalid = []

    seen = set()

    for line_number, row in enumerate(rows[1:], start=2):

        if not any(clean(x) for x in row):
            continue

        contact, status, reason = process_row(
            row,
            line_number
        )

        if contact is None:

            invalid.append({
                "source_line": line_number,
                "reason": reason,
                "raw_data": " | ".join(row)
            })

            continue

        email = contact["email"]

        if email in seen:

            invalid.append({
                "source_line": line_number,
                "reason": "Duplicate email",
                "raw_data": " | ".join(row)
            })

            continue

        seen.add(email)

        valid.append(contact)

    # --------------------------------------------------
    # Clean contacts
    # --------------------------------------------------

    with open(
        CLEAN_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "source_line",
                "name",
                "email",
                "title",
                "company"
            ]
        )

        writer.writeheader()
        writer.writerows(valid)

    # --------------------------------------------------
    # Invalid
    # --------------------------------------------------

    with open(
        INVALID_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "source_line",
                "reason",
                "raw_data"
            ]
        )

        writer.writeheader()
        writer.writerows(invalid)

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    print()
    print("=" * 50)
    print("CONTACT CHECK COMPLETE")
    print("=" * 50)

    print(f"Source rows : {len(rows) - 1}")
    print(f"Valid       : {len(valid)}")
    print(f"Invalid     : {len(invalid)}")
    print(f"Duplicates  : {len(seen) - len(valid)}")

    print()
    print(f"Created: {CLEAN_FILE}")
    print(f"Created: {INVALID_FILE}")

    print("=" * 50)


# --------------------------------------------------
# Load contacts from cleaned file
# --------------------------------------------------

def load_contacts():
    """Load cleaned contacts from CSV file."""
    contacts = []
    
    if not CLEAN_FILE.exists():
        print(f"ERROR: {CLEAN_FILE} not found.")
        print("Run: python send.py --check")
        return contacts
    
    with open(
        CLEAN_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:
        reader = csv.DictReader(file)
        contacts = list(reader)
    
    return contacts


# --------------------------------------------------
# Load email template
# --------------------------------------------------

def load_template():
    """Load email template from template.txt."""
    if not TEMPLATE_FILE.exists():
        print(f"ERROR: {TEMPLATE_FILE} not found.")
        return ""
    
    with open(
        TEMPLATE_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        template = file.read()
    
    return template


# --------------------------------------------------
# Personalize template for a contact
# --------------------------------------------------

def personalize(template, contact):

    name = contact.get("name", "").strip()
    first_name = name.split()[0] if name else "there"

    company = contact.get("company", "").strip()
    company = company.rstrip(" ,.;:")

    body = template

    body = body.replace(
        "{first_name}",
        first_name
    )

    if company:
        body = body.replace(
            "{company}",
            company
        )
    else:
        body = body.replace(
            " at {company}",
            ""
        )
        body = body.replace(
            "{company}",
            "your organization"
        )

    return body


# --------------------------------------------------
# Preview emails
# --------------------------------------------------

def preview(count=5):
    """Preview personalized emails without sending."""
    contacts = load_contacts()
    
    if not contacts:
        return
    
    template = load_template()
    
    if not template:
        return
    
    print()
    print("=" * 70)
    print("EMAIL PREVIEW")
    print("=" * 70)
    
    for index, contact in enumerate(
        contacts[:count],
        start=1
    ):
        message = personalize(
            template,
            contact
        )
        
        lines = message.splitlines()
        subject = ""
        body_lines = []
        
        for line in lines:
            if line.lower().startswith("subject:"):
                subject = line[
                    len("subject:"):
                ].strip()
            else:
                body_lines.append(line)
        
        body = "\n".join(
            body_lines
        ).strip()
        
        print()
        print("-" * 70)
        print(f"PREVIEW #{index}")
        print(f"TO      : {contact['email']}")
        print(
            f"NAME    : {contact['name']}"
        )
        print(
            f"COMPANY : {contact['company']}"
        )
        print()
        print(f"SUBJECT : {subject}")
        print()
        print("BODY:")
        print(body)
        print("-" * 70)
    
    print()
    print("IMPORTANT: PREVIEW ONLY")
    print("NO EMAILS WERE SENT.")
    print("=" * 70)


# --------------------------------------------------
# Send test email
# --------------------------------------------------

def send_test_email():
    """Send one test email to TEST_EMAIL with resume attachment."""
    
    # Check credentials
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD or not TEST_EMAIL:
        print("ERROR: Email credentials not configured in .env")
        print()
        print("Create .env with:")
        print("  EMAIL_ADDRESS=your_gmail@gmail.com")
        print("  EMAIL_PASSWORD=your_app_password")
        print("  TEST_EMAIL=your_gmail@gmail.com")
        return
    
    # Check resume file
    if not RESUME_FILE.exists():
        print(f"ERROR: {RESUME_FILE} not found")
        return
    
    # Load a contact for context
    contacts = load_contacts()
    if not contacts:
        print("ERROR: No cleaned contacts found")
        print("Run: python send.py --check")
        return
    
    contact = contacts[0]
    template = load_template()
    
    if not template:
        return
    
    # Create message
    message_body = personalize(template, contact)
    
    lines = message_body.splitlines()
    subject = ""
    body_lines = []
    
    for line in lines:
        if line.lower().startswith("subject:"):
            subject = line[len("subject:"):].strip()
        else:
            body_lines.append(line)
    
    body = "\n".join(body_lines).strip()
    
    # Create email message
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = TEST_EMAIL
    msg.set_content(body)
    
    # Attach resume
    with open(RESUME_FILE, "rb") as f:
        resume_data = f.read()
    
    msg.add_attachment(
        resume_data,
        maintype="application",
        subtype="pdf",
        filename=RESUME_FILE.name
    )
    
    # Safety confirmation
    print()
    print("=" * 60)
    print("GMAIL TEST")
    print("=" * 60)
    print(f"From       : {EMAIL_ADDRESS}")
    print(f"Test To    : {TEST_EMAIL}")
    print(f"Template HR: {contact['name']}")
    print(f"Company    : {contact['company']}")
    print(f"Subject    : {subject}")
    print(f"Attachment : {RESUME_FILE.name}")
    print()
    print("THIS WILL SEND EXACTLY ONE EMAIL.")
    print("It will NOT send to the HR contact.")
    print("=" * 60)
    
    answer = input(
        "\nType SEND to continue: "
    ).strip()
    
    if answer != "SEND":
        print("Test cancelled.")
        return
    
    # Gmail SMTP
    try:
        print("\nConnecting to Gmail...")
        with smtplib.SMTP(
            "smtp.gmail.com",
            587
        ) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(
                EMAIL_ADDRESS,
                EMAIL_PASSWORD
            )
            server.send_message(msg)
        
        print()
        print("TEST EMAIL SENT SUCCESSFULLY.")
        print(f"Check: {TEST_EMAIL}")
    
    except Exception as error:
        print()
        print("FAILED TO SEND TEST EMAIL.")
        print()
        print(f"Error: {error}")


# --------------------------------------------------
# Results tracking
# --------------------------------------------------

def initialize_results_file():
    """Create results.csv if it doesn't exist."""
    if RESULTS_FILE.exists():
        return
    
    with open(
        RESULTS_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "timestamp",
                "source_line",
                "name",
                "email",
                "company",
                "status",
                "error"
            ]
        )
        writer.writeheader()


def load_results():
    """Load all results from CSV."""
    initialize_results_file()
    
    with open(
        RESULTS_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def get_sent_emails(results):
    """Get set of emails that were already sent."""
    sent = set()
    
    for row in results:
        if row["status"] == "SENT":
            sent.add(
                row["email"].strip().lower()
            )
    
    return sent


def get_today_attempts(results):
    """Count today's send attempts (including failures)."""
    today = datetime.now().date()
    count = 0
    
    for row in results:
        if not row["timestamp"]:
            continue
        
        timestamp = datetime.fromisoformat(
            row["timestamp"]
        )
        
        if timestamp.date() == today:
            count += 1
    
    return count


def save_result(
    contact,
    status,
    error=""
):
    """Save a result to the results CSV."""
    initialize_results_file()
    
    with open(
        RESULTS_FILE,
        "a",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "timestamp",
                "source_line",
                "name",
                "email",
                "company",
                "status",
                "error"
            ]
        )
        
        writer.writerow({
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            ),
            "source_line": contact["source_line"],
            "name": contact["name"],
            "email": contact["email"],
            "company": contact["company"],
            "status": status,
            "error": error
        })


# --------------------------------------------------
# Send campaign
# --------------------------------------------------

def send_campaign():
    """Send emails to cleaned contacts with rate limiting."""
    
    # Check credentials
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("ERROR: Email credentials not configured in .env")
        return
    
    # Check resume file
    if not RESUME_FILE.exists():
        print(f"ERROR: {RESUME_FILE} not found")
        return
    
    # Load contacts and results
    contacts = load_contacts()
    if not contacts:
        return
    
    results = load_results()
    sent_emails = get_sent_emails(results)
    today_attempts = get_today_attempts(results)
    
    # Find pending contacts
    pending = [
        c for c in contacts
        if c["email"].strip().lower() not in sent_emails
    ]
    
    if not pending:
        print()
        print("All contacts have already been sent to.")
        return
    
    # Check daily limit
    if today_attempts >= DAILY_LIMIT:
        print()
        print(f"Daily limit ({DAILY_LIMIT}) reached.")
        print(f"Attempts today: {today_attempts}")
        return
    
    remaining_today = DAILY_LIMIT - today_attempts
    to_send = min(len(pending), remaining_today)
    
    # Summary before sending
    print()
    print("=" * 65)
    print("CAMPAIGN SUMMARY")
    print("=" * 65)
    print(f"Pending contacts  : {len(pending)}")
    print(f"Already sent      : {len(sent_emails)}")
    print(f"Today's attempts  : {today_attempts}")
    print(f"Daily limit       : {DAILY_LIMIT}")
    print(f"Remaining today   : {remaining_today}")
    print(f"Will send now     : {to_send}")
    print(f"Send delay        : {SEND_DELAY_SECONDS}s")
    print("=" * 65)
    
    answer = input(
        "\nType START to begin campaign: "
    ).strip()
    
    if answer != "START":
        print("Campaign cancelled.")
        return
    
    # Load template
    template = load_template()
    if not template:
        return
    
    # Send campaign
    try:
        print()
        print(f"Sending {to_send} emails...")
        print()
        
        for index, contact in enumerate(
            pending[:to_send],
            start=1
        ):
            email = contact["email"].strip()
            
            try:
                # Personalize message
                message_body = personalize(
                    template,
                    contact
                )
                
                lines = message_body.splitlines()
                subject = ""
                body_lines = []
                
                for line in lines:
                    if line.lower().startswith("subject:"):
                        subject = line[
                            len("subject:"):
                        ].strip()
                    else:
                        body_lines.append(line)
                
                body = "\n".join(
                    body_lines
                ).strip()
                
                # Create message
                msg = EmailMessage()
                msg["Subject"] = subject
                msg["From"] = EMAIL_ADDRESS
                msg["To"] = email
                msg.set_content(body)
                
                # Attach resume
                with open(RESUME_FILE, "rb") as f:
                    resume_data = f.read()
                
                msg.add_attachment(
                    resume_data,
                    maintype="application",
                    subtype="pdf",
                    filename=RESUME_FILE.name
                )
                
                # Send email
                with smtplib.SMTP(
                    "smtp.gmail.com",
                    587
                ) as server:
                    server.ehlo()
                    server.starttls()
                    server.ehlo()
                    server.login(
                        EMAIL_ADDRESS,
                        EMAIL_PASSWORD
                    )
                    server.send_message(msg)
                
                # Record success
                save_result(
                    contact,
                    "SENT"
                )
                
                print(
                    f"[{index}/{to_send}] SENT: "
                    f"{contact['name']} "
                    f"({email})"
                )
            
            except smtplib.SMTPException as error:
                # Record failure
                save_result(
                    contact,
                    "FAILED",
                    str(error)
                )
                
                print(
                    f"[{index}/{to_send}] FAILED: "
                    f"{email}"
                )
                
                # Check for rate limiting
                error_text = str(error).lower()
                rate_limit_terms = [
                    "4.7.28",
                    "4.7.0",
                    "rate limit",
                    "too many",
                    "quota",
                    "daily limit"
                ]
                
                if any(
                    term in error_text
                    for term in rate_limit_terms
                ):
                    print()
                    print(
                        "Gmail appears to be "
                        "rate-limiting the account."
                    )
                    print(
                        "Stopping campaign."
                    )
                    break
            
            # Delay before next recipient
            if index < to_send:
                print(
                    f"Waiting "
                    f"{SEND_DELAY_SECONDS} seconds..."
                )
                time.sleep(
                    SEND_DELAY_SECONDS
                )
    
    except Exception as error:
        print()
        print("CAMPAIGN STOPPED.")
        print(f"Error: {error}")
    
    # Final summary
    final_results = load_results()
    final_today = get_today_attempts(
        final_results
    )
    final_sent = len(
        get_sent_emails(final_results)
    )
    
    print()
    print("=" * 65)
    print("CAMPAIGN COMPLETE")
    print("=" * 65)
    print(
        f"Sent successfully : {final_sent}"
    )
    print(
        f"Today's attempts  : {final_today}"
    )
    print(
        f"Remaining contacts: "
        f"{len(contacts) - final_sent}"
    )
    print(
        f"Results file      : {RESULTS_FILE}"
    )
    print("=" * 65)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--check",
        action="store_true",
        help="Check and clean contacts"
    )

    parser.add_argument(
        "--preview",
        action="store_true",
        help="Preview personalized emails"
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Send one test email to TEST_EMAIL"
    )

    parser.add_argument(
        "--send",
        action="store_true",
        help="Start daily email campaign"
    )

    args = parser.parse_args()

    if args.check:
        check_contacts()
    elif args.preview:
        preview()
    elif args.test:
        send_test_email()
    elif args.send:
        send_campaign()
    else:
        print("No action selected.")
        print()
        print("Available commands:")
        print("  python send.py --check")
        print("  python send.py --preview")
        print("  python send.py --test")
        print("  python send.py --send")



if __name__ == "__main__":
    main()