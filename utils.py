import pdfplumber
import io
import re
import resend
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

# Load the environment variables (API Key)
load_dotenv()
resend.api_key = os.getenv("RESEND_API_KEY")

def parse_pdf_in_memory(file_bytes: bytes) -> str:
    """
    Parses a PDF byte stream to find a renewal date.
    Uses multiple regex patterns to handle different insurance formatting.
    """
    # Pattern 1: MM/DD/YYYY or MM-DD-YYYY
    # Pattern 2: YYYY/MM/DD or YYYY-MM-DD
    # Pattern 3: Text based like March 9, 2026
    patterns = [
        re.compile(r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b'),
        re.compile(r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b'),
        re.compile(r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}', re.IGNORECASE)
    ]
    
    extracted_date = None
    
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    # DEBUG: This prints the raw text to your terminal so you can see why it might fail
                    print("\n--- START PDF TEXT LAYER ---")
                    print(text)
                    print("--- END PDF TEXT LAYER ---\n")
                    
                    for pattern in patterns:
                        matches = pattern.findall(text)
                        if matches:
                            # We take the first match that looks like a date
                            extracted_date = matches[0]
                            print(f"DEBUG: Found potential date: {extracted_date}")
                            return extracted_date 
    except Exception as e:
        print(f"Parsing Error: {e}")
        
    return None

def generate_magic_link_token():
    """Generates a unique ID for the magic link login."""
    return str(uuid.uuid4())

def send_magic_link(email: str, token: str):
    """Fires the email via Resend API."""
    # Since we are local, we point to localhost. On Heroku, this would be your app URL.
    magic_link = f"http://localhost:8000/auth/{token}"
    
    params = {
        "from": "onboarding@resend.dev", # Must stay this for Resend free tier
        "to": [email],
        "subject": "Your MyInsurance Access Link",
        "html": f"""
            <div style="font-family: sans-serif; background-color: #0f172a; color: #f8fafc; padding: 40px; border-radius: 12px; max-width: 500px; margin: auto;">
                <h1 style="color: #2dd4bf; text-align: center;">MyInsurance</h1>
                <p style="font-size: 16px; line-height: 1.5;">Your policy has been processed. We've extracted your renewal date and the document has been purged from our memory.</p>
                <div style="text-align: center; margin-top: 30px;">
                    <a href="{magic_link}" style="background-color: #2dd4bf; color: #0f172a; padding: 14px 28px; text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px;">Enter Your Vault</a>
                </div>
                <p style="font-size: 12px; color: #64748b; margin-top: 30px; text-align: center;">Security: This link is unique to your session.</p>
            </div>
        """,
    }
    
    try:
        print(f"DEBUG: Attempting to send email to {email}...")
        resend.Emails.send(params)
        print("DEBUG: Email sent successfully via Resend.")
    except Exception as e:
        print(f"Resend API Error: {e}")