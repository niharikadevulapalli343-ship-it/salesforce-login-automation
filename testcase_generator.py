#!/usr/bin/env python3
"""
Test Case Generator using Groq API
Generates comprehensive test cases from user requirements.
"""

import os
import json
import argparse
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from groq import Groq


@dataclass
class TestCase:
    """Represents a single test case"""
    id: str
    title: str
    description: str
    preconditions: str
    steps: List[str]
    expected_result: str
    priority: str  # High, Medium, Low
    test_type: str  # Functional, Regression, Smoke, etc.


class TestCaseGenerator:
    """Main class for generating test cases using Groq API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize with Groq API key"""
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key is required. Set GROQ_API_KEY environment variable or pass it to constructor.")
        
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"  # Default model
    
    def generate_prompt(self, requirement: str, num_test_cases: int = 5, format_type: str = "structured") -> str:
        """Generate the prompt for the LLM"""
        if format_type == "structured":
            prompt = f"""You are an expert QA engineer. Generate {num_test_cases} detailed test cases for the following requirement.

REQUIREMENT:
{requirement}

Return ONLY a valid JSON array. Each test case must have these exact fields:
- id: string (e.g., "TC001", "TC002")
- title: string (short, descriptive)
- description: string (what is being tested)
- preconditions: string (setup needed)
- steps: array of strings (each step)
- expected_result: string (what should happen)
- priority: string ("High", "Medium", or "Low")
- test_type: string ("Functional", "Negative", "Boundary", "Security", etc.)

Generate comprehensive test cases covering:
- Happy path scenarios
- Edge cases  
- Negative test cases
- Boundary value analysis
- Security concerns if applicable

IMPORTANT: Return ONLY the JSON array, no markdown, no explanations, no code blocks.

Example format:
[
  {{
    "id": "TC001",
    "title": "Successful login with valid credentials",
    "description": "Verify user can login...",
    "preconditions": "User account exists",
    "steps": ["Go to login page", "Enter email", "Enter password", "Click login"],
    "expected_result": "User is logged in",
    "priority": "High",
    "test_type": "Functional"
  }}
]
"""
        else:
            prompt = f"""You are an expert QA engineer. Generate {num_test_cases} detailed test cases for:

REQUIREMENT:
{requirement}

Format as markdown with clear headings. Include:
- Happy path, edge cases, negative tests, boundary analysis
"""
        return prompt
    
    def generate_test_cases(
        self, 
        requirement: str, 
        num_test_cases: int = 5, 
        format_type: str = "structured"
    ) -> List[TestCase]:
        """Generate test cases from requirement"""
        
        prompt = self.generate_prompt(requirement, num_test_cases, format_type)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a QA test case generator. Always provide structured, detailed test cases."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=4000
            )
            
            content = response.choices[0].message.content
            
            # Parse the response based on format type
            if format_type == "structured":
                return self._parse_json_response(content)
            else:
                return self._parse_markdown_response(content)
                
        except Exception as e:
            print(f"Error generating test cases: {e}")
            return []
    
    def _parse_json_response(self, content: str) -> List[TestCase]:
        """Parse JSON response from LLM"""
        import re
        
        try:
            # Extract JSON if wrapped in code blocks
            json_match = None
            if "```json" in content:
                json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
            elif "```" in content:
                json_match = re.search(r'```\s*(\[.*?\])\s*```', content, re.DOTALL)
            
            if json_match:
                content = json_match.group(1)
            
            # Try to find JSON array in the content
            try:
                data = json.loads(content.strip())
            except json.JSONDecodeError:
                # Try to extract array from text
                array_match = re.search(r'\[.*\]', content, re.DOTALL)
                if array_match:
                    data = json.loads(array_match.group(0))
                else:
                    raise
            
            test_cases = []
            
            # Handle both single object and array
            if isinstance(data, dict):
                data = [data]
            
            for item in data:
                tc = TestCase(
                    id=item.get("id", f"TC{len(test_cases)+1:03d}"),
                    title=item.get("title", item.get("Title", "")),
                    description=item.get("description", item.get("Description", "")),
                    preconditions=item.get("preconditions", item.get("Preconditions", "None")),
                    steps=item.get("steps", item.get("Steps", [])) if isinstance(item.get("steps", item.get("Steps", [])), list) else [item.get("steps", item.get("Steps", ""))],
                    expected_result=item.get("expected_result", item.get("expected result", item.get("Expected Result", ""))),
                    priority=item.get("priority", item.get("Priority", "Medium")),
                    test_type=item.get("test_type", item.get("test type", item.get("Test Type", "Functional")))
                )
                test_cases.append(tc)
            
            return test_cases
            
        except Exception as e:
            print(f"Failed to parse JSON: {e}")
            print("Raw content preview:\n", content[:500], "...")
            # Fallback: return raw content as markdown
            return [TestCase(
                id="TC001",
                title="Generated Test Cases",
                description="See raw output below",
                preconditions="N/A",
                steps=[content],
                expected_result="N/A",
                priority="Medium",
                test_type="Generated"
            )]
    
    def _parse_markdown_response(self, content: str) -> List[TestCase]:
        """Parse markdown response - returns single test case wrapper"""
        tc = TestCase(
            id="TC001",
            title="Generated Test Cases",
            description="See markdown output below",
            preconditions="N/A",
            steps=[content],
            expected_result="N/A",
            priority="Medium",
            test_type="Mixed"
        )
        return [tc]
    
    def export_to_markdown(self, test_cases: List[TestCase], filename: str) -> None:
        """Export test cases to markdown file"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("# Generated Test Cases\n\n")
            
            for tc in test_cases:
                f.write(f"## {tc.id}: {tc.title}\n\n")
                f.write(f"**Description:** {tc.description}\n\n")
                f.write(f"**Priority:** {tc.priority} | **Type:** {tc.test_type}\n\n")
                f.write(f"**Preconditions:** {tc.preconditions}\n\n")
                f.write("**Test Steps:**\n")
                for i, step in enumerate(tc.steps, 1):
                    f.write(f"{i}. {step}\n")
                f.write(f"\n**Expected Result:** {tc.expected_result}\n\n")
                f.write("---\n\n")
        
        print(f"Test cases exported to: {filename}")
    
    def export_to_json(self, test_cases: List[TestCase], filename: str) -> None:
        """Export test cases to JSON file"""
        data = [asdict(tc) for tc in test_cases]
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Test cases exported to: {filename}")
    
    def export_to_csv(self, test_cases: List[TestCase], filename: str) -> None:
        """Export test cases to CSV file"""
        import csv
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Title', 'Description', 'Preconditions', 'Steps', 'Expected Result', 'Priority', 'Test Type'])
            
            for tc in test_cases:
                writer.writerow([
                    tc.id,
                    tc.title,
                    tc.description,
                    tc.preconditions,
                    '\n'.join(tc.steps),
                    tc.expected_result,
                    tc.priority,
                    tc.test_type
                ])
        
        print(f"Test cases exported to: {filename}")


def interactive_mode(generator: TestCaseGenerator):
    """Run in interactive mode"""
    print("=" * 60)
    print("   Test Case Generator using Groq")
    print("=" * 60)
    print("\nEnter your requirement (type 'quit' to exit):")
    print("-" * 60)
    
    while True:
        print("\nRequirement:")
        lines = []
        while True:
            line = input()
            if line.lower() == 'quit':
                print("Goodbye!")
                return
            if line.lower() == 'done':
                break
            lines.append(line)
        
        if not lines:
            continue
            
        requirement = '\n'.join(lines)
        
        print("\nHow many test cases to generate? (default: 5): ", end="")
        num_input = input().strip()
        num_test_cases = int(num_input) if num_input.isdigit() else 5
        
        print("\nGenerating test cases... Please wait...\n")
        
        test_cases = generator.generate_test_cases(requirement, num_test_cases)
        
        if test_cases:
            print(f"Generated {len(test_cases)} test cases:\n")
            print("=" * 60)
            
            for tc in test_cases:
                print(f"\n{tc.id}: {tc.title}")
                print(f"  Priority: {tc.priority} | Type: {tc.test_type}")
                print(f"  Description: {tc.description}")
                print(f"  Preconditions: {tc.preconditions}")
                print("  Steps:")
                for i, step in enumerate(tc.steps, 1):
                    print(f"    {i}. {step}")
                print(f"  Expected: {tc.expected_result}")
            
            print("\n" + "=" * 60)
            print("\nExport options:")
            print("1. Markdown (.md)")
            print("2. JSON (.json)")
            print("3. CSV (.csv)")
            print("4. Skip export")
            print("Choice (1-4): ", end="")
            
            choice = input().strip()
            
            if choice == '1':
                filename = input("Enter filename (default: testcases.md): ").strip() or "testcases.md"
                generator.export_to_markdown(test_cases, filename)
            elif choice == '2':
                filename = input("Enter filename (default: testcases.json): ").strip() or "testcases.json"
                generator.export_to_json(test_cases, filename)
            elif choice == '3':
                filename = input("Enter filename (default: testcases.csv): ").strip() or "testcases.csv"
                generator.export_to_csv(test_cases, filename)
            
        else:
            print("Failed to generate test cases. Please try again.")
        
        print("\n" + "-" * 60)
        print("Enter another requirement (or 'quit' to exit):")


def main():
    parser = argparse.ArgumentParser(description='Generate test cases using Groq API')
    parser.add_argument('--api-key', help='Groq API key (or set GROQ_API_KEY env var)')
    parser.add_argument('--requirement', '-r', help='Requirement text or file path')
    parser.add_argument('--num', '-n', type=int, default=5, help='Number of test cases (default: 5)')
    parser.add_argument('--output', '-o', help='Output file path')
    parser.add_argument('--format', '-f', choices=['markdown', 'json', 'csv'], default='markdown',
                       help='Output format (default: markdown)')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    
    args = parser.parse_args()
    
    # Initialize generator
    try:
        generator = TestCaseGenerator(api_key=args.api_key)
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    
    # Interactive mode
    if args.interactive or (not args.requirement and not args.output):
        interactive_mode(generator)
        return 0
    
    # Batch mode
    if not args.requirement:
        print("Error: --requirement is required in batch mode (or use --interactive)")
        return 1
    
    # Read requirement from file if path provided
    if os.path.isfile(args.requirement):
        with open(args.requirement, 'r', encoding='utf-8') as f:
            requirement = f.read()
    else:
        requirement = args.requirement
    
    print(f"Generating {args.num} test cases...")
    test_cases = generator.generate_test_cases(requirement, args.num)
    
    if not test_cases:
        print("Failed to generate test cases.")
        return 1
    
    # Export or print
    if args.output:
        ext = os.path.splitext(args.output)[1].lower()
        if ext == '.json' or args.format == 'json':
            generator.export_to_json(test_cases, args.output)
        elif ext == '.csv' or args.format == 'csv':
            generator.export_to_csv(test_cases, args.output)
        else:
            generator.export_to_markdown(test_cases, args.output)
    else:
        # Print to console
        for tc in test_cases:
            print(f"\n{tc.id}: {tc.title}")
            print(f"  Priority: {tc.priority} | Type: {tc.test_type}")
            print(f"  Description: {tc.description}")
            print(f"  Expected: {tc.expected_result}")
    
    return 0


if __name__ == '__main__':
    exit(main())
