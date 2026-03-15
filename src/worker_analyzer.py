import json
import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

# Initialize Anthropic client
client = Anthropic()

# Load the worker system prompt
with open("prompts/worker_system_prompt.md", "r") as f:
    worker_system_prompt = f.read()

# Load test cases
with open("data/test_cases.json", "r") as f:
    test_data = json.load(f)


def analyze_bug(case_id):
    """
    Use Worker Claude to analyze a bug and produce a solution.

    Args:
        case_id: The test case ID (e.g., 'BUG_001')

    Returns:
        Worker's analysis/solution as a string
    """

    # Find the matching test case
    test_case = None
    for case in test_data["test_cases"]:
        if case["case_id"] == case_id:
            test_case = case
            break

    if not test_case:
        print(f"❌ Test case {case_id} not found")
        return None

    # Build the bug analysis prompt
    bug_prompt = f"""Please analyze the following bug report a provide a comprehensive solution:

**Bug ID:** {test_case['case_id']}
**Title:** {test_case['title']}

**Description:**
{test_case['description']}

**Environment Constraints:**
- Operating Systems: {', '.join(test_case['environment_constraints'].get('os', ['Any']))}
- Language: {test_case['repo_context']['language']}
- Framework/Library: {test_case['repo_context'].get('framework', 'N/A')}
- Version: {test_case['repo_context'].get('version', 'N/A')}

Please follow the analysis framework and provide a thorough solution."""

    # Call the Worker Claude
    print(f"\n🔧 Worker analyzing {case_id}...")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        system=worker_system_prompt,
        messages=[{"role": "user", "content": bug_prompt}],
    )

    # Extract the response
    worker_response = response.content[0].text
    return worker_response


def run_worker_analysis():
    """Analyze all test cases and save Worker responses."""

    print('' * 60)
    print("🔧 LLM Worker Bug Analysis Suite")
    print("=" * 60)

    worker_responses = {}

    for test_case in test_data["test_cases"]:
        case_id = test_case["case_id"]
        
        # Get Worker analysis
        analysis = analyze_bug(case_id)
        
        if analysis:
            worker_responses[case_id] = {
                "title": test_case["title"],
                "worker_analysis": analysis
            }
            
            # Print summary
            print(f"\n✅ {case_id}: Analysis complete")
            print(f"   Response length: {len(analysis)} characters")

    # Save Worker responses
    output_path = "results/worker_responses.json"
    with open(output_path, "w") as f:
        json.dump(worker_responses, f, indent=2)

    print(f"\n\n📊 Worker analysis complete! Responses saved to {output_path}")
    print(f"Total cases analyzed: {len(worker_responses)}")


if __name__ == "__main__":
    run_worker_analysis()
