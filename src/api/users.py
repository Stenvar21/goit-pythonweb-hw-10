from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import cloudinary
import cloudinary.uploader

from src.database.db import get_db
from src.database.models import User
from src.api.schemas import UserResponse
from src.services.auth import auth_service
from src.conf.config import settings
from src.repository import users as repository_users

router = APIRouter(prefix="/users", tags=["users"])


@router.patch("/avatar", response_model=UserResponse)
async def update_avatar_user(
    file: UploadFile = File(),
    user: User = Depends(auth_service.get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cloudinary.config(
        cloud_name=settings.cld_name,
        api_key=settings.cld_api_key,
        api_secret=settings.cld_api_secret,
        secure=True,
    )

    r = cloudinary.uploader.upload(
        file.file, public_id=f"ContactsApp/{user.username}", overwrite=True
    )
    src_url = cloudinary.utils.cloudinary_url(
        r["public_id"], width=250, height=250, crop="fill", version=r.get("version")
    )[0]

    user = await repository_users.update_avatar(user.email, src_url, db)
    return user
