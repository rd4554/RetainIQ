from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
from datetime import datetime
from typing import Optional
import os
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RetainIQ API")

# Allow CORS from local frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'transactions.csv')

class RFMRequest(BaseModel):
    as_of_date: Optional[str] = None  # YYYY-MM-DD
    min_recency: Optional[int] = None


@app.get('/')
def root():
    return {"message": "RetainIQ API. Endpoints: /rfm, /cohort, /churn_train"}


@app.get('/rfm')
def rfm(as_of_date: Optional[str] = None):
    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=404, detail=f"Data file not found at {DATA_PATH}")
    df = pd.read_csv(DATA_PATH, parse_dates=['transaction_date'])
    if as_of_date:
        as_of = pd.to_datetime(as_of_date)
    else:
        as_of = df['transaction_date'].max() + pd.Timedelta(days=1)

    # compute R, F, M per customer
    rfm = df.groupby('customer_id').agg({
        'transaction_date': lambda x: (as_of - x.max()).days,
        'transaction_id': 'count',
        'amount': 'sum'
    }).rename(columns={'transaction_date': 'recency', 'transaction_id': 'frequency', 'amount': 'monetary'})

    # assign RFM scores (1-5)
    r_labels = pd.qcut(rfm['recency'], 5, labels=[5,4,3,2,1])
    f_labels = pd.qcut(rfm['frequency'].rank(method='first'), 5, labels=[1,2,3,4,5])
    m_labels = pd.qcut(rfm['monetary'], 5, labels=[1,2,3,4,5])
    rfm['R'] = r_labels.astype(int)
    rfm['F'] = f_labels.astype(int)
    rfm['M'] = m_labels.astype(int)
    rfm['RFM_Score'] = rfm['R'].map(str) + rfm['F'].map(str) + rfm['M'].map(str)
    rfm = rfm.reset_index()
    return rfm.head(500).to_dict(orient='records')


@app.get('/cohort')
def cohort(window_months: int = 3):
    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=404, detail=f"Data file not found at {DATA_PATH}")
    df = pd.read_csv(DATA_PATH, parse_dates=['transaction_date'])
    df['order_month'] = df['transaction_date'].dt.to_period('M')
    df['cohort_month'] = df.groupby('customer_id')['transaction_date'].transform('min').dt.to_period('M')
    cohort_data = df.groupby(['cohort_month','order_month']).agg({'customer_id':'nunique'}).reset_index()
    cohort_pivot = cohort_data.pivot_table(index='cohort_month', columns='order_month', values='customer_id')
    cohort_pivot = cohort_pivot.fillna(0).astype(int)
    return cohort_pivot.to_dict()


@app.get('/health')
def health():
    return {"status":"ok"}
