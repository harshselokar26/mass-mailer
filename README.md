📧 Mass Mailer

Personalized HR cold-email sender for job/internship outreach.

Built to process a CSV, personalize one email per HR contact, attach a resume,
send in controlled batches, and remember where it stopped.

🚀 Quick Start

If the project is already configured, these are the only commands you normally need:

Step

Command

Sends email?

1. Clean CSV

python send.py --check

❌

2. Preview

python send.py --preview

❌

3. Test Gmail

python send.py --test

⚠️ 1 test email

4. Production

python send.py --send

✅

<details>
<summary><strong>👉 Click here if you are completely new to the project</strong></summary>

The simple idea

HR CSV
  ↓
Clean contacts
  ↓
Preview emails
  ↓
Send 1 test email to yourself
  ↓
Start campaign
  ↓
100 attempts/day
  ↓
results.csv remembers progress
  ↓
Run again tomorrow
  ↓
Continue from next unsent contact

You do not manually choose the next HR.

The script uses results.csv as the campaign's memory.

</details>

📁 Project Structure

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

<details>
<summary><strong>What does each file do?</strong></summary>

File

Purpose

.env

Gmail credentials and test email

contacts.csv

Original HR contact list

template.txt

Email template

send.py

Main program

Harsh Selokar.pdf

Resume attached to emails

cleaned_contacts.csv

Contacts considered usable

invalid_contacts.csv

Contacts the cleaner could not safely use

results.csv

Campaign history / resume state

</details>

📄 Expected contacts.csv Format

The input file must be named:

contacts.csv

Recommended header

SNo,Name,Email,Title,Company

Example

SNo,Name,Email,Title,Company
1,Akanksha Puri,akanksha.puri@sourcefuse.com,Associate Director HR,SourceFuse Technologies
2,Akhila Chandan,akhila@estuate.com,Associate Vice President Human Resources,Estuate
3,Akram Mohammad,akram.mohammad@colruytgroup.com,Deputy Head HR,Colruyt India
4,Aman Khan,aman.khan@areteanstech.com,Vice President Human Resources,Areteans
5,Amandeep Kaur,amandeep.k@antiersolutions.com,Sr. HR Executive,Antier Solutions

Column explanation

Column

Required

Example

Used for

SNo

Recommended

1

Original row/reference

Name

✅

Akanksha Puri

First-name personalization

Email

✅

akanksha@example.com

Recipient

Title

Recommended

HR Head

Contact information

Company

Recommended

SourceFuse Technologies

Company personalization

<details>
<summary><strong>📌 CSV rules</strong></summary>

Keep the header row.

One HR contact should normally occupy one row.

Put one email address in the Email column.

Do not use CC/BCC columns.

UTF-8 CSV is recommended.

Company/title may be blank if unavailable.

Do not manually repair hundreds of damaged rows.

Run --check; the cleaner handles the usable rows automatically.

</details>

Minimum conceptual format

If the source only contains the essentials:

Name,Email,Company
Akanksha Puri,akanksha@example.com,SourceFuse Technologies
Rahul Sharma,rahul@example.com,Example Technologies

However, the current project is designed around:

SNo,Name,Email,Title,Company

🔐 Gmail Configuration

Create a local .env file:

EMAIL_ADDRESS=yourgmail@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
TEST_EMAIL=your_test_email@gmail.com

⚠️ Never use your normal Gmail password. Use a Gmail App Password.

<details>
<summary><strong>🔒 Security rules</strong></summary>

Never:

commit .env to GitHub

put the App Password in README.md

paste the App Password into chat

put the App Password in screenshots

share the App Password

Your .gitignore should include:

.env
output/
__pycache__/
*.pyc

If an App Password is exposed, revoke it and create a new one.

</details>

🛠️ Installation

Open PowerShell in the project folder:

pip install python-dotenv

Then verify that Python can run the project:

python send.py

You should see the available commands.

🧹 1. Clean the CSV

Run:

python send.py --check

What happens?

contacts.csv
     ↓
