import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from mongomock_motor import AsyncMongoMockClient

from main import app
from database.mongo import get_database


test_client = AsyncMongoMockClient()
test_database = test_client["test_books"]


async def override_get_database():
    return test_database


app.dependency_overrides[get_database] = override_get_database


@pytest_asyncio.fixture(autouse=True)
async def clear_database():
    await test_database["books"].delete_many({})
    yield
    await test_database["books"].delete_many({})


@pytest.mark.asyncio
async def test_create_book():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/books/", json={
            "title": "Clean Code",
            "author": "Robert Martin",
            "description": "Book about clean code",
            "status": "available",
            "year": 2008
        })

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Clean Code"
    assert "_id" in data


@pytest.mark.asyncio
async def test_get_all_books_with_limit_offset_pagination():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for i in range(5):
            await client.post("/books/", json={
                "title": f"Book {i}",
                "author": "Author",
                "description": "Description",
                "status": "available",
                "year": 2020 + i
            })

        response = await client.get("/books/?limit=2&offset=1")

    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_book_by_id():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        created = await client.post("/books/", json={
            "title": "Book One",
            "author": "Author One",
            "description": "Description",
            "status": "available",
            "year": 2021
        })

        book_id = created.json()["_id"]
        response = await client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json()["_id"] == book_id


@pytest.mark.asyncio
async def test_get_book_by_wrong_id_returns_404():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/books/111111111111111111111111")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_book_is_idempotent():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        book_id = "111111111111111111111111"

        response1 = await client.delete(f"/books/{book_id}")
        response2 = await client.delete(f"/books/{book_id}")

    assert response1.status_code == 204
    assert response2.status_code == 204


@pytest.mark.asyncio
async def test_filter_by_status():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/books/", json={
            "title": "Available Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2020
        })

        await client.post("/books/", json={
            "title": "Issued Book",
            "author": "Author",
            "description": "Description",
            "status": "issued",
            "year": 2021
        })

        response = await client.get("/books/?status=available")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "available"


@pytest.mark.asyncio
async def test_sort_by_year():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/books/", json={
            "title": "New Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2023
        })

        await client.post("/books/", json={
            "title": "Old Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2000
        })

        response = await client.get("/books/?sort_by=year")

    assert response.status_code == 200
    assert response.json()[0]["year"] == 2000
