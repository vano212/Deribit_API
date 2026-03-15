from fastapi.testclient import TestClient
import pytest
from app.main import app

client = TestClient(app)

def test_root_redirect():
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (307, 308)

def test_validation_errors():
    response_last = client.get("/prices/last")
    assert response_last.status_code == 422

    response_filter = client.get("/prices/filter?ticker=btc_usd&start_ts=100")
    assert response_filter.status_code == 422

def test_not_found_logic():
    response = client.get("/prices/last?ticker=non_existent_coin_999")
    assert response.status_code == 404