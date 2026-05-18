from bson import ObjectId


class BookRepository:
    def __init__(self, database):
        self.collection = database["books"]

    async def get_books(
        self,
        status=None,
        author=None,
        sort_by=None,
        limit: int = 10,
        offset: int = 0,
    ):
        query = {}

        if status:
            query["status"] = status.value if hasattr(status, "value") else status

        if author:
            query["author"] = {"$regex": f"^{author}$", "$options": "i"}

        sort = None

        if sort_by == "title":
            sort = [("title", 1)]

        if sort_by == "year":
            sort = [("year", 1)]

        cursor = self.collection.find(query).skip(offset).limit(limit)

        if sort:
            cursor = cursor.sort(sort)

        books = await cursor.to_list(length=limit)
        return books

    async def get_book_by_id(self, book_id: str):
        if not ObjectId.is_valid(book_id):
            return None

        return await self.collection.find_one({"_id": ObjectId(book_id)})

    async def create_book(self, book_data: dict):
        result = await self.collection.insert_one(book_data)
        book = await self.collection.find_one({"_id": result.inserted_id})
        return book

    async def delete_book(self, book_id: str):
        if not ObjectId.is_valid(book_id):
            return 0

        result = await self.collection.delete_one({"_id": ObjectId(book_id)})
        return result.deleted_count
