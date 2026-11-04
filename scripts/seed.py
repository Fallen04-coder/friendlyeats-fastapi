"""Carga 10 restaurantes de prueba. Usa set() con ID fijo, así que se puede ejecutar varias veces sin duplicar."""
from app.core.firebase import get_db
from app.domain.models import COLLECTION

RESTAURANTS = [
    ("seed-01", "La Abuela", "Mexicana", "Puebla", 2, "https://images.unsplash.com/photo-1552566626-52f8b828add9", 4.5, 20),
    ("seed-02", "Pizza Central", "Pizza", "Puebla", 1, "https://images.unsplash.com/photo-1513104890138-7c749659a591", 4.0, 12),
    ("seed-03", "El Mural de los Poblanos", "Mexicana", "Puebla", 3, None, 4.7, 85),
    ("seed-04", "Tacos Arabes Don Pepe", "Tacos", "Puebla", 1, None, 4.6, 140),
    ("seed-05", "Sushi Angelópolis", "Japonesa", "Puebla", 3, None, 4.2, 33),
    ("seed-06", "Cemitas La Poblanita", "Mexicana", "Puebla", 1, None, 4.4, 61),
    ("seed-07", "Trattoria Cholula", "Italiana", "Cholula", 2, None, 4.3, 27),
    ("seed-08", "Café Zócalo", "Cafetería", "Cholula", 1, None, 4.1, 18),
    ("seed-09", "Mariscos El Faro", "Mariscos", "Atlixco", 2, None, 3.9, 9),
    ("seed-10", "Parrilla Los Fuertes", "Carnes", "Puebla", 3, None, 4.8, 52),
]

if __name__ == "__main__":
    collection = get_db().collection(COLLECTION)
    for rid, name, category, city, price, photo, rating, count in RESTAURANTS:
        collection.document(rid).set(
            {
                "name": name,
                "category": category,
                "city": city,
                "price": price,
                "photoUrl": photo,
                "avgRating": rating,
                "numRatings": count,
            }
        )
    print(f"Datos semilla creados: {len(RESTAURANTS)} restaurantes")
