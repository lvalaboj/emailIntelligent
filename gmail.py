import os.path
import anthropic
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
client = anthropic.Anthropic()

def get_gmail_service():
  flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
  creds = flow.run_local_server(port=0)
  return build('gmail', 'v1', credentials=creds)

def get_recent_emails(max_emails=5):
  service = get_gmail_service()
  results = service.users().messages().list(userId='me', maxResults=max_emails).execute()
  messages = results.get('messages', [])
  snippets = []
  for msg in messages:
    msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
    snippets.append(msg_data.get('snippet', ''))
  return snippets
  
def summarize_with_claude(snippets):
  combined = "\n\n".join(snippets)
  response = client.messages.create(
    model="clause-3-sonnet-20240229",
    max_tokens=300,
    messages=[{
        "role": "user",
        "content": f"Summarize the following emails in 5 words\n{combined}"
              }]
  )
  return response.content[0].text

def main():
  emails = get_recent_emails()
  summary = summarize_with_claude(emails)
  print("Email Summar:\n", summary)

if __name__ == "__main__":
  main()
