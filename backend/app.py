from flask import Flask, jsonify, render_template, request as flask_request
from flask_cors import CORS
from routes.analyze import analyze_bp
from routes.report import report_bp

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}},
     allow_headers=["Content-Type"],
     methods=["GET", "POST", "OPTIONS"])

@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

app.register_blueprint(analyze_bp)
app.register_blueprint(report_bp)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/report")
def report_page():
    return render_template("report.html")

@app.route("/report/data")
def report_data():
    from routes.report import get_result
    job_id = flask_request.args.get("job_id", "")
    entry = get_result(job_id)
    if not entry:
        return jsonify({"error": "not found"}), 404
    return jsonify(entry)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)