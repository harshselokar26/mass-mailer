Mass Mailer --- Simple Documentation

1. What is this project?

This project sends personalized job/internship emails to HR contacts
from a CSV file.

The program:

Reads and cleans the HR CSV.

Removes invalid and duplicate email addresses.

Personalizes the email using the recipient's name and company.

Attaches your resume.

Sends each email separately --- no CC/BCC grouping.

Records each sending attempt in output/results.csv.

Stops at the configured daily limit.

Uses the saved results to skip contacts already marked SENT.

2. Project Structure

mass-mailer/
│
├── .env
├── .gitignore
├── contacts.csv
├── template.txt
├── send.py
├── Harsh Selokar.pdf
│
└── output/
    ├── cleaned_contacts.csv
    ├── invalid_contacts.csv
    └── results.csv

.env

Stores Gmail credentials.

EMAIL_ADDRESS=yourgmail@gmail.com
EMAIL_PASSWORD=your_app_password
TEST_EMAIL=your_test_email@gmail.com

Never commit .env to GitHub and never share the App Password.

contacts.csv

Your original HR contact list. Leave the original file untouched.

template.txt

Your email template. The script replaces:

{first_name}
{company}

automatically.

Harsh Selokar.pdf

The resume attached to outgoing emails.

send.py

The main script. It handles checking, previews, test sending, production
sending, and campaign state.

output/

Generated campaign data.

Expected contacts.csv(name same as this ) Format

The input file must be named:

contacts.csv

The recommended CSV header is:

SNo,Name,Email,Title,Company

Each row should contain one HR contact.

Example:

SNo,Name,Email,Title,Company
1,Akanksha Puri,akanksha.puri@sourcefuse.com,Associate Director HR,SourceFuse Technologies
2,Akhila Chandan,akhila@estuate.com,Associate Vice President Human Resources,Estuate
3,Akram Mohammad,akram.mohammad@colruytgroup.com,Deputy Head HR,Colruyt India
4,Aman Khan,aman.khan@areteanstech.com,Vice President Human Resources,Areteans
5,Amandeep Kaur,amandeep.k@antiersolutions.com,Sr. HR Executive,Antier Solutions

Required columns

Column

Required

Example

Purpose

SNo

Recommended

1

Original row/reference number

Name

Yes

Akanksha Puri

Used to generate the first name

Email

Yes

akanksha@example.com

Recipient email address

Title

Recommended

HR Head

HR person's role/title

Company

Recommended

SourceFuse Technologies

Used for company personalization

Important rules

One HR contact should occupy one CSV row.

The Email field should contain the complete email address.

Do not put multiple email addresses in one row.

Do not put multiple HR contacts in one Email cell.

Do not use CC/BCC columns.

Keep the header row.

UTF-8 CSV is recommended.

Company and title can be blank if the source does not contain them.

The cleaner will attempt to recover useful information from imperfect CSV exports.

Do not manually add extra columns unless the script is updated to support them.

Minimum usable format

If you only have the essentials, this is enough conceptually:

Name,Email,Company
Akanksha Puri,akanksha@example.com,SourceFuse Technologies
Rahul Sharma,rahul@example.com,Example Technologies

However, the current project is designed around the five-column format:

SNo,Name,Email,Title,Company

What the script produces

Your original:

contacts.csv

is processed into:

output/cleaned_contacts.csv

with this header:

source_line,name,email,title,company

Invalid or unrecoverable rows are written to:

output/invalid_contacts.csv

3. First-Time Setup

Open the project in VS Code and open the terminal.

Install the required package:

pip install python-dotenv

If it says it is already installed, that is fine.

Your Gmail account should use a Gmail App Password, not your normal
Gmail password.

If an App Password is ever exposed, revoke it and create a new one.

4. The Four Commands

Check the CSV

python send.py --check

This does not send email.

It creates:

output/cleaned_contacts.csv
output/invalid_contacts.csv

Preview emails

python send.py --preview

This does not send email.

It prints sample personalized emails so you can check them.

Send one test email

python send.py --test

This sends one email to TEST_EMAIL, not to the HR list.

It also attaches the resume.

