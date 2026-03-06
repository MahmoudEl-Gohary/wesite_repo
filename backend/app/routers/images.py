import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.dependencies import get_db, get_current_user
from app.models.image import Image
from app.models.user import User
from app.schemas.image import ImageResponse

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/dicom", "application/dicom"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


def _image_url(filepath: str) -> str:
    return f"/{filepath.replace(os.sep, '/')}"


@router.post("/upload", response_model=ImageResponse, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")

    data = await file.read()
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large (max 50 MB)")

    user_dir = os.path.join(settings.UPLOAD_DIR, str(user.id))
    os.makedirs(user_dir, exist_ok=True)

    ext = os.path.splitext(file.filename or "image")[1] or ".png"
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(user_dir, filename)

    with open(filepath, "wb") as f:
        f.write(data)

    image = Image(
        user_id=user.id,
        filename=filename,
        filepath=filepath,
        original_name=file.filename or "image",
        content_type=file.content_type or "image/png",
        file_size=len(data),
    )
    db.add(image)
    await db.commit()
    await db.refresh(image)

    return ImageResponse(
        id=str(image.id),
        filename=image.filename,
        original_name=image.original_name,
        content_type=image.content_type,
        file_size=image.file_size,
        url=_image_url(image.filepath),
        uploaded_at=image.uploaded_at,
    )


@router.get("/", response_model=list[ImageResponse])
async def list_images(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Image).where(Image.user_id == user.id).order_by(Image.uploaded_at.desc())
    )
    images = result.scalars().all()
    return [
        ImageResponse(
            id=str(img.id),
            filename=img.filename,
            original_name=img.original_name,
            content_type=img.content_type,
            file_size=img.file_size,
            url=_image_url(img.filepath),
            uploaded_at=img.uploaded_at,
        )
        for img in images
    ]


@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(
    image_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Image).where(Image.id == uuid.UUID(image_id), Image.user_id == user.id))
    image = result.scalar_one_or_none()
    if not image:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

    if os.path.exists(image.filepath):
        os.remove(image.filepath)

    await db.delete(image)
    await db.commit()
