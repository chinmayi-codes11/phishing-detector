# PhishGuard AI — Phishing URL Detector

A machine learning web application that detects phishing URLs with **97.4% accuracy** using a Random Forest classifier trained on 11,055 URLs.

## 🚀 Quick Start

### Requirements
- Python 3.8+
- pip

### Installation & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the application
python app.py
```

Open http://localhost:5000 in your browser.

---

## 📁 Project Structure

```
phishing_detector/
├── app.py                  # Flask web application
├── phishing_model.pkl      # Trained Random Forest model
├── scaler.pkl              # StandardScaler (for Logistic Regression)
├── model_metadata.json     # Model metrics + feature importances
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Frontend UI
└── README.md
```

---

## 🤖 Model Details

| Model               | Accuracy | F1 Score | ROC-AUC |
|---------------------|----------|----------|---------|
| **Random Forest**   | **97.4%**| **97.7%**| **99.8%**|
| Gradient Boosting   | 95.7%    | 96.2%    | 99.4%   |
| Logistic Regression | 92.9%    | 93.7%    | 98.1%   |

- **Dataset**: 11,055 URLs (6,157 phishing + 4,898 legitimate)
- **Train/Test Split**: 80% / 20% (stratified)
- **Features**: 30 URL characteristics
- **Algorithm**: Random Forest with 200 estimators

---

## 🌐 Deploy to Production

### Using Gunicorn (recommended)

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Using Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

```bash
docker build -t phishguard .
docker run -p 5000:5000 phishguard
```

### Deploy to Railway / Render / Heroku

1. Push to GitHub
2. Connect to Railway/Render
3. Set start command: `gunicorn app:app`
4. Deploy!

---

## 📡 API Reference

### POST /api/predict

Predicts whether a URL is phishing based on feature values.

**Request Body:**
```json
{
  "features": {
    "IP_Address": -1,
    "SSLfinal_State": -1,
    "age_of_domain": -1,
    "DNSRecord": -1,
    ...
  }
}
```

Feature values: `-1` (phishing indicator), `0` (suspicious), `1` (legitimate)

**Response:**
```json
{
  "prediction": 1,
  "label": "Phishing",
  "confidence": 98.3,
  "phishing_prob": 98.3,
  "legitimate_prob": 1.7,
  "top_contributors": [
    {"feature": "SSL Certificate State", "value": -1, "importance": 32.85},
    ...
  ]
}
```

### GET /api/metadata

Returns model training metadata, performance metrics, and feature importances.

---

## 🔬 Feature Reference

Each feature takes values: `-1` (phishing), `0` (suspicious), `1` (legitimate)

| Feature | Description |
|---------|-------------|
| IP_Address | Whether the URL uses an IP address instead of a domain |
| URLURL_Length | Length of the URL |
| SSLfinal_State | SSL certificate status |
| Domain_registeration_length | How long the domain is registered |
| age_of_domain | Age of the domain |
| DNSRecord | Whether DNS record exists |
| web_traffic | Website traffic rank |
| URL_of_Anchor | Links in anchor tags |
| ... | (30 features total) |

---

## 📜 License

MIT License — Free to use and modify.
