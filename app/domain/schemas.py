from pydantic import BaseModel, ConfigDict, Field, field_validator


def _clean_url(value):
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    if not value.startswith(("http://", "https://")):
        raise ValueError("photoUrl debe empezar con http:// o https://")
    if len(value) > 500:
        raise ValueError("photoUrl es demasiado larga (máx. 500)")
    return value


class RestaurantBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    city: str = Field(min_length=1, max_length=50)
    price: int = Field(ge=1, le=3)
    photoUrl: str | None = None

    _check_url = field_validator("photoUrl", mode="before")(_clean_url)


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantUpdate(BaseModel):
    """Solo campos editables; avgRating y numRatings no se pueden modificar."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    city: str | None = Field(default=None, min_length=1, max_length=50)
    price: int | None = Field(default=None, ge=1, le=3)
    photoUrl: str | None = None

    _check_url = field_validator("photoUrl", mode="before")(_clean_url)


class RestaurantResponse(RestaurantBase):
    id: str
    avgRating: float = 0
    numRatings: int = 0


class RestaurantPage(BaseModel):
    items: list[RestaurantResponse]
    next_cursor: str | None = None
