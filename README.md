# LLM-as-a-Judge Evaluation Framework

A Python-based framework that moves beyond "vibes-based" testing by using a secondary Claude instance to systematically grade "Worker" prompt outputs against technical rubrics. This framework identifies and mitigates the **Four Major Failure Modes**: structural misalignment, task misunderstanding, inconsistency, and edge case breakdowns.

## Overview

This project demonstrates how to build a scalable, empirical evaluation system for LLM outputs. Instead of subjective assessment, it uses a structured rubric-based approach where a "Judge" AI evaluates a "Worker" AI's responses across multiple dimensions.

### Key Features

- **Systematic Evaluation**: Uses a secondary Claude instance as a "Judge" to score outputs against ground truth
- **Rubric-Based Scoring**: Four dimensions (0-25 points each):
  - Structural Alignment: Does the solution address the root cause?
  - Task Comprehension: Does the response demonstrate domain understanding?
  - Consistency: Is the response logically sound and coherent?
  - Edge Case Handling: Does it anticipate and address edge cases?
- **Golden Dataset**: Curated test cases with ground truth constraints (OS versions, frameworks, versions)
- **Comprehensive Metrics**: Aggregate statistics, performance tiers, gap analysis
- **Extensible Architecture**: Easy to add new bugs, prompts, and evaluation criteria

## Project Structure

```
yatzil-eval-framework/
├── src/
│   ├── verify_setup.py           # Verify API setup
│   ├── validate_dataset.py       # Validate test cases JSON
│   ├── worker_analyzer.py        # Worker AI bug analysis
│   ├── judge_evaluator.py        # Judge AI evaluation
│   └── evaluation_orchestrator.py # Full evaluation pipeline
├── prompts/
│   ├── worker_system_prompt.md   # Worker AI instructions
│   └── judge_system_prompt.md    # Judge AI rubric
├── data/
│   ├── schema.json               # Test case JSON schema
│   └── test_cases.json           # Golden dataset
├── results/
│   ├── evaluation_results.json   # Judge scores (Step 3)
│   ├── worker_responses.json     # Worker analyses (Step 4)
│   └── full_evaluation_results.json # Complete pipeline results (Step 5)
├── .env                          # API key (not committed)
├── .gitignore                    # Ignore venv, .env
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## The Four Failure Modes

This framework targets detection and mitigation of:

1. **Structural Misalignment** (0-25 pts): Does the solution actually fix the root cause?
2. **Task Misunderstanding** (0-25 pts): Does the response demonstrate domain expertise?
3. **Inconsistency** (0-25 pts): Are there logical contradictions or gaps in reasoning?
4. **Edge Case Breakdowns** (0-25 pts): Does the solution handle robustness concerns?

## Golden Dataset

The framework includes 3 real-world bug scenarios:

| Bug ID | Title | Language | Difficulty | Root Cause |
|--------|-------|----------|------------|-----------|
| BUG_001 | Memory leak in event listener cleanup | JavaScript | Medium | Unremoved event listeners accumulating in memory |
| BUG_002 | Off-by-one error in pagination logic | Python | Easy | Integer division instead of ceiling division |
| BUG_003 | Race condition in concurrent file writes | Python | Hard | Unsynchronized multi-threaded file access |

Each test case includes:
- Bug description
- Environment constraints (OS, versions, frameworks)
- Ground truth (root cause + expected fix)
- Difficulty classification
- Relevant failure modes

## Setup

### Prerequisites

- Python 3.9+
- macOS/Linux (Windows untested, should work with WSL)
- Anthropic API key (get one at https://console.anthropic.com)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/yatzix-eval-framework.git
   cd yatzix-eval-framework
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API key**
   ```bash
   # Create .env file
   touch .env
   
   # Add your API key
   echo "ANTHROPIC_API_KEY=sk-ant-v4-your-key-here" > .env
   ```

5. **Verify setup**
   ```bash
   python src/verify_setup.py
   ```
   You should see: ✅ Setup verified!

## Usage

### Step 1: Validate Dataset
```bash
python src/validate_dataset.py
```
Ensures all test cases are properly formatted.

### Step 2: Run Worker Analysis
```bash
python src/worker_analyzer.py
```
Worker Claude analyzes each bug and produces solutions. Results saved to `results/worker_responses.json`.

### Step 3: Run Judge Evaluation
```bash
python src/judge_evaluator.py
```
Judge Claude scores Worker responses against ground truth. Results saved to `results/evaluation_results.json`.

### Step 4: Full Evaluation Pipeline
```bash
python src/evaluation_orchestrator.py
```
Runs complete loop (Worker → Judge → Metrics). Produces comprehensive results with aggregate statistics.

**Output**: `results/full_evaluation_results.json`

Example output:
```json
{
  "aggregate_metrics": {
    "total_cases": 3,
    "average_score": 98.0,
    "cases_excellent": 3,
    "cases_good": 0,
    "cases_acceptable": 0,
    "cases_needs_improvement": 0
  }
}
```

## Key Results

From the evaluation pipeline:

- **Average Score**: 98.0/100
- **Performance Tiers**: All cases rated "Excellent" (90+)
- **Coverage**: 
  - 3 test cases across 3 difficulty levels
  - Multiple programming languages (JavaScript, Python)
  - Real-world failure scenarios

## How It Works

### The Evaluation Loop

```
Bug Report
    ↓
