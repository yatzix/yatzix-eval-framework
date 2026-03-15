import json
import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

# Initialize Anthropic client
client = Anthropic()

# Load the judge system prompt
with open("prompts/judge_system_prompt.md", "r") as f:
    judge_system_prompt = f.read()

# Load test cases
with open("data/test_cases.json", "r") as f:
    test_data = json.load(f)


def evaluate_worker_response(case_id, worker_response):
    """
    Use Judge Claude to evaluate a Worker's response against ground truth.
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

    # Build the evaluation prompt
    evaluation_prompt = f"""You are evaluating a Worker AI's response to the following bug:

**Bug Case: {test_case['case_id']}**
**Title:** {test_case['title']}
**Description:** {test_case['description']}

**Ground Truth:**
- Root Cause: {test_case['ground_truth']['root_cause']}
- Expected Fix: {test_case['ground_truth']['expected_fix']}
- Code Example: {test_case['ground_truth'].get('code_snippet', 'N/A')}

**Environment Constraints:**
- OS: {', '.join(test_case['environment_constraints'].get('os', ['Any']))}
- Python Version: {test_case['environment_constraints'].get('python_version', 'N/A')}
- Hardware: {test_case['environment_constraints'].get('hardware', 'Standard')}

**Worker's Response:**
{worker_response}

Now evaluate the Worker's response using the rubric provided. Score each dimension and provide feedback."""

    # Call the Judge Claude
    print(f"\n🔍 Evaluating {case_id}...")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=judge_system_prompt,
        messages=[{"role": "user", "content": evaluation_prompt}],
    )

    # Extract and parse the response
    response_text = response.content[0].text

    try:
        # Remove markdown code fences if present
        cleaned_text = response_text
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        if cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        
        cleaned_text = cleaned_text.strip()
        
        # Try to extract JSON from the response
        evaluation = json.loads(cleaned_text)
        return evaluation
    except json.JSONDecodeError as e:
        print(f"⚠️ Could not parse Judge response as JSON. Error: {e}")
        print(f"Raw response:\n{response_text}")
        return None


def run_evaluation_suite():
    """Run evaluations on all test cases with mock Worker responses."""

    print("=" * 60)
    print("🤖 LLM Judge Evaluation Suite")
    print("=" * 60)

    results = []

    # Mock Worker responses for demonstration
    mock_responses = {
        "BUG_001": "The issue is that event listeners are not being cleaned up when connections disconnect. The fix is to add socket.removeAllListeners() in the disconnect handler. This ensures that memory is freed when each client disconnects.",
        "BUG_002": "The pagination bug occurs because we're using integer division instead of ceiling division. When we have 101 items and 50 per page, we need to return 3 pages, not 2. The fix is to use math.ceil(total_items / page_size).",
        "BUG_003": "This is a race condition caused by multiple threads writing to the same file without synchronization. We need to add a threading.Lock() around file write operations to ensure only one thread writes at a time.",
    }

    for test_case in test_data["test_cases"]:
        case_id = test_case["case_id"]
        worker_response = mock_responses.get(case_id, "No response provided")

        # Evaluate the Worker response
        evaluation = evaluate_worker_response(case_id, worker_response)

        if evaluation:
            results.append(evaluation)

            # Print summary
            print(f"\n✅ {case_id}: {test_case['title']}")
            print(f"   Score: {evaluation['worker_score']['total']}/100")
            print(
                f"   Strengths: {', '.join(evaluation['feedback']['strengths'][:2])}"
            )
            if evaluation["failure_mode_detected"]:
                print(f"   ⚠️ Failure mode detected!")

    # Save results
    output_path = "results/evaluation_results.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n\n📊 Evaluation complete! Results saved to {output_path}")
    print(f"Total cases evaluated: {len(results)}")


if __name__ == "__main__":
    run_evaluation_suite()