from pathlib import Path
from urllib.parse import urlencode

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.deps import get_service
from app.api.v1.restaurants import router as restaurants_router
from app.core.config import settings
from app.domain.models import RestaurantNotFound
from app.services.restaurant_service import RestaurantService

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title=settings.APP_NAME)
app.include_router(restaurants_router, prefix="/api/v1")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


@app.exception_handler(RestaurantNotFound)
async def restaurant_not_found_handler(request: Request, exc: RestaurantNotFound):
    message = "Restaurante no encontrado"
    if request.url.path.startswith("/api/"):
        return JSONResponse(status_code=404, content={"detail": message})
    return templates.TemplateResponse(request, "error.html", {"message": message}, status_code=404)


@app.get("/health")
async def health():
    return {"status": "ok"}


# ---------- Vistas HTML ----------


@app.get("/")
async def home(
    request: Request,
    city: str = "",
    category: str = "",
    price: str = "",
    order_by: str = "name",
    after: str = "",
    deleted: str = "",
    service: RestaurantService = Depends(get_service),
):
    price_value = int(price) if price in ("1", "2", "3") else None
    order_value = order_by if order_by in ("name", "avgRating") else "name"
    page = service.list(
        city=city.strip() or None,
        category=category.strip() or None,
        price=price_value,
        order_by=order_value,
        limit=20,
        start_after=after or None,
    )
    filters = {"city": city, "category": category, "price": price, "order_by": order_value}
    base_qs = urlencode({k: v for k, v in filters.items() if v})
    return templates.TemplateResponse(
        request,
        "restaurants.html",
        {
            "restaurants": page["items"],
            "next_cursor": page["next_cursor"],
            "filters": filters,
            "base_qs": base_qs,
            "deleted": bool(deleted),
        },
    )


@app.get("/restaurants/new")
async def new_restaurant_form(request: Request):
    return templates.TemplateResponse(request, "restaurant_form.html", {"restaurant": None})


@app.get("/restaurants/{restaurant_id}")
async def restaurant_detail(
    request: Request, restaurant_id: str, service: RestaurantService = Depends(get_service)
):
    restaurant = service.get(restaurant_id)
    return templates.TemplateResponse(request, "restaurant_detail.html", {"restaurant": restaurant})


@app.get("/restaurants/{restaurant_id}/edit")
async def edit_restaurant_form(
    request: Request, restaurant_id: str, service: RestaurantService = Depends(get_service)
):
    restaurant = service.get(restaurant_id)
    return templates.TemplateResponse(request, "restaurant_form.html", {"restaurant": restaurant})