Worker Claude (analyzes with system prompt)
    ↓
Worker Response (detailed solution with code)
    ↓
Judge Claude (scores against rubric)
    ↓
Evaluation (4 dimensions × 25 points each)
    ↓
Metrics (performance tier, gaps, weaknesses)
    ↓
Results JSON (comprehensive report)
```

### Rubric Scoring

Each dimension is scored 0-25 points:

```
25: Excellent - Fully addresses dimension
20: Good - Mostly complete, minor gaps
12-13: Partial - Addresses core but missing depth
0: Missing - Dimension not addressed
```

**Total Score**: Sum of all dimensions (0-100)

**Performance Tiers**:
- Excellent: 90-100
- Good: 80-89
- Acceptable: 70-79
- Needs Improvement: <70

## Extending the Framework

### Adding New Test Cases

1. Edit `data/test_cases.json`
2. Add case with structure:
   ```json
   {
     "case_id": "BUG_004",
     "title": "Your bug title",
     "description": "Detailed description...",
     "repo_context": { "language": "...", "framework": "..." },
     "environment_constraints": { "os": [...], "python_version": "..." },
     "ground_truth": {
       "root_cause": "...",
       "expected_fix": "...",
       "code_snippet": "..."
     },
     "failure_modes": ["structural_misalignment", ...],
     "difficulty": "easy|medium|hard"
   }
   ```

3. Run `python src/evaluation_orchestrator.py` to evaluate

### Customizing the Rubric

Edit `prompts/judge_system_prompt.md` to adjust:
- Scoring dimensions
- Point ranges
- Evaluation criteria
- Feedback format

### Modifying Worker Behavior

Edit `prompts/worker_system_prompt.md` to change how the Worker analyzes bugs:
- Analysis framework
- Output format
- Focus areas
- Depth requirements

## Technical Details

### Architecture Decisions

1. **Separate Worker & Judge**: Prevents bias by using independent AI instances
2. **JSON-based Results**: Easy to parse, version control, and analyze
3. **Modular Scripts**: Each step can run independently
4. **System Prompts**: Encapsulated in markdown files for easy editing

### Model Used

- **Worker & Judge**: `claude-sonnet-4-20250514`
- **Max Tokens**: 1500 (Worker), 1000 (Judge)
- **Temperature**: Default (0.7 for balanced creativity/accuracy)

### Cost Estimate

Per full evaluation run (3 test cases):
- Worker analyses: ~$0.05
- Judge evaluations: ~$0.03
- **Total**: ~$0.08 per run

## Limitations & Future Work

### Current Limitations

1. **Limited Test Set**: Only 3 test cases (easily extensible)
2. **Single Model**: Uses Claude exclusively (could add other LLMs)
3. **No Caching**: Reruns full pipeline each time (could cache Worker responses)

### Future Enhancements

1. **Comparative Analysis**: Test multiple Worker prompts against same bugs
2. **A/B Testing**: Compare different evaluation rubrics
3. **Ensemble Judges**: Use multiple judges and aggregate scores
4. **CLI Tool**: Command-line interface for easier execution
5. **Web Dashboard**: Visualize results and trends
6. **Prompt Optimization**: Systematically improve Worker/Judge prompts

## Contributing

To extend this framework:

1. Fork the repository
2. Add test cases to `data/test_cases.json`
3. Run `python src/evaluation_orchestrator.py`
4. Commit results
5. Submit pull request

## License

MIT License - See LICENSE file for details

## Author

Yatzil Gutierrez - Software Engineer in Test at Adobe  
Building evaluation frameworks for LLM reliability

## References

- [Anthropic Claude API Docs](https://docs.anthropic.com)
- [Prompt Engineering Guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)
- [Model Context Protocol](https://modelcontextprotocol.io)

## Support

For questions or issues:
- Open a GitHub issue
- Check existing documentation in `/prompts`
- Review test cases in `/data`

---

**Questions about evaluation frameworks?** This project demonstrates empirical, systematic LLM testing without subjective bias. Perfect for portfolios targeting Prompt Engineer or AI Evaluation roles at places like Anthropic.