from typing import Literal, TypedDict

COLLECTION = "restaurants"
OrderBy = Literal["name", "avgRating"]


class Restaurant(TypedDict):
    id: str
    name: str
    category: str
    city: str
    price: int
    photoUrl: str | None
    avgRating: float
    numRatings: int


class RestaurantNotFound(Exception):
    """El restaurante solicitado no existe en Firestore."""
