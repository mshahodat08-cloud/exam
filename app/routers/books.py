from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app import crud, schemas, models
from app.database import get_db
from app.routers.auth import get_current_admin, get_current_user

router = APIRouter()


@router.post("/", response_model=schemas.BookResponse, status_code=status.HTTP_201_CREATED)
def add_new_book(
    book: schemas.BookCreate, 
    db: Session = Depends(get_db), 
    current_admin: models.User = Depends(get_current_admin)
):
    """
    3. Kitob qo'shish (Faqat Admin uchun)
    """
    return crud.create_book(db=db, book=book)


@router.get("/", response_model=List[schemas.BookResponse])
def read_books(
    search: Optional[str] = Query(None, description="Kitob nomi bo'yicha qidirish"),
    author: Optional[str] = Query(None, description="Muallif bo'yicha filter qilish"),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    4. Kitoblar ro'yxati
    9. Search (Nomi bo'yicha)
    10. Author bo'yicha filter
    """
    books = crud.get_books(db=db, search=search, author=author)
    return books


@router.get("/{book_id}", response_model=schemas.BookResponse)
def read_book_detail(
    book_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    5. Kitob detail (Batafsil ma'lumot)
    12. Available copies tekshirish (Ushbu API ichida kitobning bor-yo'qligi va nusxalari ko'rinadi)
    """
    db_book = crud.get_book_by_id(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Kitob topilmadi"
        )
    return db_book


@router.put("/{book_id}", response_model=schemas.BookResponse)
def edit_book(
    book_id: int, 
    book_data: schemas.BookCreate, 
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin)
):
    """
    6. Kitobni tahrirlash (Faqat Admin uchun)
    """
    updated_book = crud.update_book(db=db, book_id=book_id, book_data=book_data)
    if updated_book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Kitob topilmadi yoki o'zgartirib bo'lmadi"
        )
    return updated_book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_book(
    book_id: int, 
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin)
):
    """
    7. Kitobni o'chirish (Faqat Admin uchun)
    """
    success = crud.delete_book(db=db, book_id=book_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Kitob topilmadi"
        )
    return None