import uuid
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Thread

async def create_thread(db: AsyncSession, user_id: uuid.UUID, title: str) -> Thread:
    thread = Thread(user_id=user_id, title=title)
    db.add(thread)
    await db.commit()
    await db.refresh(thread)
    return thread

async def list_threads(
    db: AsyncSession, user_id: uuid.UUID, limit: int = 50, offset: int = 0
) -> list[Thread]:
    result = await db.execute(
        select(Thread)
        .where(Thread.user_id == user_id)
        .order_by(Thread.updated_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())

async def get_owned_thread(
    db: AsyncSession, thread_id: uuid.UUID, user_id: uuid.UUID
) -> Thread:
    result = await db.execute(
        select(Thread).where(Thread.id == thread_id, Thread.user_id == user_id)
    )
    thread = result.scalar_one_or_none()
    if thread is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Thread not found")
    return thread

async def rename_thread(db: AsyncSession, thread: Thread, title: str) -> Thread:
    thread.title = title
    await db.commit()
    await db.refresh(thread)
    return thread

async def delete_thread(db: AsyncSession, thread: Thread) -> None:
    await db.delete(thread)
    await db.commit()