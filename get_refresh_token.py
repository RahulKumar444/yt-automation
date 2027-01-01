"""Run once locally to obtain GOOGLE_REFRESH_TOKEN."""
import json
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# Download client_secret.json from Google Cloud Console -> Credentials
flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=8765, access_type="offline", prompt="consent")
print("\nSave this as GOOGLE_REFRESH_TOKEN in your host's environment variables:")
print(creds.refresh_token)
