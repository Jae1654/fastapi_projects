from fastapi import FastAPI, Body, Path, Query, HTTPException
from pydantic import BaseModel, Field
from starlette import status

from typing import Optional

app = FastAPI()

class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int
    
    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date

class BookRequest(BaseModel):
    id: Optional[int] = Field(description="ID is not needed on create", default=None)
    title: str = Field(min_length=3)
    author: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100) 
    rating: int = Field(gt=0, lt=6) # gt: greater than, lt: less than
    published_date: int = Field(gt=0, lt=2027)
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Computer Science Pro",
                    "author": "codingwithjae",
                    "description": "A very nice book!",
                    "rating": 5,
                    "published_date": 2025
                }
            ]
        }
    }

BOOKS = [
    Book(1, 'computer science Pro','codingwithjae','A very nice book!', 5, 2025),
    Book(2, 'Python 101','codingwithjae','A greate book!', 4, 2024),
    Book(3, 'Harry Potter','JK Rowling','A magic book!', 5, 2023),
    Book(4, 'Clean Code','Robert C. Martin','A book about clean code!', 2, 2022),
    Book(5, 'The Great Gatsby','F. Scott Fitzgerald','A book about the great gatsby!', 3, 2021),
    Book(6, 'The Lord of the Rings','J.R.R. Tolkien','A book about the lord of the rings!', 5, 2020),
]


@app.get("/books", status_code=status.HTTP_200_OK)
def read_all_books():
    return BOOKS

@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
def read_book(book_id: int = Path(gt=0)):
    for book in BOOKS:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Item not found")

@app.get("/books/", status_code=status.HTTP_200_OK)
def read_book_by_rating(book_rating: int = Query(gt=0, lt=6)):
    books_to_return = []
    for book in BOOKS:
        if book.rating == book_rating:
            books_to_return.append(book)
    return books_to_return

@app.get("/books/published/", status_code=status.HTTP_200_OK)
def read_book_by_published_date(published_date: int = Query(gt=0, lt=2027)):
    books_to_return = []
    for book in BOOKS:
        if book.published_date == published_date:
            books_to_return.append(book)
    return books_to_return

@app.post("/create-book", status_code=status.HTTP_201_CREATED)
def create_book(book_request: BookRequest):
    new_book = Book(**book_request.model_dump())
    BOOKS.append(set_book_id(new_book))
    

def set_book_id(book: Book):
    book.id =1 if len(BOOKS) == 0 else BOOKS[-1].id +1
    return book

@app.put("/books/update_book", status_code=status.HTTP_204_NO_CONTENT)
def update_book(book:BookRequest):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            BOOKS[i] = book
            book_changed = True
    if not book_changed:
        raise HTTPException(status_code=404, detail="Item not found")
            
@app.delete('/books/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_books(book_id: int = Path(gt=0)):
    book_deleted = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            book_deleted = True
            break
    if not book_deleted:
        raise HTTPException(status_code=404, detail="Item not found")