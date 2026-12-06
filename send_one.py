
import os
import csv
import ssl
import smtplib
from pathlib import Path
from datetime import datetime
from email.message import EmailMessage

from dotenv import load_dotenv
from openpyxl import load_workbook


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "").strip()
GMAIL_APP_PASSWORD = os.getenv(
    "GMAIL_APP_PASSWORD", ""
).replace(" ", "").strip()

EXCEL_FILE = BASE / "AI_Cybersecurity_Email_Lists.xlsx"
LOG_FILE = BASE / "send_log.csv"


# ==========================================
# 2. FIND RESUMES
# ==========================================

def find_resume(prefix):
    matches = [
        f for f in BASE.iterdir()
        if f.is_file()
        and f.suffix.lower() == ".pdf"
        and f.name.casefold().startswith(prefix.casefold())
    ]

    if len(matches) != 1:
        raise SystemExit(
            f"Expected exactly one PDF starting with "
            f"'{prefix}', but found {len(matches)}."
        )

    return matches[0]


AI_RESUME = find_resume("AI_Resume")
CS_RESUME = find_resume("CS_Krishna")


# ==========================================
# 3. EMAIL CONTENT
# ==========================================

AI_SUBJECT = "Application Inquiry – Entry-Level AI Opportunities"

CS_SUBJECT = "Application Inquiry – Entry-Level Cybersecurity Opportunities"

AI_BODY = """Dear Hiring Team,

I hope you are doing well.

I am Mamidala Venkata Krishna, a Computer Science and Cyber Security graduate from CMR Technical Campus.

I have a foundation in Python, AI/ML, Generative AI and automation, along with hands-on project experience. I am interested in suitable entry-level AI opportunities at your organization.

I have attached my AI-focused resume for your consideration. I would appreciate it if you could direct me to relevant openings for fresh graduates.

Thank you for your time.

Kind regards,
Mamidala Venkata Krishna
Phone: +91 7799777387
Email: m.venkatakrishnaa05@gmail.com
LinkedIn: https://linkedin.com/in/m-venkat-krishna-968827259
"""

CS_BODY = """Dear Hiring Team,

I hope you are doing well.

I am Mamidala Venkata Krishna, a Computer Science and Cyber Security graduate from CMR Technical Campus.

I have practical exposure to cybersecurity, vulnerability assessment, penetration testing, network analysis and threat intelligence through projects and internship experience.

I am interested in suitable entry-level Cybersecurity opportunities at your organization.

I have attached my Cybersecurity-focused resume for your consideration. I would appreciate it if you could direct me to relevant openings for fresh graduates.

Thank you for your time.

Kind regards,
Mamidala Venkata Krishna
Phone: +91 7799777387
Email: m.venkatakrishnaa05@gmail.com
LinkedIn: https://linkedin.com/in/m-venkat-krishna-968827259
"""


# ==========================================
# 4. VALIDATE SETUP
# ==========================================

if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
    raise SystemExit("Gmail credentials are missing from .env")

if len(GMAIL_APP_PASSWORD) != 16:
    raise SystemExit("Check the Gmail App Password in .env")

if not EXCEL_FILE.exists():
    raise SystemExit(f"Workbook not found: {EXCEL_FILE.name}")


# ==========================================
# 5. LOAD SENT HISTORY
# ==========================================

sent_before = set()

