from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# --- USER SCHEMAS ---
class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    is_admin: Optional[bool] = False

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# --- BOOK SCHEMAS ---
class BookBase(BaseModel):
    title: str
    author: str
    description: Optional[str] = None
    total_copies: int

class BookCreate(BookBase):
    pass

class BookResponse(BookBase):
    id: int
    available_copies: int

    class Config:
        from_attributes = True

# --- BORROW SCHEMAS ---
class BorrowResponse(BaseModel):
    id: int
    user_id: int
    book_id: int
    borrow_date: datetime
    return_date: Optional[datetime] = None
    is_returned: bool
    user: UserResponse
    book: BookResponse

    class Config:
        from_attributes = True