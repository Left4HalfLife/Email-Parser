# Email Parser

This application connects to Microsoft Graph to retrieve emails for a specified user, filters them by subject and (optionally) sender, and extracts variables from the subject line based on a configurable pattern.

## Features
- Authenticates using Azure AD client credentials.
- Retrieves emails from a target user's mailbox.
- Filters emails by the first value in square brackets in the subject (e.g., `[Application][Alert][Sydney Office]`).
- Optionally filters emails by sender address if `FROM_ADDRESS` is set.
- Dynamically extracts variables from the subject line using the pattern defined in `.env`.

## Setup
1. Clone the repository and install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project root with the following content (replace with your values):
   ```ini
   AZURE_CLIENT_ID="your-azure-client-id"
   AZURE_TENANT_ID="your-azure-tenant-id"
   AZURE_CLIENT_SECRET="your-azure-client-secret"
   TARGET_USER_EMAIL="user@domain.com"
   VARIABLES_PATTERN="source,action,location"
   FROM_ADDRESS="optional.sender@domain.com"  # Leave blank to ignore sender filtering
   ```
   - `VARIABLES_PATTERN`: Comma-separated. The first value is the subject filter (e.g., `Source`), the rest are variable names for each bracketed value in the subject.
   - `FROM_ADDRESS`: (Optional) Only process emails from this address. Leave blank to disable.

## Usage
Run the script:
```sh
python app.py
```

The script will print filtered emails and extracted variables to the console.
