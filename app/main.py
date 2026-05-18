from fastapi import FastAPI
from app.routers import auth, books, borrow

app = FastAPI(
    title="Online Library API System",
    description="Imtihon loyihasi22: FastAPI22, PostgreSQL, JWT va AWS EC2 deploy",
    version="1.0.0"
)

# Routerlarni asosiy ilovaga ulaymiz
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(books.router, prefix="/api/books", tags=["Books"])
app.include_router(borrow.router, prefix="/api/borrow", tags=["Borrow System"])

@app.get("/")
def root():
    return {
        "status": "Active",
        "message": "Kutubxona API tizimiga xush kelibsiz! Hujjatlar uchun /docs sahifasiga o'ting."
    }