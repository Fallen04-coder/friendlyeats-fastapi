API = "/api/v1/restaurants"


def create(client, **overrides):
    data = {"name": "Restaurante Test", "category": "Mexicana", "city": "Puebla", "price": 2}
    data.update(overrides)
    return client.post(API, json=data)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_restaurant(client, payload):
    response = client.post(API, json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["name"] == "Restaurante Test"
    assert body["avgRating"] == 0
    assert body["numRatings"] == 0


def test_create_ignores_client_rating(client, payload):
    body = client.post(API, json=payload | {"avgRating": 5, "numRatings": 99}).json()
    assert body["avgRating"] == 0 and body["numRatings"] == 0


def test_invalid_price(client, payload):
    assert client.post(API, json=payload | {"price": 10}).status_code == 422
    assert client.post(API, json=payload | {"price": 0}).status_code == 422


def test_invalid_fields(client, payload):
    assert client.post(API, json=payload | {"name": ""}).status_code == 422
    assert client.post(API, json=payload | {"photoUrl": "no-es-url"}).status_code == 422
    assert client.post(API, json={"name": "Solo nombre"}).status_code == 422


def test_get_restaurant_and_404(client):
    rid = create(client).json()["id"]
    assert client.get(f"{API}/{rid}").status_code == 200
    missing = client.get(f"{API}/no-existe")
    assert missing.status_code == 404
    assert missing.json() == {"detail": "Restaurante no encontrado"}


def test_list_and_filters(client):
    create(client, name="A", city="Puebla", category="Pizza", price=1)
    create(client, name="B", city="Cholula", category="Pizza", price=2)
    create(client, name="C", city="Puebla", category="Tacos", price=2)
    assert len(client.get(API).json()["items"]) == 3
    assert [r["name"] for r in client.get(API, params={"city": "Puebla"}).json()["items"]] == ["A", "C"]
    assert [r["name"] for r in client.get(API, params={"category": "Pizza"}).json()["items"]] == ["A", "B"]
    assert [r["name"] for r in client.get(API, params={"price": 2}).json()["items"]] == ["B", "C"]
    combo = client.get(API, params={"city": "Puebla", "price": 2}).json()["items"]
    assert [r["name"] for r in combo] == ["C"]
    assert client.get(API, params={"price": 9}).status_code == 422


def test_list_pagination(client):
    for i in range(5):
        create(client, name=f"R{i}")
    first = client.get(API, params={"limit": 2}).json()
    assert len(first["items"]) == 2 and first["next_cursor"]
    second = client.get(API, params={"limit": 2, "start_after": first["next_cursor"]}).json()
    assert [r["name"] for r in second["items"]] == ["R2", "R3"]
    last = client.get(API, params={"limit": 2, "start_after": second["next_cursor"]}).json()
    assert [r["name"] for r in last["items"]] == ["R4"] and last["next_cursor"] is None


def test_update_only_sent_fields(client):
    rid = create(client).json()["id"]
    response = client.patch(f"{API}/{rid}", json={"name": "Nuevo nombre"})
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Nuevo nombre"
    assert body["city"] == "Puebla"


def test_update_rejects_protected_fields(client):
    rid = create(client).json()["id"]
    assert client.patch(f"{API}/{rid}", json={"avgRating": 5}).status_code == 422


def test_update_empty_and_missing(client):
    rid = create(client).json()["id"]
    assert client.patch(f"{API}/{rid}", json={}).status_code == 400
    assert client.patch(f"{API}/no-existe", json={"name": "X"}).status_code == 404


def test_delete(client):
    rid = create(client).json()["id"]
    assert client.delete(f"{API}/{rid}").status_code == 204
    assert client.get(f"{API}/{rid}").status_code == 404
    assert client.delete(f"{API}/{rid}").status_code == 404


def test_html_views(client):
    rid = create(client, name="La Abuela").json()["id"]
    home = client.get("/")
    assert home.status_code == 200 and "La Abuela" in home.text and "Ver detalles" in home.text
    assert "La Abuela" in client.get("/", params={"city": "Puebla", "price": ""}).text
    assert "La Abuela" not in client.get("/", params={"city": "Otra"}).text
    detail = client.get(f"/restaurants/{rid}")
    assert detail.status_code == 200 and "Editar" in detail.text and "Eliminar" in detail.text
    assert client.get("/restaurants/new").status_code == 200
    assert "La Abuela" in client.get(f"/restaurants/{rid}/edit").text
    assert client.get("/restaurants/no-existe").status_code == 404
    assert client.get("/static/css/styles.css").status_code == 200
