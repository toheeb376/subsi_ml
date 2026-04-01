# 🛍️ Subsi ML Intelligence Dashboard

**E-Commerce AI Analytics Platform** | ToheebBI Consulting 2026

## 🤖 ML Models Deployed

| Model | Algorithm | Purpose | Metric |
|-------|-----------|---------|--------|
| Revenue Forecast | XGBoost Regressor | Predict daily revenue 7–90 days ahead | R² = 0.49 |
| Churn Prediction | Random Forest Classifier | Identify at-risk customers | Acc = 100% |
| Demand Forecast | XGBoost Regressor | Predict product unit demand | MAE = 0.59 |
| Anomaly Detection | Isolation Forest | Flag unusual revenue days | 37 anomalies |

## 📊 Dashboard Tabs

1. **Revenue Forecast** — XGBoost time-series forecast with confidence bands + feature importance
2. **Churn Analysis** — Customer churn probability, risk segments, RFM scoring
3. **Demand Forecast** — Per-product unit demand forecasting + category heatmap
4. **Anomaly Detection** — Isolation Forest daily revenue anomalies + 3D scatter
5. **Geo & Segments** — State/tier/channel breakdowns + 3D RFM customer map

## 🚀 Run Locally

```bash
pip install -r requirements.txt
python generate_data_and_models.py  # trains models first
streamlit run app.py
```

## ☁️ Deploy to Streamlit Cloud

1. Push entire folder to GitHub
2. Connect repo at share.streamlit.io
3. Set main file: `app.py`
4. Deploy ✅

## 🏗️ Tech Stack

- **Streamlit** — dashboard framework
- **XGBoost** — revenue & demand forecasting
- **scikit-learn** — Random Forest churn + Isolation Forest anomaly
- **Plotly** — interactive charts including 3D scatter
- **pandas / numpy** — data pipeline

---
Built by **ToheebBI Consulting** · Surulere, Lagos, Nigeria  
[toheeb376.github.io/TOHEEB-BI/](https://toheeb376.github.io/TOHEEB-BI/)
