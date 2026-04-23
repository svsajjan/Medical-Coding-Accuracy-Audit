from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    file = request.files["file"]
    df = pd.read_csv(file)

    # Create hasError column
    df["hasError"] = df["errorType"].notna()

    # Rule-based Risk Score
    def rule_score(row):
        score = 0
        if row["hasError"]:
            score += 40
        if row["claimAmount"] > 50000:
            score += 30
        if row["processingTime"] > 7:
            score += 30
        return score

    df["finalRisk"] = df.apply(rule_score, axis=1)

    error_rate = df["hasError"].mean() * 100
    avg_risk = df["finalRisk"].mean()
    high_risk = (df["finalRisk"] > 50).sum()

    # Decision Recommendation Logic
    if error_rate > 40:
        recommendation = "High operational risk detected. Immediate review and automation controls recommended."
    elif high_risk > 0:
        recommendation = "Some claims are high risk. Manual review is recommended before submission."
    else:
        recommendation = "System performance is stable. Claims can proceed with standard monitoring."

    return render_template(
        "result.html",
        error_rate=round(error_rate, 2),
        avg_risk=round(avg_risk, 2),
        high_risk=int(high_risk),
        recommendation=recommendation
    )

if __name__ == "__main__":
    app.run(debug=True)
