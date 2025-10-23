"""Generate synthetic Flipkart-like transaction data for demonstration.

Outputs a CSV with columns: transaction_id, customer_id, transaction_date, amount, category
"""
import argparse
import csv
import random
from datetime import datetime, timedelta

CATEGORIES = ["Mobiles", "Fashion", "Home & Kitchen", "Electronics", "Books", "Beauty"]


def random_date(start, end):
    delta = end - start
    int_delta = delta.days
    return start + timedelta(days=random.randint(0, int_delta))


def generate_transactions(n_customers=1000, n_transactions=5000, start_date=None, end_date=None):
    if start_date is None:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
    transactions = []
    for t in range(n_transactions):
        customer_id = random.randint(1, n_customers)
        tx_date = random_date(start_date, end_date)
        amount = round(random.expovariate(1/50) + random.uniform(5, 2000), 2)
        category = random.choice(CATEGORIES)
        transactions.append((t+1, customer_id, tx_date.strftime("%Y-%m-%d"), amount, category))
    return transactions


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='data/transactions.csv')
    parser.add_argument('--n-customers', type=int, default=1000)
    parser.add_argument('--n-transactions', type=int, default=5000)
    args = parser.parse_args()

    txs = generate_transactions(n_customers=args.n_customers, n_transactions=args.n_transactions)
    with open(args.output, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['transaction_id', 'customer_id', 'transaction_date', 'amount', 'category'])
        for r in txs:
            writer.writerow(r)
    print(f"Wrote {len(txs)} transactions to {args.output}")
