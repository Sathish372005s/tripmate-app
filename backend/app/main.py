from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.routers import auth, thread, trips

app = FastAPI(title="TripMate API")
app.include_router(auth.router)
app.include_router(thread.router)
app.include_router(trips.router)

@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    await db.execute(text("select 1"))
    return "hello from db"