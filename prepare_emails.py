
import re
from pathlib import Path
from email.message import EmailMessage
from openpyxl import load_workbook

BASE = Path(__file__).resolve().parent
EXCEL = BASE / "AI_Cybersecurity_Email_Lists.xlsx"
DRAFTS = BASE / "email_drafts"

def find_pdf(pattern):
    matches = list(BASE.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"PDF not found: {pattern}")
    return matches[0]

AI_RESUME = find_pdf("AI_Resume*.pdf")
CS_RESUME = find_pdf("CS_Krishna*Resume*.pdf")

AI_SUBJECT = "Application Inquiry – AI/ML Opportunities | Fresh Graduate"

CS_SUBJECT = "Application Inquiry – Cybersecurity Opportunities | Fresh Graduate"

AI_BODY = """Dear Hiring Team,

I hope you are doing well.

I am Mamidala Venkata Krishna, a Computer Science and Cyber Security graduate from CMR Technical Campus.

I have a foundation in Python, AI/ML, Generative AI and automation, along with hands-on project experience. I am interested in entry-level AI/ML opportunities at your organization.

I have attached my AI-focused resume for your consideration. Please let me know if there are suitable openings for fresh graduates.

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

I am interested in entry-level Cybersecurity opportunities at your organization.

I have attached my Cybersecurity-focused resume for your consideration. Please let me know if there are suitable openings for fresh graduates.

Thank you for your time.

Kind regards,
Mamidala Venkata Krishna
Phone: +91 7799777387
Email: m.venkatakrishnaa05@gmail.com
LinkedIn: https://linkedin.com/in/m-venkat-krishna-968827259
"""

def create_draft(company, recipient, subject, body, resume):
    msg = EmailMessage()
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    with open(resume, "rb") as file:
        msg.add_attachment(
            file.read(),
            maintype="application",
            subtype="pdf",
            filename=resume.name
        )

    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", company)
    safe_email = recipient.replace("@", "_at_").replace(".", "_")
    path = DRAFTS / f"{safe_name}_{safe_email}.eml"
    path.write_bytes(msg.as_bytes())
    return path

def process_sheet(sheet_name, subject, body, resume):
    sheet = workbook[sheet_name]
    headers = [cell.value for cell in sheet[1]]
    email_col = headers.index("Email ID")
    company_col = headers.index("Company")
    status_col = headers.index("Review status")

    count = 0

    for row in sheet.iter_rows(min_row=2):
        company = str(row[company_col].value or "").strip()
        recipient = str(row[email_col].value or "").strip()
        status = str(row[status_col].value or "").strip().lower()

        if not recipient or "@" not in recipient:
            continue

        if status != "verified":
            print(f"SKIPPED (not verified): {company} — {recipient}")
            continue

        path = create_draft(company, recipient, subject, body, resume)
        print(f"Draft created: {path.name}")
        count += 1

    return count

if not EXCEL.exists():
    raise FileNotFoundError(f"Excel file not found: {EXCEL}")

DRAFTS.mkdir(exist_ok=True)
workbook = load_workbook(EXCEL, data_only=True)

print("\nHR OUTREACH — DRAFT PREPARATION")
print("Only contacts marked VERIFIED will be prepared.")
print("No emails will be sent automatically.\n")

ai_count = process_sheet(
    "AI recipients", AI_SUBJECT, AI_BODY, AI_RESUME
)

cs_count = process_sheet(
    "Cybersecurity recipients", CS_SUBJECT, CS_BODY, CS_RESUME
)

print("\n--------------------------------")
print("Draft preparation completed.")
print("AI drafts:", ai_count)
print("Cybersecurity drafts:", cs_count)
print("Draft folder:", DRAFTS)
print("--------------------------------")
