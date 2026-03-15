import json
import os
from dotenv import load_dotenv

load_dotenv()

# Load the test cases
with open("data/test_cases.json", "r") as f:
    data = json.load(f)

print("✅ JSON is valid!")
print(f"\n📊 Dataset Summary:")
print(f"   Total test cases: {len(data['test_cases'])}")

for case in data['test_cases']:
    print(f"\n   {case['case_id']}: {case['title']}")
    print(f"      Difficulty: {case['difficulty']}")
    print(f"      Failure modes: {', '.join(case['failure_modes'])}")
    print(f"      Language: {case['repo_context']['language']}")

print("\n🎉 Dataset is ready for evaluation!")