CSV cleaner
     ↓
┌─────────────────────────────┐
│ Valid contacts              │
│ Invalid contacts            │
│ Duplicate detection         │
└─────────────────────────────┘
     ↓
output/cleaned_contacts.csv
output/invalid_contacts.csv

The cleaner does not send email.

<details>
<summary><strong>Example output</strong></summary>

==================================================
CONTACT CHECK COMPLETE
==================================================
Source rows : 1842
Valid       : 1817
Invalid     : 25
Duplicates  : 0
==================================================

</details>

✉️ 2. Email Template

Your email is stored in:

template.txt

Use variables:

{first_name}
{company}

Example:

Subject: Application for Backend / GenAI Engineering Opportunities

Hi {first_name},

I'm Harsh Selokar, a Backend & GenAI Engineer based in Mumbai.

I'm reaching out because I'm interested in exploring Backend,
GenAI, and Software Engineering opportunities at {company}.

Best regards,
Harsh Selokar

The script turns:

Hi {first_name}

into:

Hi Akanksha

and:

at {company}

into:

at SourceFuse Technologies

👀 3. Preview Before Sending

Run:

python send.py --preview

This sends nothing.

Check:

recipient

first name

company

subject

body

LinkedIn

GitHub

formatting

<details>
<summary><strong>What a correct preview looks like</strong></summary>

TO      : akanksha@example.com
NAME    : Akanksha Puri
COMPANY : SourceFuse Technologies

SUBJECT : Application for Backend / GenAI Engineering Opportunities

BODY:

Hi Akanksha,

I'm Harsh Selokar...

...opportunities at SourceFuse Technologies.

Best regards,
Harsh Selokar

</details>

🧪 4. Test Gmail

Run:

python send.py --test

This sends one email to TEST_EMAIL, not to the HR list.

It also attaches:

Harsh Selokar.pdf

The program asks:

Type SEND to continue:

Type exactly:

SEND

If you type:

send

the test is cancelled.

<details>
<summary><strong>What should you verify in the received email?</strong></summary>

Correct subject

Correct first name

Correct company

No broken formatting

LinkedIn works

GitHub works

Resume is attached

Recipient is your test email

</details>

🚀 5. Start Production Campaign

Only after --preview and --test look correct:

python send.py --send

The script shows a confirmation such as:

Pending contacts  : 1817
Already sent      : 0
Today's attempts  : 0
Daily limit       : 100
Remaining today   : 100
Will send now     : 100
Send delay        : 30s

It then asks:

Type START to begin campaign:

Type:

START

📬 How Sending Works

Every HR receives an individual email.

HR #1 → To: akanksha@example.com
        CC: none
        BCC: none

HR #2 → To: rahul@example.com
        CC: none
        BCC: none

HR #3 → To: recruiter@example.com
        CC: none
        BCC: none

There is no grouping.

⏱️ Daily Limit & Delay

Current campaign configuration:

Daily limit: 100 attempts
Delay:       30 seconds

Approximately:

100 × 30 seconds
≈ 50 minutes

plus network/Gmail processing time.

⚠️ The 100/day value is your script's campaign cap. Gmail may apply its own limits, throttling, or rejection rules.

If Gmail reports a rate-limit, quota, authentication, or abuse-related error, stop rather than repeatedly retrying.

🧠 Resume After Interruption

This is the most important feature.

The campaign stores its history in:

output/results.csv

Example:

timestamp,source_line,name,email,company,status,error
2026-08-20T17:22:10,2,Akanksha Puri,akanksha@example.com,SourceFuse Technologies,SENT,
2026-08-20T17:22:42,3,Akhila Sharma,akhila@example.com,Example Tech,SENT,

What if the laptop crashes at email #37?

Nothing needs to be manually calculated.

Run:

python send.py --send

again.

The script reads:

results.csv

and skips contacts already marked:

SENT

Then it continues with the next unsent contact.

1  SENT ─┐
2  SENT  │
3  SENT  │
...      │
37 SENT ─┘
38  ← NEXT
39
40
...

