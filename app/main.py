#   cd C:\mystuff\project\library_api
#   http://localhost:8000/
#   python -m uvicorn main:app --reload  

from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from contextlib import contextmanager
from datetime import datetime
from typing import Optional 
import sqlite3


from app.database.db import init_db, dict_factory, DB_FILE
from app.schemas.book import BookResponse, BookCreate, BookUpdate

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("Database ready")

    yield
    print("Cleaning up")

app = FastAPI(lifespan=lifespan)


@contextmanager
def get_db ():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        conn.close()

#-----------------------------------------------------------------------

@app.post("/books", response_model = BookResponse, status_code = 201)
def create_book(book_data: BookCreate):
    with get_db() as cursor:
        year_value = book_data.year if book_data.year is not None else datetime.now().year  

        cursor.execute("INSERT INTO Library(title, author, year, genre) VALUES (?,?,?,?)",
        (book_data.title, book_data.author, year_value, book_data.genre ))

        new_id = cursor.lastrowid
        cursor.execute("""
            SELECT id, title, author, year, genre
            FROM Library
            WHERE id = ?
        """, (new_id,))

        new_book = cursor.fetchone()

    return dict(new_book)

#-----------------------------------------------------------------------

@app.get("/books/{id}", response_model = BookResponse, status_code = 200)
def get_book_by_id(id: int):

    with get_db() as cursor:
        cursor.execute("""
            SELECT id,  title, author, year, genre
            FROM Library
            WHERE id = ?
        """,(id,))
        book = cursor.fetchone()
    
    if book is None:
        raise HTTPException(
            status_code = 404,
            detail = "Book not found"
        )
    else:
        return book
#-----------------------------------------------------------------------

@app.get("/books", response_model=list[BookResponse], status_code=200)
def get_books(
    author: Optional[str] = None, 
    genre: Optional[str] = None, 
    year: Optional[int] = None
):
    query = ("SELECT id, title, author, year, genre FROM Library")
    params = []
    conditions = []

    if author:
        conditions.append("author = ?")
        params.append(author)

    if genre:
        conditions.append("genre = ?")
        params.append(genre)
    
    if year:
        conditions.append("year = ?")
        params.append(year)
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    with get_db() as cursor:
        cursor.execute(query, params)
        return cursor.fetchall()

#-----------------------------------------------------------------------
@app.put("/books/{id}", response_model=BookResponse, status_code=200 )
def update_book(id: int, book_data:BookUpdate):
    with get_db() as cursor:
        cursor.execute("""
            SELECT id, title, author, year, genre
            FROM Library
            WHERE id = ?
        """,(id,))
        existing_book = cursor.fetchone()
    
        if not existing_book:
            raise HTTPException(status_code=404, detail="Book not found")
        
        updated_title = book_data.title if book_data.title is not None else existing_book["title"]
        updated_author = book_data.author if book_data.author is not None else existing_book["author"]
        updated_year = book_data.year if book_data.year is not None else existing_book["year"]
        updated_genre = book_data.genre if book_data.genre is not None else existing_book["genre"]
        
        cursor.execute("""
            UPDATE Library
            SET title = ?, author = ?, year = ?, genre = ?
            WHERE id = ?
        """,(updated_title, updated_author, updated_year, updated_genre, id))
        
        cursor.execute("""
            SELECT id, title, author, year, genre
            FROM Library
            WHERE id  = ?
        """,(id,))
        updated_book = cursor.fetchone()

        return updated_book

#--------------------------------------------------------------------------

@app.delete("/books/{id}",status_code=200)
def delete_book_by_id(id: int):
    with get_db() as cursor:
        cursor.execute("""
            SELECT id
            FROM Library
            WHERE id = ?
        """,(id,))
        existing_book = cursor.fetchone()

        if not existing_book:
            raise HTTPException(status_code=404, detail="Book not found")

        cursor.execute("""
            DELETE FROM Library
            WHERE id = ?
        """,(id,))

        return {"message": f"Book {id} deleted succesfully"}