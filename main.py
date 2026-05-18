from fastapi import FastAPI
from api.books import router as books_router

app = FastAPI(title="Library API Lab 4 MongoDB")

app.include_router(books_router, prefix="/books", tags=["Books"])


@app.get("/")
async def root():
    return {"message": "Library API Lab 4 MongoDB is running"}
