from typing import Optional, Literal
from fastapi import APIRouter, Depends, Query, status
from database.mongo import get_database
from repository.book_repository import BookRepository
from schemas.book import Book, BookCreate, BookStatus
from services.book_service import (
    get_all_books_service,
    get_book_service,
    create_book_service,
    delete_book_service,
)

router = APIRouter()


async def get_book_repository(database=Depends(get_database)):
    return BookRepository(database)


@router.get("/", response_model=list[Book], status_code=status.HTTP_200_OK)
async def read_books(
    status_filter: Optional[BookStatus] = Query(default=None, alias="status"),
    author: Optional[str] = None,
    sort_by: Optional[Literal["title", "year"]] = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    repository: BookRepository = Depends(get_book_repository),
):
    return await get_all_books_service(
        repository=repository,
        status=status_filter,
        author=author,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@router.get("/{book_id}", response_model=Book, status_code=status.HTTP_200_OK)
async def read_book(
    book_id: str,
    repository: BookRepository = Depends(get_book_repository),
):
    return await get_book_service(repository, book_id)


@router.post("/", response_model=Book, status_code=status.HTTP_201_CREATED)
async def create_new_book(
    book: BookCreate,
    repository: BookRepository = Depends(get_book_repository),
):
    return await create_book_service(repository, book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_existing_book(
    book_id: str,
    repository: BookRepository = Depends(get_book_repository),
):
    await delete_book_service(repository, book_id)
    return None
