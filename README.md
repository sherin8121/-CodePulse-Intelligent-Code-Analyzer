# CodePulse – Intelligent Code Error Analyzer

A student-project prototype built with Python Flask, HTML, CSS and JavaScript.

## Features
- Analyze Python syntax using Python's AST parser.
- Basic bracket-balance and TODO/FIXME checks for JavaScript, Java and C.
- Display errors, warnings, suggestions and a simple code-health score.
- Responsive dark dashboard UI.
- Code is analyzed as text; the application does **not** execute submitted code.

## Setup (Windows)
1. Install Python 3.10 or newer.
2. Extract the ZIP and open the `CodePulse` folder in VS Code.
3. Open a terminal in this folder.
4. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Start the app:
   ```bash
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

## Setup (Linux / macOS)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000.

## Project structure
```
CodePulse/
├── app.py
├── analyzer.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── app.js
    └── style.css
```

## Important scope note
Python receives syntax parsing plus lightweight checks. JavaScript, Java and C currently receive basic text-level checks, not full compiler-grade analysis. The score is a heuristic indicator, not a formal quality or security rating. Do not deploy the Flask development server publicly.
