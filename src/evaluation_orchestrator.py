import json
import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

# Initialize Anthropic client
client = Anthropic()

# Load system prompts
with open("prompts/worker_system_prompt.md", "r") as f:
    worker_system_prompt = f.read()

with open("prompts/judge_system_prompt.md", "r") as f:
    judge_system_prompt = f.read()

# Load test cases
with open("data/test_cases.json", "r") as f:
    test_data = json.load(f)


def analyze_bug(case_id):
    """Worker analyzes a bug and produces a solution."""
    
    test_case = None
    for case in test_data["test_cases"]:
        if case["case_id"] == case_id:
            test_case = case
            break

    if not test_case:
        return None

    bug_prompt = f"""Please analyze the following bug report and provide a comprehensive solution:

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

    print(f"\n🔧 Worker analyzing {case_id}...")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        system=worker_system_prompt,
        messages=[{"role": "user", "content": bug_prompt}],
    )

    return response.content[0].text


def evaluate_worker_response(case_id, worker_response):
    """Judge evaluates the Worker's response."""
    
    test_case = None
    for case in test_data["test_cases"]:
        if case["case_id"] == case_id:
            test_case = case
            break

    if not test_case:
        return None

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

    print(f"\n⚖️ Judge evaluating {case_id}...")

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=judge_system_prompt,
        messages=[{"role": "user", "content": evaluation_prompt}],
    )

    response_text = response.content[0].text

    try:
        cleaned_text = response_text
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        if cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        
        cleaned_text = cleaned_text.strip()
        evaluation = json.loads(cleaned_text)
        return evaluation
    except json.JSONDecodeError:
        print(f"⚠️ Could not parse Judge response as JSON")
        return None


def calculate_metrics(evaluation):
    """Calculate additional metrics from evaluation."""
    
    worker_score = evaluation["worker_score"]
    total_score = worker_score["total"]
    
    # Calculate gaps (max 100 points, so gap is what's missing)
    gaps = {
        "structural_alignment": 25 - worker_score["structural_alignment"],
        "task_comprehension": 25 - worker_score["task_comprehension"],
        "consistency": 25 - worker_score["consistency"],
        "edge_case_handling": 25 - worker_score["edge_case_handling"],
    }
    
    total_gap = sum(gaps.values())
    
    # Determine performance tier
    if total_score >= 90:
        performance_tier = "Excellent"
    elif total_score >= 80:
        performance_tier = "Good"
    elif total_score >= 70:
        performance_tier = "Acceptable"
    else:
        performance_tier = "Needs Improvement"
    
    # Identify weakest dimension
    weakest_dimension = min(
        gaps.items(),
        key=lambda x: -worker_score[x[0]]
    )[0]
    
    return {
        "performance_tier": performance_tier,
        "gaps_by_dimension": gaps,
        "total_gap": total_gap,
        "weakest_dimension": weakest_dimension,
        "strengths_count": len(evaluation["feedback"]["strengths"]),
        "gaps_count": len(evaluation["feedback"]["gaps"]),
    }


def run_full_evaluation_loop():
    """Run the complete evaluation loop for all test cases."""
    
    print("=" * 70)
    print("🎯 LLM-as-a-Judge Full Evaluation Loop")
    print("=" * 70)
    
    all_results = []
    aggregate_metrics = {
        "total_cases": 0,
        "average_score": 0,
        "cases_excellent": 0,
        "cases_good": 0,
        "cases_acceptable": 0,
        "cases_needs_improvement": 0,
        "most_common_gap": {},
    }
    
    for test_case in test_data["test_cases"]:
        case_id = test_case["case_id"]
        
        # Step 1: Worker analyzes
        worker_response = analyze_bug(case_id)
        if not worker_response:
            print(f"❌ Failed to get Worker response for {case_id}")
            continue
        
        # Step 2: Judge evaluates
        evaluation = evaluate_worker_response(case_id, worker_response)
        if not evaluation:
            print(f"❌ Failed to get Judge evaluation for {case_id}")
            continue
        
        # Step 3: Calculate metrics
        metrics = calculate_metrics(evaluation)
        
        # Step 4: Compile results
        result = {
            "case_id": case_id,
            "title": test_case["title"],
            "difficulty": test_case["difficulty"],
            "worker_response": worker_response,
            "evaluation": evaluation,
            "metrics": metrics,
        }
        
        all_results.append(result)
        
        # Update aggregate metrics
        aggregate_metrics["total_cases"] += 1
        aggregate_metrics["average_score"] += evaluation["worker_score"]["total"]
        aggregate_metrics["cases_" + metrics["performance_tier"].lower().replace(" ", "_")] += 1
        
        # Print summary
        print(f"\n✅ {case_id}: {test_case['title']}")
        print(f"   Score: {evaluation['worker_score']['total']}/100")
        print(f"   Tier: {metrics['performance_tier']}")
        print(f"   Weakest: {metrics['weakest_dimension']}")
        print(f"   Gaps: {metrics['total_gap']} points")
    
    # Calculate final aggregate metrics
    if aggregate_metrics["total_cases"] > 0:
        aggregate_metrics["average_score"] /= aggregate_metrics["total_cases"]
    
    # Save comprehensive results
    comprehensive_results = {
        "metadata": {
            "framework": "LLM-as-a-Judge Evaluation Framework",
            "version": "1.0",
            "total_test_cases": len(test_data["test_cases"]),
        },
        "aggregate_metrics": aggregate_metrics,
        "case_results": all_results,
    }
    
    output_path = "results/full_evaluation_results.json"
    with open(output_path, "w") as f:
        json.dump(comprehensive_results, f, indent=2)
    
    # Print final summary
    print("\n" + "=" * 70)
    print("📊 EVALUATION SUMMARY")
    print("=" * 70)
    print(f"Total cases evaluated: {aggregate_metrics['total_cases']}")
    print(f"Average score: {aggregate_metrics['average_score']:.1f}/100")
    print(f"  Excellent (90+): {aggregate_metrics['cases_excellent']}")
    print(f"  Good (80-89): {aggregate_metrics['cases_good']}")
    print(f"  Acceptable (70-79): {aggregate_metrics['cases_acceptable']}")
    print(f"  Needs Improvement (<70): {aggregate_metrics['cases_needs_improvement']}")
    print(f"\n📁 Full results saved to: {output_path}")


if __name__ == "__main__":
    run_full_evaluation_loop()