if LOG_FILE.exists():
    with open(LOG_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row.get("Status", "").upper() == "SENT":
                key = (
                    row.get("Category", "").strip().lower(),
                    row.get("Email", "").strip().lower()
                )
                sent_before.add(key)


# ==========================================
# 6. READ BOTH RECIPIENT SHEETS
# ==========================================

def load_contacts(sheet_name, category, resume, subject, body):
    workbook = load_workbook(EXCEL_FILE, data_only=True)

    if sheet_name not in workbook.sheetnames:
        raise SystemExit(f"Missing sheet: {sheet_name}")

    sheet = workbook[sheet_name]
    headers = [str(c.value).strip() if c.value else "" for c in sheet[1]]

    required = ["Company", "Email ID", "Review status"]

    for col in required:
        if col not in headers:
            raise SystemExit(
                f"Missing column '{col}' in sheet '{sheet_name}'"
            )

    company_col = headers.index("Company")
    email_col = headers.index("Email ID")
    status_col = headers.index("Review status")

    contacts = []
    seen = set()

    for row in sheet.iter_rows(min_row=2, values_only=True):
        company = str(row[company_col] or "").strip()
        email = str(row[email_col] or "").strip()
        review_status = str(row[status_col] or "").strip().lower()

        if review_status != "verified":
            continue

        if "@" not in email or "." not in email.split("@")[-1]:
            continue

        key = (category.lower(), email.lower())

        if email.lower() == GMAIL_ADDRESS.lower():
            continue

        if key in sent_before or key in seen:
            continue

        seen.add(key)

        contacts.append({
            "category": category,
            "company": company,
            "email": email,
            "resume": resume,
            "subject": subject,
            "body": body
        })

    workbook.close()
    return contacts


ai_contacts = load_contacts(
    "AI recipients", "AI",
    AI_RESUME, AI_SUBJECT, AI_BODY
)

cs_contacts = load_contacts(
    "Cybersecurity recipients", "Cybersecurity",
    CS_RESUME, CS_SUBJECT, CS_BODY
)

all_contacts = ai_contacts + cs_contacts


# ==========================================
# 7. PREVIEW THE COMPLETE BATCH
# ==========================================

print("\n========================================")
print("          HR OUTREACH BATCH SENDER")
print("========================================")

print(f"\nAI recipients available: {len(ai_contacts)}")
print(f"AI resume: {AI_RESUME.name}")

print(f"\nCybersecurity recipients available: {len(cs_contacts)}")
print(f"Cybersecurity resume: {CS_RESUME.name}")

print(f"\nTOTAL EMAILS TO SEND: {len(all_contacts)}")

if not all_contacts:
    raise SystemExit("\nNo eligible unsent contacts found.")

print("\n--------------- RECIPIENTS -------------")

for index, item in enumerate(all_contacts, start=1):
    print(
        f"{index}. [{item['category']}] "
        f"{item['company']} — {item['email']}"
    )
    print(f"   Attachment: {item['resume'].name}")

print("----------------------------------------")

print("\nEach recruiter will receive a separate email.")
print("AI recruiters receive only the AI resume.")
print("Cybersecurity recruiters receive only the CS resume.")

print("\nIMPORTANT: Check that every address is a legitimate")
print("recruitment contact before proceeding.")

confirmation = input(
    "\nType SEND ALL to start the batch, or anything else to cancel: "
).strip()

if confirmation != "SEND ALL":
    raise SystemExit("\nCancelled. No batch emails were sent.")


# ==========================================
# 8. SAVE EACH RESULT IMMEDIATELY
# ==========================================

def save_result(item, status, details):
    new_log = not LOG_FILE.exists()

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if new_log:
            writer.writerow([
                "Date", "Category", "Company",
                "Email", "Resume", "Status", "Details"
            ])

        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            item["category"],
            item["company"],
            item["email"],
            item["resume"].name,
            status,
            details
        ])


# ==========================================
# 9. SEND ALL EMAILS INDIVIDUALLY
# ==========================================

success_count = 0
failed_count = 0

context = ssl.create_default_context()

try:
    print("\nConnecting to Gmail SMTP...")

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()

        print("Authenticating...")
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)

        print("\nStarting batch...\n")

        for index, item in enumerate(all_contacts, start=1):
            message = EmailMessage()

            message["From"] = GMAIL_ADDRESS
            message["To"] = item["email"]
            message["Subject"] = item["subject"]

            # Personalize the message with the company name.
            body = item["body"].replace(
                "Dear Hiring Team,",
                f"Dear {item['company']} Hiring Team,"
                if item["company"]
                else "Dear Hiring Team,"
            )

            message.set_content(body)

            with open(item["resume"], "rb") as pdf:
                message.add_attachment(
                    pdf.read(),
                    maintype="application",
                    subtype="pdf",
                    filename=item["resume"].name
                )

            print(
                f"[{index}/{len(all_contacts)}] "
                f"{item['category']} → {item['email']}"
            )

            try:
                refused = server.send_message(message)

                if refused:
                    details = f"Recipient refused: {refused}"
                    save_result(item, "FAILED", details)
                    failed_count += 1
                    print("   FAILED:", details)
                else:
                    save_result(
                        item,
                        "SENT",
                        "Accepted by Gmail SMTP"
                    )
                    success_count += 1
                    print("   Gmail accepted the message.")

            except (smtplib.SMTPException, OSError) as error:
                details = f"{type(error).__name__}: {error}"
                save_result(item, "FAILED", details)
                failed_count += 1
                print("   FAILED:", details)

                # Stop if the SMTP connection is no longer usable.
                if not server.noop()[0] == 250:
                    print("SMTP connection lost. Stopping batch.")
                    break

except (smtplib.SMTPException, OSError, ssl.SSLError) as error:
    print("\nCould not complete the SMTP session.")
    print(f"{type(error).__name__}: {error}")


# ==========================================
# 10. FINAL REPORT
# ==========================================

print("\n========================================")
print("               BATCH REPORT")
print("========================================")
print("AI recipients in this batch:", len(ai_contacts))
print("Cybersecurity recipients in this batch:", len(cs_contacts))
print("Gmail accepted:", success_count)
print("Failed:", failed_count)
print("History file:", LOG_FILE.name)
print("\nGmail acceptance does not guarantee Inbox delivery.")
print("========================================")
