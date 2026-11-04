from fastapi import HTTPException

from app.domain.models import RestaurantNotFound
from app.domain.schemas import RestaurantCreate, RestaurantUpdate
from app.repositories.restaurant_repository import RestaurantRepository


class RestaurantService:
    def __init__(self, repository: RestaurantRepository | None = None):
        self.repository = repository or RestaurantRepository()

    def create(self, payload: RestaurantCreate) -> dict:
        return self.repository.create(payload.model_dump())

    def get(self, restaurant_id: str) -> dict:
        restaurant = self.repository.get(restaurant_id)
        if restaurant is None:
            raise RestaurantNotFound(restaurant_id)
        return restaurant

    def list(self, **filters) -> dict:
        items, next_cursor = self.repository.list(**filters)
        return {"items": items, "next_cursor": next_cursor}

    def update(self, restaurant_id: str, payload: RestaurantUpdate) -> dict:
        data = payload.model_dump(exclude_unset=True)
        if not data:
            raise HTTPException(status_code=400, detail="No hay campos para actualizar")
        restaurant = self.repository.update(restaurant_id, data)
        if restaurant is None:
            raise RestaurantNotFound(restaurant_id)
        return restaurant

    def delete(self, restaurant_id: str) -> None:
        if not self.repository.delete(restaurant_id):
            raise RestaurantNotFound(restaurant_id)
