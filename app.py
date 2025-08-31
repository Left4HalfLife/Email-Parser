# Imports


# Fixed and refactored code
import msal
import requests
import sys
import os
import re
from dotenv import load_dotenv


load_dotenv()
CLIENT_ID = os.environ.get("AZURE_CLIENT_ID")
TENANT_ID = os.environ.get("AZURE_TENANT_ID")
CLIENT_SECRET = os.environ.get("AZURE_CLIENT_SECRET")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES = ["https://graph.microsoft.com/.default"]  # Use .default for client credentials flow
TARGET_USER_EMAIL = os.environ.get("TARGET_USER_EMAIL")

VARIABLES_PATTERN = os.environ.get("VARIABLES_PATTERN")
FROM_ADDRESS = os.environ.get("FROM_ADDRESS", "").strip()

# Parse VARIABLES_PATTERN
if not VARIABLES_PATTERN:
	print("VARIABLES_PATTERN environment variable not set.")
	sys.exit(1)
pattern_parts = [p.strip() for p in VARIABLES_PATTERN.split(",") if p.strip()]
if not pattern_parts or not pattern_parts[0]:
	print("VARIABLES_PATTERN must have at least one value for the initial filter.")
	sys.exit(1)
SUBJECT_PATTERN = pattern_parts[0]
VARIABLE_NAMES = pattern_parts[1:]  # The rest are variable names

def acquire_token():
	app = msal.ConfidentialClientApplication(
		CLIENT_ID,
		authority=AUTHORITY,
		client_credential=CLIENT_SECRET
	)
	result = app.acquire_token_for_client(scopes=SCOPES)
	if "access_token" in result:
		return result["access_token"]
	else:
		print("Failed to acquire token:", result.get("error_description"))
		sys.exit(1)

def get_emails(access_token):
	if not TARGET_USER_EMAIL:
		print("TARGET_USER_EMAIL environment variable not set.")
		sys.exit(1)
	headers = {"Authorization": f"Bearer {access_token}"}
	endpoint = f"https://graph.microsoft.com/v1.0/users/{TARGET_USER_EMAIL}/messages?$top=10"
	response = requests.get(endpoint, headers=headers)
	if response.status_code == 200:
		return response.json().get("value", [])
	else:
		print("Failed to fetch emails:", response.text)
		return []

def filter_emails(emails, pattern):
	def get_first_bracketed_value(subject):
		match = re.match(r"\[(.*?)\]", subject)
		if match:
			return match.group(1)
		return None

	def from_address_matches(mail):
		if not FROM_ADDRESS:
			return True
		sender = mail.get('from', {}).get('emailAddress', {}).get('address', '').lower()
		return sender == FROM_ADDRESS.lower()

	return [mail for mail in emails if get_first_bracketed_value(mail.get('subject', '')) == pattern and from_address_matches(mail)]

def extract_variables(subject):
	parts = re.findall(r"\[(.*?)\]", subject)
	variables = {}
	# Dynamically assign variable names from VARIABLES_PATTERN, fallback to index if not enough names
	for idx, value in enumerate(parts):
		if idx < len(VARIABLE_NAMES):
			var_name = VARIABLE_NAMES[idx].strip().lower().replace('-', '_')
		else:
			var_name = f"var_{idx+1}"
		variables[var_name] = value
	return variables

def output_email(i, mail, variables):
	print(f"Email {i}:")
	print(f"  Subject: {mail.get('subject', '')}")
	print(f"  From: {mail.get('from', {}).get('emailAddress', {}).get('address')}")
	print(f"  Received: {mail.get('receivedDateTime')}")
	for k, v in variables.items():
		print(f"  {k}: {v}")
	print()

def main():
	token = acquire_token()
	emails = get_emails(token)
	filtered = filter_emails(emails, SUBJECT_PATTERN)
	print(f"\nFiltered emails with pattern '{SUBJECT_PATTERN}':")
	for i, mail in enumerate(filtered, 1):
		variables = extract_variables(mail.get('subject', ''))
		output_email(i, mail, variables)

if __name__ == "__main__":
	main()
