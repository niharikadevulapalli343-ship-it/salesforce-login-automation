# 🌐 Web UI Guide - Test Case Generator

## Quick Start

### Option 1: Run Locally

```bash
cd TCgenusingGroq

# Install dependencies
pip install -r requirements.txt

# Set your API key
export GROQ_API_KEY="your_groq_api_key_here"

# Run the web UI
streamlit run app.py
```

Then open your browser at: **http://localhost:8501**

### Option 2: Run with UV (No Install)

```bash
cd TCgenusingGroq
GROQ_API_KEY="your_key_here" uv run --with streamlit --with groq streamlit run app.py
```

## Web UI Features

### 🎯 Main Interface
```
┌─────────────────────────────────────────────────────────────┐
│  🧪 AI Test Case Generator                                  │
│  Powered by Groq LLM                                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  📝 Enter Your Requirement                                  │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ User login with email and password. Account locks   │    │
│  │ after 3 failed attempts...                          │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                             │
│  [🚀 Generate Test Cases]                                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### ⚙️ Sidebar Options
- **API Key Input** - Enter your Groq API key
- **Number of Test Cases** - Slider (3-15)
- **Example Requirements** - Pre-loaded examples

### 📊 Results Display
- **Summary Metrics** - Total, High Priority, Functional, Security
- **Test Case Cards** - Expandable details
- **Export Options** - Markdown, JSON, CSV

### 📋 Example Requirements Built-in
1. **User Login** - Email/password with account lock
2. **User Registration** - Password validation rules
3. **E-commerce Checkout** - Cart, payment, discounts
4. **File Upload** - Image/PDF with virus scan
5. **Password Reset** - Email link with expiration

## Screenshots

### Input Screen
![Input](https://i.imgur.com/placeholder1.png)

### Results Screen
![Results](https://i.imgur.com/placeholder2.png)

## API Key

Get your free API key at: https://console.groq.com/

The key is stored only in your browser session and never saved to disk.

## Export Formats

| Format | Extension | Use Case |
|--------|-----------|----------|
| Markdown | .md | Documentation, sharing |
| JSON | .json | Integration with tools |
| CSV | .csv | Excel, test management |

## Troubleshooting

### Port Already in Use
```bash
streamlit run app.py --server.port 8502
```

### Dependencies Missing
```bash
pip install streamlit groq
```

### API Key Not Working
1. Check key at https://console.groq.com/
2. Ensure key has credits
3. Verify no extra spaces in key
