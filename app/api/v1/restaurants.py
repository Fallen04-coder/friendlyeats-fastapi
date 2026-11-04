from fastapi import APIRouter, Depends, Query, Response

from app.api.deps import get_service
from app.domain.models import OrderBy
from app.domain.schemas import (
    RestaurantCreate,
    RestaurantPage,
    RestaurantResponse,
    RestaurantUpdate,
)
from app.services.restaurant_service import RestaurantService

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


@router.get("", response_model=RestaurantPage)
async def list_restaurants(
    category: str | None = None,
    city: str | None = None,
    price: int | None = Query(default=None, ge=1, le=3),
    order_by: OrderBy = "name",
    limit: int = Query(default=20, ge=1, le=100),
    start_after: str | None = None,
    service: RestaurantService = Depends(get_service),
):
    return service.list(
        category=category or None,
        city=city or None,
        price=price,
        order_by=order_by,
        limit=limit,
        start_after=start_after,
    )


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
async def get_restaurant(restaurant_id: str, service: RestaurantService = Depends(get_service)):
    return service.get(restaurant_id)


@router.post("", status_code=201, response_model=RestaurantResponse)
async def create_restaurant(
    payload: RestaurantCreate, service: RestaurantService = Depends(get_service)
):
    return service.create(payload)


@router.patch("/{restaurant_id}", response_model=RestaurantResponse)
async def update_restaurant(
    restaurant_id: str,
    payload: RestaurantUpdate,
    service: RestaurantService = Depends(get_service),
):
    return service.update(restaurant_id, payload)


@router.delete("/{restaurant_id}", status_code=204)
async def delete_restaurant(restaurant_id: str, service: RestaurantService = Depends(get_service)):
    service.delete(restaurant_id)
    return Response(status_code=204)
