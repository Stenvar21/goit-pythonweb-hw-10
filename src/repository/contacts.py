from typing import Optional
from datetime import date, timedelta
from sqlalchemy import select, or_, and_, extract
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Contact, User
from src.api.schemas import ContactSchema, ContactUpdateSchema


async def get_contacts(
    limit: int,
    offset: int,
    db: AsyncSession,
    user: User,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
):
    stmt = select(Contact).filter_by(user_id=user.id).offset(offset).limit(limit)

    if first_name:
        stmt = stmt.filter(
            and_(
                Contact.first_name.ilike(f"%{first_name}%"), Contact.user_id == user.id
            )
        )
    if last_name:
        stmt = stmt.filter(
            and_(Contact.last_name.ilike(f"%{last_name}%"), Contact.user_id == user.id)
        )
    if email:
        stmt = stmt.filter(
            and_(Contact.email.ilike(f"%{email}%"), Contact.user_id == user.id)
        )

    result = await db.execute(stmt)
    return result.scalars().all()


async def get_contact(contact_id: int, db: AsyncSession, user: User):
    stmt = select(Contact).filter_by(id=contact_id, user_id=user.id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_contact(body: ContactSchema, db: AsyncSession, user: User):
    contact = Contact(**body.model_dump(), user_id=user.id)
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


async def update_contact(
    contact_id: int, body: ContactUpdateSchema, db: AsyncSession, user: User
):
    contact = await get_contact(contact_id, db, user)
    if contact:
        for key, value in body.model_dump(exclude_unset=True).items():
            setattr(contact, key, value)
        await db.commit()
        await db.refresh(contact)
    return contact


async def remove_contact(contact_id: int, db: AsyncSession, user: User):
    contact = await get_contact(contact_id, db, user)
    if contact:
        await db.delete(contact)
        await db.commit()
    return contact


async def get_upcoming_birthdays(db: AsyncSession, user: User):
    today = date.today()
    upcoming_date = today + timedelta(days=7)

    stmt = select(Contact).filter(
        and_(
            Contact.user_id == user.id,
            or_(
                and_(
                    extract("month", Contact.birthday) == today.month,
                    extract("day", Contact.birthday) >= today.day,
                    extract("day", Contact.birthday) <= upcoming_date.day,
                ),
                and_(
                    extract("month", Contact.birthday) == upcoming_date.month,
                    extract("day", Contact.birthday) <= upcoming_date.day,
                    today.month != upcoming_date.month,
                ),
            ),
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()
