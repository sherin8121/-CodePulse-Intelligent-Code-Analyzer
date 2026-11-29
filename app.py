from flask import Flask, render_template, request, jsonify
from analyzer import analyze_code

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")
    language = data.get("language", "python")
    if not isinstance(code, str) or not code.strip():
        return jsonify({"error": "Please enter some code to analyze."}), 400
    if len(code) > 50000:
        return jsonify({"error": "Code is too long. Maximum size is 50,000 characters."}), 400
    return jsonify(analyze_code(code, language))

if __name__ == "__main__":
    app.run(debug=True)
