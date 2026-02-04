# Test Case Generator using Groq

An AI-powered test case generator that uses Groq's LLM API to create comprehensive test cases from requirements.

## Features

- 🤖 AI-powered test case generation using Groq LLM
- 📋 Generates detailed test cases with steps, expected results, and priorities
- 🎯 Covers happy path, edge cases, and negative scenarios
- 💾 Export to Markdown, JSON, or CSV formats
- 🖥️ Interactive and batch modes

## Installation

1. Clone or navigate to this directory
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your Groq API key:
```bash
# Option 1: Environment variable
export GROQ_API_KEY="your_api_key_here"

# Option 2: Create .env file
cp .env.example .env
# Edit .env and add your API key
```

Get your API key from: https://console.groq.com/

## Usage

### 🌐 Web UI (Easiest)

Launch the beautiful web interface:

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

Features:
- 📝 Enter requirements in text area
- 🎯 Select number of test cases
- 📊 View results with expandable cards
- 📥 Export to Markdown, JSON, or CSV
- 📋 Load example requirements

### Interactive Mode (CLI)

```bash
python testcase_generator.py -i
```

### Batch Mode

Generate test cases from command line:

```bash
# Direct requirement input
python testcase_generator.py -r "User should be able to login with valid credentials"

# From file
python testcase_generator.py -r requirements.txt -n 10

# With output
python testcase_generator.py -r " requirement text" -o testcases.md -f markdown
```

### Options

| Option | Description |
|--------|-------------|
| `-i, --interactive` | Run in interactive mode |
| `-r, --requirement` | Requirement text or file path |
| `-n, --num` | Number of test cases (default: 5) |
| `-o, --output` | Output file path |
| `-f, --format` | Output format: markdown/json/csv |
| `--api-key` | Groq API key (or use env var) |

## Example

### Input
```
User login feature: User should be able to login with email and password. 
After 3 failed attempts, account should be locked for 30 minutes.
Password must be at least 8 characters.
```

### Output
The generator will create test cases covering:
- Successful login with valid credentials
- Login with invalid password
- Login with non-existent email
- Account lock after 3 failed attempts
- Password boundary testing (7, 8, 9 characters)
- SQL injection attempts
- Session management

## Output Formats

### Markdown
Human-readable format with headings and bullet points.

### JSON
Structured format for integration with test management tools.

### CSV
Spreadsheet format for easy editing and sharing.

## Sample Test Case Structure

```json
{
  "id": "TC001",
  "title": "Successful user login",
  "description": "Verify user can login with valid credentials",
  "preconditions": "User account exists and is active",
  "steps": [
    "Navigate to login page",
    "Enter valid email",
    "Enter valid password",
    "Click Login button"
  ],
  "expected_result": "User is logged in and redirected to dashboard",
  "priority": "High",
  "test_type": "Functional"
}
```

## Tips for Best Results

1. **Be Specific**: Include acceptance criteria in your requirements
2. **Mention Constraints**: Password rules, field limits, error conditions
3. **Describe User Flows**: Step-by-step user interactions
4. **Include Edge Cases**: Boundary values, special characters, empty inputs

## License

MIT
