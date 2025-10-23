import json
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from backend import app as _app

client = TestClient(_app.app)


def test_health():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json().get('status') == 'ok'


def test_rfm_exists():
    r = client.get('/rfm')
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    if len(data)>0:
        sample = data[0]
        assert 'customer_id' in sample
        assert 'recency' in sample
