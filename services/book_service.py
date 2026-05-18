from fastapi import HTTPException
from repository.book_repository import BookRepository


async def get_all_books_service(
    repository: BookRepository,
    status=None,
    author=None,
    sort_by=None,
    limit: int = 10,
    offset: int = 0,
):
    return await repository.get_books(
        status=status,
        author=author,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


async def get_book_service(repository: BookRepository, book_id: str):
    book = await repository.get_book_by_id(book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


async def create_book_service(repository: BookRepository, book_data):
    return await repository.create_book(book_data.model_dump())


async def delete_book_service(repository: BookRepository, book_id: str):
    await repository.delete_book(book_id)
