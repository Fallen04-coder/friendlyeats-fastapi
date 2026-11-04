from functools import lru_cache

from app.services.restaurant_service import RestaurantService


@lru_cache
def get_service() -> RestaurantService:
    return RestaurantService()
