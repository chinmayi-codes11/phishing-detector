from flask import Flask, request, jsonify, render_template
import joblib
import json
import numpy as np
import os
import pandas as pd

app = Flask(__name__)

# Base directory
BASE = os.path.dirname(os.path.abspath(__file__))

# Load metadata safely
try:
    with open(os.path.join(BASE, 'model_metadata.json')) as f:
        metadata = json.load(f)
    FEATURE_COLS = metadata.get('feature_cols', [])
except Exception as e:
    print("Error loading metadata:", e)
    metadata = {}
    FEATURE_COLS = []

# Load model and scaler safely
try:
    model = joblib.load(os.path.join(BASE, 'phishing_model.pkl'))
    scaler = joblib.load(os.path.join(BASE, 'scaler.pkl'))
except Exception as e:
    print("Error loading model/scaler:", e)
    model = None
    scaler = None

# Feature descriptions
FEATURE_DESCRIPTIONS = {
    'IP_Address': 'Has IP Address in URL',
    'URLURL_Length': 'URL Length (long = suspicious)',
    'Shortining_Service': 'Uses URL Shortening Service',
    'having_At_Symbol': 'Has @ Symbol in URL',
    'double_slash_redirecting': 'Double Slash Redirecting',
    'Prefix_Suffix': 'Has - Prefix/Suffix in Domain',
    'having_Sub_Domain': 'Number of Sub Domains',
    'SSLfinal_State': 'SSL Certificate State',
    'Domain_registeration_length': 'Domain Registration Length',
    'Favicon': 'Favicon loaded from external domain',
    'port': 'Non-standard Port Used',
    'HTTPS_token': 'HTTPS Token in Domain Name',
    'Request_URL': 'External Objects Request URL',
    'URL_of_Anchor': 'URL in Anchor Tags',
    'Links_in_tags': 'Links in <Meta>, <Script>, <Link> Tags',
    'SFH': 'Server Form Handler (SFH)',
    'Submitting_to_email': 'Submitting Info to Email',
    'Abnormal_URL': 'Abnormal URL Pattern',
    'Redirect': 'Number of Redirects',
    'on_mouseover': 'onMouseOver Event Handler',
    'RightClick': 'Right Click Disabled',
    'popUpWidnow': 'Pop-Up Window Present',
    'Iframe': 'iFrame Redirection',
    'age_of_domain': 'Age of Domain',
    'DNSRecord': 'DNS Record Present',
    'web_traffic': 'Website Traffic Rank',
    'Page_Rank': 'Page Rank',
    'Google_Index': 'Indexed by Google',
    'Links_pointing_to_page': 'Links Pointing to Page',
    'Statistical_report': 'Statistical Report Flagged',
}


@app.route('/')
def index():
    return render_template('index.html', metadata=metadata)


@app.route('/api/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500

    data = request.get_json()

    if not data or 'features' not in data:
        return jsonify({'error': 'Invalid input'}), 400

    features_input = data.get('features', {})

    # Build feature vector safely
    feature_vector = []
    for col in FEATURE_COLS:
        try:
            val = int(features_input.get(col, 0))
        except:
            val = 0
        feature_vector.append(val)

    X = pd.DataFrame([feature_vector], columns=FEATURE_COLS)

    # Apply scaler if needed
    if scaler:
        X = scaler.transform(X)

    # Predict safely
    try:
        prob = model.predict_proba(X)[0]
        pred = model.predict(X)[0]
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500

    # Feature importance
    contributions = []
    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_

        for i, col in enumerate(FEATURE_COLS):
            contributions.append({
                'feature': FEATURE_DESCRIPTIONS.get(col, col),
                'value': feature_vector[i],
                'importance': round(float(importances[i]) * 100, 2)
            })

        contributions.sort(key=lambda x: x['importance'], reverse=True)

    return jsonify({
        'prediction': int(pred),
        'label': 'Phishing' if pred == 1 else 'Legitimate',
        'confidence': round(float(prob[pred]) * 100, 1),
        'phishing_prob': round(float(prob[1]) * 100, 1),
        'legitimate_prob': round(float(prob[0]) * 100, 1),
        'top_contributors': contributions[:8]
    })


@app.route('/api/metadata')
def get_metadata():
    return jsonify(metadata)


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)