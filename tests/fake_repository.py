"""Repositorio en memoria con la misma interfaz que RestaurantRepository (para pruebas sin emulador)."""
import itertools


class FakeRestaurantRepository:
    def __init__(self):
        self.docs: dict[str, dict] = {}
        self._ids = itertools.count(1)

    def create(self, data):
        rid = f"r{next(self._ids)}"
        doc = {**data, "avgRating": 0, "numRatings": 0}
        self.docs[rid] = doc
        return doc | {"id": rid}

    def get(self, restaurant_id):
        doc = self.docs.get(restaurant_id)
        return doc | {"id": restaurant_id} if doc else None

    def list(self, category=None, city=None, price=None, order_by="name", limit=20, start_after=None):
        items = [d | {"id": i} for i, d in self.docs.items()]
        if category:
            items = [d for d in items if d["category"] == category]
        if city:
            items = [d for d in items if d["city"] == city]
        if price:
            items = [d for d in items if d["price"] == price]
        items.sort(key=lambda d: d[order_by], reverse=(order_by == "avgRating"))
        if start_after:
            ids = [d["id"] for d in items]
            if start_after in ids:
                items = items[ids.index(start_after) + 1 :]
        page = items[:limit]
        return page, (page[-1]["id"] if len(items) > limit else None)

    def update(self, restaurant_id, data):
        if restaurant_id not in self.docs:
            return None
        self.docs[restaurant_id].update(data)
        return self.get(restaurant_id)

    def delete(self, restaurant_id):
        return self.docs.pop(restaurant_id, None) is not None
