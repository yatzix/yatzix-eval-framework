import os
os.environ['ANTHROPIC_API_KEY'] = open('.env').read().split('=')[1].strip()

from anthropic import Anthropic

client = Anthropic()

try:
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=50,
        messages=[{"role": "user", "content": "Say 'works' in one word."}]
    )
    print(f"✅ claude-sonnet-4-20250514 WORKS!")
    print(f"Response: {response.content[0].text}")
except Exception as e:
    print(f"Full error: {e}")
