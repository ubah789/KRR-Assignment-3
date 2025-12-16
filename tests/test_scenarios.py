import sys
import os
import json
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import MultiAgentSystem


def run_test_scenarios():
    """Run all test scenarios from the assignment"""
    system = MultiAgentSystem()

    test_cases = [
        {
            "name": "simple_query",
            "query": "What are the main types of neural networks?",
            "description": "Simple query about neural networks"
        },
        {
            "name": "complex_query",
            "query": "Research transformer architectures, analyze their computational efficiency, and summarize key trade-offs.",
            "description": "Complex multi-step query"
        },
        {
            "name": "memory_test",
            "query": "What did we discuss about neural networks earlier?",
            "description": "Memory retrieval test"
        },
        {
            "name": "multi_step",
            "query": "Find recent papers on reinforcement learning, analyze their methodologies, and identify common challenges.",
            "description": "Multi-step research and analysis"
        },
        {
            "name": "collaborative",
            "query": "Compare two machine-learning approaches and recommend which is better for our use case.",
            "description": "Collaborative comparison task"
        }
    ]

    # Create outputs directory if it doesn't exist
    outputs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs")
    os.makedirs(outputs_dir, exist_ok=True)

    # Run all test cases
    for test_case in test_cases:
        print(f"\n{'=' * 60}")
        print(f"Running test: {test_case['name']}")
        print(f"Query: {test_case['query']}")
        print(f"{'=' * 60}")

        # Process query
        result = system.process_query(test_case['query'])

        # Save output to file
        output_file = os.path.join(outputs_dir, f"{test_case['name']}.txt")
        with open(output_file, 'w') as f:
            f.write(f"Test: {test_case['name']}\n")
            f.write(f"Description: {test_case['description']}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"{'=' * 60}\n\n")
            f.write(f"QUERY: {test_case['query']}\n\n")
            f.write(f"RESPONSE:\n{result.get('answer', 'No response')}\n\n")
            f.write(f"{'=' * 60}\n")
            f.write("DETAILED RESULT:\n")
            f.write(json.dumps(result, indent=2))

        print(f"Result saved to: {output_file}")
        print(f"Response: {result.get('answer', 'No response')[:100]}...")

    print(f"\n{'=' * 60}")
    print("All test scenarios completed!")
    print(f"Outputs saved in: {outputs_dir}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    run_test_scenarios()