import os
from dotenv import load_dotenv
from anthropic import Anthropic

# Load .env file
load_dotenv()

# Load API key from environment
api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    print("❌ ERROR: ANTHROPIC_API_KEY not found in .env")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Files in current directory: {os.listdir('.')}")
    exit(1)

print("✅ API key loaded successfully")

# Initialize the Anthropic client
client = Anthropic()

# Make a test API call
print("\n🚀 Making a test API call to Claude...")

message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Say 'Setup verified!' in one sentence."}
    ],
)

response_text = message.content[0].text
print(f"\n✅ Claude responded: {response_text}")
print("\n🎉 Step 1 is complete! Your environment is set up correctly.")
