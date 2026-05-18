from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app import crud, schemas, models
from app.database import get_db
from app.routers.auth import get_current_user, get_current_admin

router = APIRouter()


@router.post("/{book_id}", response_model=schemas.BorrowResponse)
def borrow_a_book(
    book_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    8. Kitob olish tizimi (Borrow)
    Mavjud nusxalar avtomatik tekshiriladi va 0 bo'lsa xato qaytaradi.
    """
    # Avval kitob bazada bormi o'zi shuni tekshiramiz
    book = crud.get_book_by_id(db, book_id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Kitob topilmadi"
        )
        
    # Shart: Nusxa tugagan bo'lsa olishga yo'l qo'ymaymiz
    if book.available_copies <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Kutubxonada bu kitobning nusxalari tugagan! Yangi borrow qilish mumkin emas."
        )

    # Agar hammasi joyida bo'lsa, kitobni rasmiylashtiramiz
    borrow_record = crud.borrow_book(db=db, user_id=current_user.id, book_id=book_id)
    return borrow_record


@router.get("/list", response_model=List[schemas.BorrowResponse])
def read_borrowed_list(
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(get_current_admin)
):
    """
    11. Borrow qilganlar ro'yxati (Faqat Admin/Kutubxonachi ko'ra oladi)
    """
    return crud.get_borrowed_list(db=db)


@router.post("/return/{borrow_id}", response_model=schemas.BorrowResponse)
def return_book(
    borrow_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Qo'shimcha: Kitobni qaytarib topshirish API
    Kitob qaytarilganda available_copies qaytadan 1 taga ko'payadi.
    """
    borrow_record = db.query(models.Borrow).filter(models.Borrow.id == borrow_id).first()
    
    if not borrow_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ijara yozuvi topilmadi")
        
    if borrow_record.is_returned:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bu kitob allaqachon qaytarilgan")
        
    # Kitob nusxasini qayta ko'paytiramiz
    book = crud.get_book_by_id(db, book_id=borrow_record.book_id)
    if book:
        book.available_copies += 1
        
    borrow_record.is_returned = True
    borrow_record.return_date = datetime.utcnow()
    
    db.commit()
    db.refresh(borrow_record)
    return borrow_record