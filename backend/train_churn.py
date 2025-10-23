"""Enhanced churn training with feature engineering, cross-validation and SHAP explainability."""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import classification_report, roc_auc_score
import joblib
try:
    import shap
    import matplotlib.pyplot as plt
    _HAS_SHAP = True
except Exception:
    shap = None
    plt = None
    _HAS_SHAP = False
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'transactions.csv')
MODEL_OUT = os.path.join(os.path.dirname(__file__), 'models')


def prepare_features(df):
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    snapshot_date = df['transaction_date'].max() + pd.Timedelta(days=1)
    cust = df.groupby('customer_id').agg(
        recency=('transaction_date', lambda x: (snapshot_date - x.max()).days),
        frequency=('transaction_id','count'),
        monetary=('amount','sum'),
        avg_order=('amount','mean'),
        std_order=('amount','std')
    ).fillna(0)

    # Time-based features: orders in last 30/60/90 days
    df['days_since'] = (snapshot_date - df['transaction_date']).dt.days
    recent_counts = df[df['days_since']<=30].groupby('customer_id').size().rename('orders_30')
    recent_counts = recent_counts.reindex(cust.index, fill_value=0)
    cust = cust.join(recent_counts)

    # churn label: no orders in last 90 days
    cust['churn'] = (cust['recency'] > 90).astype(int)
    # cap extreme monetary
    cust['monetary'] = np.log1p(cust['monetary'])
    cust['avg_order'] = np.log1p(cust['avg_order'])
    cust['std_order'] = cust['std_order'].fillna(0)
    cust['orders_30'] = cust['orders_30'].astype(int)
    return cust.reset_index()


def train_and_explain():
    if not os.path.exists(DATA_PATH):
        raise SystemExit(f"Data file not found at {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)
    X = prepare_features(df)
    y = X['churn']
    features = ['recency','frequency','monetary','avg_order','std_order','orders_30']
    Xf = X[features]

    # cross-validated score
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    scores = cross_val_score(model, Xf, y, cv=cv, scoring='roc_auc')
    print('CV ROC AUC scores:', scores)
    print('Mean ROC AUC:', scores.mean())

    # fit final model
    X_train, X_test, y_train, y_test = train_test_split(Xf, y, test_size=0.2, random_state=42, stratify=y)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:,1]
    print(classification_report(y_test, y_pred))
    print('Test ROC AUC:', roc_auc_score(y_test, y_proba))

    os.makedirs(MODEL_OUT, exist_ok=True)
    model_path = os.path.join(MODEL_OUT, 'churn_model.joblib')
    joblib.dump({'model':model,'features':features}, model_path)
    print(f"Model saved to {model_path}")

    # SHAP explainability (small sample to speed up)
    if _HAS_SHAP:
        try:
            explainer = shap.TreeExplainer(model)
            sample = X_test.sample(min(100, len(X_test)), random_state=42)
            shap_values = explainer.shap_values(sample)
            plt.figure(figsize=(8,6))
            shap.summary_plot(shap_values, sample, show=False)
            shap_png = os.path.join(MODEL_OUT, 'shap_summary.png')
            plt.savefig(shap_png, bbox_inches='tight')
            plt.close()
            print(f"SHAP summary saved to {shap_png}")
        except Exception as e:
            print('SHAP generation failed:', e)
    else:
        print('\nSHAP is not installed in this environment. To enable SHAP explainability, install shap:')
        print('    python -m pip install shap')


if __name__ == '__main__':
    train_and_explain()
