import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import User
from app.deps import get_current_user
from app.schemas.threads import ThreadCreate, ThreadUpdate, ThreadOut
from app.services import thread_service

router = APIRouter(prefix="/threads", tags=["threads"])

@router.post("", response_model=ThreadOut, status_code=status.HTTP_201_CREATED)
async def create_thread(
    data: ThreadCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await thread_service.create_thread(db, user.id, data.title)

@router.get("", response_model=list[ThreadOut])
async def list_threads(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await thread_service.list_threads(db, user.id, limit, offset)

@router.get("/{thread_id}", response_model=ThreadOut)
async def get_thread(
    thread_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await thread_service.get_owned_thread(db, thread_id, user.id)

@router.patch("/{thread_id}", response_model=ThreadOut)
async def rename_thread(
    thread_id: uuid.UUID,
    data: ThreadUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    thread = await thread_service.get_owned_thread(db, thread_id, user.id)
    return await thread_service.rename_thread(db, thread, data.title)

@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_thread(
    thread_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    thread = await thread_service.get_owned_thread(db, thread_id, user.id)
    await thread_service.delete_thread(db, thread)