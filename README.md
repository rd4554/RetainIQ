# RetainIQ — Customer Purchase Pattern Analysis

This repository contains a minimal end-to-end project demonstrating customer retention analysis using RFM segmentation, cohort analysis, and churn prediction.

What is included

- data/: sample data generator (synthetic Flipkart-like transactions)
- backend/: FastAPI backend to run RFM segmentation, cohort SQL queries and train a churn model
- frontend/: simple static frontend that calls backend endpoints and displays charts

Quick start (Windows PowerShell)

1. Create a Python virtual environment and activate it:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install backend dependencies:

```powershell
pip install -r backend/requirements.txt
```

3. Generate sample data and run backend:

```powershell
python data/generate_sample_data.py --output data/transactions.csv --n-customers 1000 --n-transactions 5000
uvicorn backend.app:app --reload --port 8000
```

4. Open `frontend/index.html` in your browser (or serve with a static server) to view basic charts.

Files of interest

- `data/generate_sample_data.py`: generates synthetic e-commerce transactions
- `backend/app.py`: FastAPI application exposing endpoints for RFM and cohort analysis
- `backend/train_churn.py`: script to train a churn model using logistic regression
- `frontend/index.html`: simple UI

Notes

- This scaffold is minimal and intended for demonstration and iterative improvements.
- For Power BI / Excel dashboards: export results from backend endpoints as CSV and import into Power BI or Excel.

Next steps

- Connect to a real dataset (e.g., Kaggle E-Commerce Transactions) by replacing `data/transactions.csv`.
- Improve frontend visualizations (use Chart.js or Power BI embedding).
- Add unit tests and Dockerfiles for deployment.