⚠️ Do not delete results.csv

It is the campaign's memory.

If you delete it, the script no longer knows which contacts were previously sent.

📊 Understanding results.csv

Typical columns:

Column

Meaning

timestamp

When the attempt happened

source_line

Original CSV row

name

HR contact

email

Recipient

company

Company

status

SENT or FAILED

error

Error returned during failure

Important

SENT means the program successfully submitted the message to Gmail.

It does not guarantee that:

the recipient opened it

the message reached the inbox

the message was not later bounced

🆕 New HR CSV / New Campaign

If you have a completely new list:

Stop the old campaign.

Back up the old results.csv.

Replace contacts.csv.

Run:

python send.py --check

Preview:

python send.py --preview

Test:

python send.py --test

Start:

python send.py --send

<details>
<summary><strong>⚠️ Important: old results.csv</strong></summary>

Do not blindly reuse an old results.csv with an unrelated contact list.

The results file is the history for the campaign it belongs to.

Back it up before starting a genuinely new campaign.

</details>

🧯 Troubleshooting

<details>
<summary><strong>❌ `.env` credentials missing</strong></summary>

Check that .env exists in the project root.

It should contain:

EMAIL_ADDRESS=...
EMAIL_PASSWORD=...
TEST_EMAIL=...

Do not paste the values publicly.

</details>

<details>
<summary><strong>❌ Gmail authentication failed</strong></summary>

Check:

Gmail address.

App Password.

App Password has not been revoked.

.env is in the project root.

You are using an App Password, not the normal Gmail password.

</details>

<details>
<summary><strong>❌ Resume not found</strong></summary>

Make sure:

Harsh Selokar.pdf

exists in the project root.

</details>

<details>
<summary><strong>❌ Cleaned contacts not found</strong></summary>

Run:

python send.py --check

first.

</details>

<details>
<summary><strong>❌ Campaign stopped unexpectedly</strong></summary>

Do not delete the output files.

Check:

output/results.csv

Then run:

python send.py --send

again.

</details>

🔄 Complete Workflow

flowchart TD
    A[contacts.csv] --> B[python send.py --check]
    B --> C[cleaned_contacts.csv]
    C --> D[python send.py --preview]
    D --> E{Preview looks correct?}
    E -- No --> F[Edit template.txt]
    F --> D
    E -- Yes --> G[python send.py --test]
    G --> H{Test email correct?}
    H -- No --> I[Fix template/config]
    I --> D
    H -- Yes --> J[python send.py --send]
    J --> K[One email at a time]
    K --> L[results.csv]
    L --> M{Already SENT?}
    M -- Yes --> N[Skip]
    M -- No --> O[Send]
    O --> L
    N --> P[Next contact]
    O --> P

🧾 Daily Operator Checklist

Use this if you forget what to do.

First setup

.env exists

Gmail App Password works

Resume exists

contacts.csv exists

template.txt exists

Before a campaign

Run python send.py --check

Run python send.py --preview

Check the preview

Run python send.py --test

Check the real test email

Confirm resume attachment

Start

Run python send.py --send

Type START

Let the campaign run

Do not delete results.csv

Next day

Run python send.py --send

The script resumes automatically

🧠 The Idiot-Proof Version

If you only remember four commands, remember these:

# 1. Clean
python send.py --check

# 2. Preview
python send.py --preview

# 3. Test
python send.py --test

# 4. Send
python send.py --send

Never skip this order:

CHECK
  ↓
PREVIEW
  ↓
TEST
  ↓
SEND

And remember:

results.csv is the memory of the campaign. Don't delete it.

🔒 Final Safety Rules

Never expose your Gmail App Password.

Never commit .env.

Never delete results.csv during an active campaign.

Always preview after changing the template.

Always test after changing Gmail/configuration.

Send one recipient per email.

Do not repeatedly retry Gmail rate-limit errors.

Keep the resume filename consistent with the script.

Back up campaign results before starting a completely new campaign.