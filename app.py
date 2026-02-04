#!/usr/bin/env python3
"""
Streamlit Web UI for Test Case Generator
Run with: streamlit run app.py
"""

import os
import json
import streamlit as st
from groq import Groq
from dataclasses import dataclass, asdict
from typing import List
import re

# Page config
st.set_page_config(
    page_title="AI Test Case Generator",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .subheader {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .test-case-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 15px;
        border-left: 4px solid #1f77b4;
    }
    .priority-high {
        color: #dc3545;
        font-weight: bold;
    }
    .priority-medium {
        color: #fd7e14;
        font-weight: bold;
    }
    .priority-low {
        color: #28a745;
        font-weight: bold;
    }
    .test-type {
        background-color: #e3f2fd;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.85rem;
    }
    .sidebar-section {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)


@dataclass
class TestCase:
    """Represents a single test case"""
    id: str
    title: str
    description: str
    preconditions: str
    steps: List[str]
    expected_result: str
    priority: str
    test_type: str


class TestCaseGenerator:
    """Main generator class"""
    
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
    
    def generate(self, requirement: str, num_cases: int = 5) -> List[TestCase]:
        """Generate test cases from requirement"""
        
        prompt = f"""You are an expert QA engineer. Generate {num_cases} detailed test cases.

REQUIREMENT:
{requirement}

Return ONLY a valid JSON array with these exact fields:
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

IMPORTANT: Return ONLY the JSON array, no markdown, no explanations, no code blocks."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=4000
            )
            
            content = response.choices[0].message.content
            return self._parse_response(content)
            
        except Exception as e:
            st.error(f"Error generating test cases: {str(e)}")
            return []
    
    def _parse_response(self, content: str) -> List[TestCase]:
        """Parse JSON response"""
        try:
            # Extract JSON from code blocks
            if "```json" in content:
                match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
                if match:
                    content = match.group(1)
            elif "```" in content:
                match = re.search(r'```\s*(\[.*?\])\s*```', content, re.DOTALL)
                if match:
                    content = match.group(1)
            
            # Parse JSON
            try:
                data = json.loads(content.strip())
            except json.JSONDecodeError:
                # Try to find array in text
                match = re.search(r'\[.*\]', content, re.DOTALL)
                if match:
                    data = json.loads(match.group(0))
                else:
                    raise
            
            # Handle single object
            if isinstance(data, dict):
                data = [data]
            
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
            
        except Exception as e:
            st.error(f"Failed to parse response: {str(e)}")
            return []


def get_priority_class(priority: str) -> str:
    """Get CSS class for priority"""
    priority = priority.lower()
    if "high" in priority or "critical" in priority:
        return "priority-high"
    elif "medium" in priority:
        return "priority-medium"
    else:
        return "priority-low"


def export_to_markdown(test_cases: List[TestCase]) -> str:
    """Export test cases to markdown"""
    md = "# Generated Test Cases\n\n"
    for tc in test_cases:
        md += f"## {tc.id}: {tc.title}\n\n"
        md += f"**Description:** {tc.description}\n\n"
        md += f"**Priority:** {tc.priority} | **Type:** {tc.test_type}\n\n"
        md += f"**Preconditions:** {tc.preconditions}\n\n"
        md += "**Test Steps:**\n"
        for i, step in enumerate(tc.steps, 1):
            md += f"{i}. {step}\n"
        md += f"\n**Expected Result:** {tc.expected_result}\n\n"
        md += "---\n\n"
    return md


def export_to_json(test_cases: List[TestCase]) -> str:
    """Export test cases to JSON"""
    data = [asdict(tc) for tc in test_cases]
    return json.dumps(data, indent=2, ensure_ascii=False)


def main():
    # Header
    st.markdown('<p class="main-header">🧪 AI Test Case Generator</p>', unsafe_allow_html=True)
    st.markdown('<p class="subheader">Powered by Groq LLM - Generate comprehensive test cases from requirements</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            value=os.getenv("GROQ_API_KEY", ""),
            help="Get your API key from https://console.groq.com/"
        )
        
        if not api_key:
            st.warning("⚠️ Please enter your Groq API key")
        
        st.markdown("---")
        
        # Settings
        st.markdown("### 🎯 Settings")
        num_cases = st.slider("Number of Test Cases", 3, 15, 5)
        
        st.markdown("---")
        
        # Examples
        st.markdown("### 📋 Example Requirements")
        examples = {
            "User Login": "User should be able to login with email and password. Account should be locked after 3 failed attempts. Password must be at least 8 characters.",
            "User Registration": "User can register with email, password, and confirm password. Email must be unique and valid. Password must have 1 uppercase, 1 lowercase, 1 number, 1 special char.",
            "E-commerce Checkout": "User can add items to cart, apply discount code, enter shipping address, and pay with credit card. Max cart value is $10,000.",
            "File Upload": "Users can upload images (JPG, PNG) and PDF files. Max file size is 10MB. Files are scanned for viruses.",
            "Password Reset": "User can request password reset via email. Reset link expires in 24 hours. New password cannot match last 3 passwords."
        }
        
        selected_example = st.selectbox("Load Example", ["None"] + list(examples.keys()))
        
        st.markdown("---")
        st.markdown("### 📖 About")
        st.info("""
        This tool uses AI to generate comprehensive test cases including:
        - ✅ Happy path scenarios
        - ⚠️ Edge cases
        - ❌ Negative test cases
        - 🔒 Security tests
        - 📊 Boundary value analysis
        """)
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Requirement input
        st.markdown("### 📝 Enter Your Requirement")
        
        default_text = ""
        if selected_example != "None" and selected_example in examples:
            default_text = examples[selected_example]
        
        requirement = st.text_area(
            "Describe the feature/requirement to test:",
            value=default_text,
            height=200,
            placeholder="Example: User should be able to login with email and password. After 3 failed attempts, account should be locked for 30 minutes."
        )
    
    with col2:
        st.markdown("### 💡 Tips")
        st.info("""
        For best results, include:
        - What the feature does
        - Input validations
        - Error conditions
        - Security concerns
        - Business rules
        """)
    
    # Generate button
    generate_clicked = st.button("🚀 Generate Test Cases", type="primary", use_container_width=True)
    
    # Generate and display
    if generate_clicked:
        if not api_key:
            st.error("❌ Please enter your Groq API key in the sidebar")
        elif not requirement.strip():
            st.error("❌ Please enter a requirement")
        else:
            with st.spinner("🤖 AI is generating test cases... Please wait..."):
                try:
                    generator = TestCaseGenerator(api_key)
                    test_cases = generator.generate(requirement, num_cases)
                    
                    if test_cases:
                        # Store in session state
                        st.session_state.test_cases = test_cases
                        st.session_state.generated = True
                    else:
                        st.error("❌ Failed to generate test cases. Please try again.")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    # Display results
    if st.session_state.get("generated", False) and "test_cases" in st.session_state:
        test_cases = st.session_state.test_cases
        
        st.markdown("---")
        st.markdown(f"### ✅ Generated {len(test_cases)} Test Cases")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        priorities = [tc.priority for tc in test_cases]
        types = [tc.test_type for tc in test_cases]
        
        with col1:
            st.metric("Total", len(test_cases))
        with col2:
            high_count = sum(1 for p in priorities if "high" in p.lower())
            st.metric("High Priority", high_count)
        with col3:
            func_count = sum(1 for t in types if "functional" in t.lower())
            st.metric("Functional", func_count)
        with col4:
            sec_count = sum(1 for t in types if "security" in t.lower())
            st.metric("Security", sec_count)
        
        # Export buttons
        st.markdown("### 📥 Export")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            md_content = export_to_markdown(test_cases)
            st.download_button(
                "📄 Download Markdown",
                md_content,
                file_name="test_cases.md",
                mime="text/markdown",
                use_container_width=True
            )
        
        with col2:
            json_content = export_to_json(test_cases)
            st.download_button(
                "📊 Download JSON",
                json_content,
                file_name="test_cases.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col3:
            # CSV content
            import csv
            import io
            csv_buffer = io.StringIO()
            writer = csv.writer(csv_buffer)
            writer.writerow(['ID', 'Title', 'Description', 'Preconditions', 'Steps', 'Expected Result', 'Priority', 'Test Type'])
            for tc in test_cases:
                writer.writerow([
                    tc.id, tc.title, tc.description, tc.preconditions,
                    '\n'.join(f"{i+1}. {s}" for i, s in enumerate(tc.steps)),
                    tc.expected_result, tc.priority, tc.test_type
                ])
            st.download_button(
                "📈 Download CSV",
                csv_buffer.getvalue(),
                file_name="test_cases.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # Display test cases
        st.markdown("### 📋 Test Case Details")
        
        for i, tc in enumerate(test_cases):
            with st.expander(f"**{tc.id}:** {tc.title}", expanded=(i == 0)):
                st.markdown(f"""
                <div class="test-case-card">
                    <p><strong>📝 Description:</strong> {tc.description}</p>
                    <p><strong>🏷️ Priority:</strong> <span class="{get_priority_class(tc.priority)}">{tc.priority}</span></p>
                    <p><strong>📂 Type:</strong> <span class="test-type">{tc.test_type}</span></p>
                    <p><strong>✅ Preconditions:</strong> {tc.preconditions}</p>
                    <p><strong>📋 Test Steps:</strong></p>
                </div>
                """, unsafe_allow_html=True)
                
                for j, step in enumerate(tc.steps, 1):
                    st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;{j}. {step}")
                
                st.markdown(f"""
                <div class="test-case-card">
                    <p><strong>🎯 Expected Result:</strong> {tc.expected_result}</p>
                </div>
                """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
