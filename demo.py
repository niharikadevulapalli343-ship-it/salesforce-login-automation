#!/usr/bin/env python3
"""
Demo script showing interactive mode simulation
"""

import os
import sys
from groq import Groq
from dataclasses import dataclass, asdict
from typing import List
import json

@dataclass
class TestCase:
    id: str
    title: str
    description: str
    preconditions: str
    steps: List[str]
    expected_result: str
    priority: str
    test_type: str

class DemoGenerator:
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
    
    def generate(self, requirement: str, num_cases: int = 5) -> List[TestCase]:
        prompt = f"""You are an expert QA engineer. Generate {num_cases} detailed test cases.

REQUIREMENT:
{requirement}

Return ONLY a valid JSON array with these fields:
- id, title, description, preconditions, steps (array), expected_result, priority, test_type

Generate happy path, edge cases, negative tests, security tests."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=4000
        )
        
        content = response.choices[0].message.content
        
        # Parse JSON
        import re
        try:
            if "```json" in content:
                content = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL).group(1)
            data = json.loads(content.strip())
        except:
            array_match = re.search(r'\[.*\]', content, re.DOTALL)
            data = json.loads(array_match.group(0))
        
        test_cases = []
        for item in data:
            tc = TestCase(
                id=item.get("id", f"TC{len(test_cases)+1:03d}"),
                title=item.get("title", ""),
                description=item.get("description", ""),
                preconditions=item.get("preconditions", "None"),
                steps=item.get("steps", []),
                expected_result=item.get("expected_result", ""),
                priority=item.get("priority", "Medium"),
                test_type=item.get("test_type", "Functional")
            )
            test_cases.append(tc)
        
        return test_cases

def main():
    print("=" * 70)
    print("   TEST CASE GENERATOR - INTERACTIVE DEMO")
    print("=" * 70)
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("Error: GROQ_API_KEY not set")
        return 1
    
    generator = DemoGenerator(api_key)
    
    # Sample requirements
    demos = [
        {
            "name": "User Registration",
            "req": """User Registration Feature:
- Register with email, password, confirm password
- Email must be unique and valid format
- Password: min 8 chars, 1 uppercase, 1 lowercase, 1 number, 1 special char
- Confirm password must match
- Send verification email after registration""",
            "count": 5
        },
        {
            "name": "Password Reset", 
            "req": """Password Reset Feature:
- User can request password reset via email
- Reset link expires in 24 hours
- New password cannot be same as last 3 passwords
- User must confirm new password""",
            "count": 4
        },
        {
            "name": "File Upload",
            "req": """File Upload Feature:
- Upload images (JPG, PNG) and PDF files
- Max file size: 10MB
- Virus scan before saving
- Show upload progress bar
- Generate thumbnail for images""",
            "count": 6
        }
    ]
    
    for i, demo in enumerate(demos, 1):
        print(f"\n{'─' * 70}")
        print(f"DEMO {i}/{len(demos)}: {demo['name']}")
        print(f"{'─' * 70}")
        print(f"\nRequirement:\n{demo['req']}")
        print(f"\nGenerating {demo['count']} test cases...")
        print("─" * 70)
        
        try:
            test_cases = generator.generate(demo['req'], demo['count'])
            
            print(f"\n✓ Generated {len(test_cases)} test cases:\n")
            
            for tc in test_cases:
                print(f"  📋 {tc.id}: {tc.title}")
                print(f"     Priority: {tc.priority} | Type: {tc.test_type}")
                print(f"     Description: {tc.description[:60]}...")
                print(f"     Steps: {len(tc.steps)} steps")
                print()
                
        except Exception as e:
            print(f"Error: {e}")
            continue
    
    print("=" * 70)
    print("Demo complete! ✓")
    print("=" * 70)
    print("\nTo run with your own requirements:")
    print("  python testcase_generator.py -i")
    print("\nOr batch mode:")
    print('  python testcase_generator.py -r "your requirement" -n 5')
    
    return 0

if __name__ == "__main__":
    exit(main())
