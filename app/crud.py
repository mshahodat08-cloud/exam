from sqlalchemy.orm import Session
from app import models, schemas, security
from datetime import datetime
from typing import Optional

# --- USER CRUD ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_pwd = security.hash_password(user.password)
    db_user = models.User(
        full_name=user.full_name,
        email=user.email,
        hashed_password=hashed_pwd,
        is_admin=user.is_admin
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- BOOK CRUD ---
def create_book(db: Session, book: schemas.BookCreate):
    db_book = models.Book(
        title=book.title,
        author=book.author,
        description=book.description,
        total_copies=book.total_copies,
        available_copies=book.total_copies  # Yangi kitob qo'shilganda hamma nusxalari mavjud bo'ladi
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def get_books(db: Session, search: Optional[str] = None, author: Optional[str] = None):
    query = db.query(models.Book)
    if search:
        query = query.filter(models.Book.title.ilike(f"%{search}%"))
    if author:
        query = query.filter(models.Book.author.ilike(f"%{author}%"))
    return query.all()

def get_book_by_id(db: Session, book_id: int):
    return db.query(models.Book).filter(models.Book.id == book_id).first()

def update_book(db: Session, book_id: int, book_data: schemas.BookCreate):
    db_book = get_book_by_id(db, book_id)
    if not db_book:
        return None
    
    # Farqni hisoblab available_copies ni to'g'rilash
    diff = book_data.total_copies - db_book.total_copies
    db_book.title = book_data.title
    db_book.author = book_data.author
    db_book.description = book_data.description
    db_book.total_copies = book_data.total_copies
    db_book.available_copies += diff
    
    db.commit()
    db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    db_book = get_book_by_id(db, book_id)
    if db_book:
        db.delete(db_book)
        db.commit()
        return True
    return False

# --- BORROW CRUD ---
def borrow_book(db: Session, user_id: int, book_id: int):
    book = get_book_by_id(db, book_id)
    
    # Kitob mavjudligini va nusxalari qolganini tekshirish
    if not book or book.available_copies <= 0:
        return None
    
    # Kitob nusxasini 1 taga kamaytiramiz
    book.available_copies -= 1
    
    db_borrow = models.Borrow(user_id=user_id, book_id=book_id)
    db.add(db_borrow)
    db.commit()
    db.refresh(db_borrow)
    return db_borrow

def get_borrowed_list(db: Session):
    return db.query(models.Borrow).filter(models.Borrow.is_returned == False).all()