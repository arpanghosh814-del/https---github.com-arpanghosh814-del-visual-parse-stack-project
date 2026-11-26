from flask import Flask, render_template, request, jsonify
from parser import parse_expression

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/parse", methods=["POST"])
def parse_api():
    data = request.get_json(silent=True) or {}
    expression = data.get("expression", "")
    try:
        result = parse_expression(expression)
        return jsonify({"ok": True, **result})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400

if __name__ == "__main__":
    app.run(debug=True)
