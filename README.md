# HR Outreach Agent — Test Mode

This first version sends **one test email to an address you enter**. It does not load the HR contact list and contains no bulk-send function.

## 1. Files to place in this folder

- `send_test.py` (included)
- `AIML.pdf` (your resume; copy it into this folder)
- `credentials.json` (your Google OAuth Desktop App client file; you download this yourself)

Do not share `credentials.json` or `token.json`. Keep them private.

## 2. Create Google OAuth credentials

1. Open https://console.cloud.google.com/
2. Create/select a Google Cloud project.
3. Enable **Gmail API** for that project.
4. Configure the OAuth consent screen. If the app is in Testing mode, add your own Gmail address as a test user.
5. Create an OAuth Client ID of type **Desktop app**.
6. Download the JSON file and save it in this project folder as `credentials.json`.

Google may require additional consent-screen configuration depending on your account and whether the app remains in Testing mode.

## 3. Install dependencies (Windows PowerShell)

```powershell
cd "$HOME\HR-Outreach-Agent"
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Put your resume in the folder

Copy `AIML.pdf` into this folder.

## 5. Run the test

```powershell
python send_test.py
```

Enter your own Gmail address and type `SEND TEST` only after checking it carefully. A browser window will open for Google sign-in and permission approval. The program requests Gmail send permission only.

## 6. Verify

Check that:
- the message arrived in your inbox (also check Spam);
- the subject begins with `[TEST]`;
- the resume PDF is attached and opens correctly;
- your name, phone, email, and LinkedIn details are correct.

This test project does not send to HR contacts. A future campaign should only use relevant, appropriately sourced contacts, comply with applicable laws and provider rules, include a clear way to opt out, and be reviewed before any sending.
