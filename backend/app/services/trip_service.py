import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Trip
from app.schemas.trip import TripCreate, TripUpdate
from app.services.thread_service import get_owned_thread


async def create_trip(db: AsyncSession, user_id: uuid.UUID, data: TripCreate) -> Trip:
    if data.thread_id:
        await get_owned_thread(db, data.thread_id, user_id)

    trip = Trip(user_id=user_id, **data.model_dump())
    db.add(trip)
    await db.commit()
    await db.refresh(trip)
    return trip


async def list_trips(
    db: AsyncSession, user_id: uuid.UUID, limit: int = 50, offset: int = 0
) -> list[Trip]:
    result = await db.execute(
        select(Trip)
        .where(Trip.user_id == user_id)
        .order_by(Trip.updated_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


async def get_owned_trip(
    db: AsyncSession, trip_id: uuid.UUID, user_id: uuid.UUID
) -> Trip:
    result = await db.execute(
        select(Trip).where(Trip.id == trip_id, Trip.user_id == user_id)
    )
    trip = result.scalar_one_or_none()
    if trip is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip not found")
    return trip


async def update_trip(db: AsyncSession, trip: Trip, data: TripUpdate) -> Trip:
    changes = data.model_dump(exclude_unset=True)
    new_start = changes.get("start_date", trip.start_date)
    new_end = changes.get("end_date", trip.end_date)
    if new_start and new_end and new_end < new_start:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "end_date must be on or after start_date",
        )
    for field, value in changes.items():
        setattr(trip, field, value)
    await db.commit()
    await db.refresh(trip)
    return trip


async def delete_trip(db: AsyncSession, trip: Trip) -> None:
    await db.delete(trip)
    await db.commit()