import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_service
from app.main import app
from app.services.restaurant_service import RestaurantService
from tests.fake_repository import FakeRestaurantRepository


@pytest.fixture
def client():
    service = RestaurantService(repository=FakeRestaurantRepository())
    app.dependency_overrides[get_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def payload():
    return {"name": "Restaurante Test", "category": "Mexicana", "city": "Puebla", "price": 2}
