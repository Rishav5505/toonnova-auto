"""Run ONCE on your own computer. Needs client_secret.json in this folder. Creates token.json."""
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
Path("token.json").write_text(creds.to_json())
print("token.json ready. Put its contents in the GitHub secret YT_TOKEN, then delete it.")