Start the production campaign

python send.py --send

This starts the real campaign.

5. Normal Workflow

Always use this order:

1. --check
      ↓
2. --preview
      ↓
3. --test
      ↓
4. --send

Step 1

python send.py --check

Make sure the cleaned contacts look reasonable.

Step 2

python send.py --preview

Check:

recipient

first name

company

subject

email body

LinkedIn

GitHub

Step 3

python send.py --test

Check the actual email in your test inbox.

Verify:

formatting

personalization

attachment

links

subject

Step 4

python send.py --send

The program asks for confirmation before sending.

6. How Personalization Works

The template can contain:

Hi {first_name},

I'm interested in opportunities at {company}.

For Akanksha at SourceFuse Technologies, it becomes:

Hi Akanksha,

I'm interested in opportunities at SourceFuse Technologies.

Each recipient gets a separate message.

There is no CC or BCC grouping.

7. Daily Sending

The campaign is configured to send a maximum of 100 attempts per
day.

The current delay is 30 seconds between emails.

At 100 emails, the sending portion takes roughly 50 minutes, plus
Gmail/network processing time.

The 100/day value is the script's own safety cap. Gmail may impose
additional limits, throttling, or rejection based on account and sending
behavior.

If Gmail reports a rate-limit or quota error, stop rather than
repeatedly retrying.

8. How Resume-After-Interruption Works

The program records each attempt in:

output/results.csv

Example:

timestamp,source_line,name,email,company,status,error
2026-08-20T17:22:10,2,Akanksha Puri,akanksha@example.com,SourceFuse Technologies,SENT,

If the computer stops after 37 successful emails, do not start over
manually.

Run:

python send.py --send

again.

The program checks the previous SENT records and skips those contacts.

It continues with the next unsent contact.

Do not delete output/results.csv during a campaign.

9. What results.csv Means

The results file is the campaign's memory.

Important statuses include:

SENT
FAILED

SENT means the message was successfully submitted by the program to
Gmail. It does not guarantee that the recipient opened the email or that
it was not later bounced.

A failed attempt contains an error message so it can be investigated.

10. If the Computer Crashes

Do not panic.

Do not delete the output files.

Run:

python send.py --send

The existing results are used to continue from the next unsent contact.

11. If Gmail Authentication Fails

Check:

Gmail address is correct.

The App Password is correct.

The App Password has not been revoked.

.env exists in the project root.

You are using the App Password, not the normal Gmail password.

Never paste the password into chat, GitHub, screenshots, or
documentation.

12. If the Resume Is Not Found

Make sure this file exists in the project root:

Harsh Selokar.pdf

If you rename the PDF, update the filename used by the script.

13. If the Cleaned CSV Is Missing

Run:

python send.py --check

before running preview or the campaign.

14. If You Get a New HR CSV

For a new campaign:

Stop the old campaign.

Back up the old output/results.csv.

Replace contacts.csv.

Run:

python send.py --check

Preview:

python send.py --preview

Test:

python send.py --test

Start:

python send.py --send

Do not mix an old results.csv with an unrelated new contact list
unless that is intentional.

15. Git / Security Rules

Your .gitignore should contain at least:

.env
output/
__pycache__/
*.pyc

Never commit:

.env

Never commit your Gmail App Password.

The output/ directory contains campaign history and should remain
local.

16. The Whole System

contacts.csv
     │
     ▼
python send.py --check
     │
     ▼
cleaned_contacts.csv
     │
     ▼
template.txt
     │
     ▼
Personalization
     │
     ├── first name
     └── company
     │
     ▼
Personalized email
     │
     ▼
Harsh Selokar.pdf
     │
     ▼
Gmail
     │
     ▼
One recipient at a time
     │
     ▼
results.csv
     │
     ▼
Already SENT?
   /        YES       NO
  │         │
SKIP      SEND
            │
            ▼
       Save result
            │
            ▼
       Next contact

17. The Cheat Sheet

If you forget everything else, remember these commands:

Clean

python send.py --check

Preview

python send.py --preview

Test

python send.py --test

Send

python send.py --send

That is the complete normal workflow.