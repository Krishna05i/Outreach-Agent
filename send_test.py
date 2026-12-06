
import os
import socket
import smtplib
import ssl
from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv

# Load Gmail credentials
load_dotenv()

GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "").strip()
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "").strip()

# Resume location
RESUME_PATH = Path(__file__).parent / "AIML.pdf"

if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
    raise SystemExit("ERROR: Gmail credentials missing in .env")

if len(GMAIL_APP_PASSWORD) != 16:
    raise SystemExit("ERROR: Check your Gmail app password.")

if not RESUME_PATH.exists():
    raise SystemExit("ERROR: AIML.pdf not found in project folder.")

# Force IPv4
original_getaddrinfo = socket.getaddrinfo

def ipv4_only(host, port, family=0, type=0, proto=0, flags=0):
    return original_getaddrinfo(
        host, port, socket.AF_INET, type, proto, flags
    )

socket.getaddrinfo = ipv4_only

# Prepare professional cold email
message = EmailMessage()
message["Subject"] = (
    "Application Inquiry – Entry-Level Opportunities | "
    "Computer Science & Cyber Security"
)
message["From"] = GMAIL_ADDRESS
message["To"] = GMAIL_ADDRESS

message.set_content("""Dear Hiring Team,

I hope this email finds you well.

I am writing to express my interest in exploring entry-level career opportunities within your organization.

I am Mamidala Venkata Krishna, a Computer Science and Cyber Security graduate from CMR Technical Campus. I have a technical foundation in Java, Python, SQL, Cybersecurity, and AI/ML, along with hands-on experience through academic and practical projects.

I am keen to begin my professional career in an environment where I can apply my technical skills, contribute to organizational goals, and continuously develop as a technology professional.

I would appreciate it if you could let me know whether there are any current or upcoming opportunities suitable for fresh graduates in your organization. I would be grateful if you could consider my profile for relevant openings or direct me to the appropriate recruitment contact.

For your reference, I have attached my resume for your consideration.

Thank you for your time and consideration. I look forward to hearing from you.

Kind regards,

Mamidala Venkata Krishna
Phone: +91 7799777387
Email: m.venkatakrishnaa05@gmail.com
LinkedIn: https://linkedin.com/in/m-venkat-krishna-968827259
""")

# Attach resume
with open(RESUME_PATH, "rb") as resume:
    message.add_attachment(
        resume.read(),
        maintype="application",
        subtype="pdf",
        filename="Mamidala_Venkata_Krishna_Resume.pdf"
    )

print("Connecting to Gmail...")

try:
    context = ssl.create_default_context()

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()

        print("Authenticating...")
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)

        print("Sending sample cold email to your own address...")
        server.send_message(message)

    print("\nSUCCESS: Professional sample email sent!")
    print("Recipient:", GMAIL_ADDRESS)
    print("Attachment: AIML.pdf")

except smtplib.SMTPAuthenticationError:
    print("Gmail authentication failed. Check your app password.")

except (smtplib.SMTPException, OSError, ssl.SSLError) as error:
    print("Email sending failed:", type(error).__name__, str(error))
