from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter

from app.core.firebase import get_db
from app.domain.models import COLLECTION


class RestaurantRepository:
    """Único lugar de la app que habla con Firestore."""

    def __init__(self):
        self.collection = get_db().collection(COLLECTION)

    @staticmethod
    def _to_dict(doc) -> dict:
        return doc.to_dict() | {"id": doc.id}

    def create(self, data: dict) -> dict:
        ref = self.collection.document()  # ID automático
        data = {**data, "avgRating": 0, "numRatings": 0}
        ref.set(data)
        return data | {"id": ref.id}

    def get(self, restaurant_id: str) -> dict | None:
        doc = self.collection.document(restaurant_id).get()
        return self._to_dict(doc) if doc.exists else None

    def list(
        self,
        category: str | None = None,
        city: str | None = None,
        price: int | None = None,
        order_by: str = "name",
        limit: int = 20,
        start_after: str | None = None,
    ) -> tuple[list[dict], str | None]:
        query = self.collection
        if category:
            query = query.where(filter=FieldFilter("category", "==", category))
        if city:
            query = query.where(filter=FieldFilter("city", "==", city))
        if price:
            query = query.where(filter=FieldFilter("price", "==", price))

        direction = (
            firestore.Query.DESCENDING if order_by == "avgRating" else firestore.Query.ASCENDING
        )
        query = query.order_by(order_by, direction=direction)

        if start_after:
            last_doc = self.collection.document(start_after).get()
            if last_doc.exists:
                query = query.start_after(last_doc)

        # Pedimos uno de más para saber si existe otra página.
        docs = list(query.limit(limit + 1).stream())
        items = [self._to_dict(d) for d in docs[:limit]]
        next_cursor = items[-1]["id"] if len(docs) > limit else None
        return items, next_cursor

    def update(self, restaurant_id: str, data: dict) -> dict | None:
        ref = self.collection.document(restaurant_id)
        if not ref.get().exists:
            return None
        ref.update(data)
        return self.get(restaurant_id)

    def delete(self, restaurant_id: str) -> bool:
        ref = self.collection.document(restaurant_id)
        if not ref.get().exists:
            return False
        ref.delete()
        return True
