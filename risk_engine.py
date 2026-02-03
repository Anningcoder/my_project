# risk_engine.py

def calculate_risk(phish_clicks, training_score, mfa_enabled):
    risk = 0

    risk += phish_clicks * 20

    if training_score < 70:
        risk += 20

    if not mfa_enabled:
        risk += 30

    if risk >= 60:
        level = "High"
    elif risk >= 30:
        level = "Medium"
    else:
        level = "Low"

    return risk, level
