# Development helper: generate data, start backend and serve frontend
# Run from project root in PowerShell

python data/generate_sample_data.py --output data/transactions.csv --n-customers 1000 --n-transactions 5000;
Start-Process -NoNewWindow -FilePath powershell -ArgumentList "-NoExit","-Command","python -m uvicorn backend.app:app --port 8000 --reload";
Write-Host "You can open frontend/index.html in your browser or serve it with a static server"
