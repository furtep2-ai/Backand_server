from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database_tools.jwt_token import get_current_user
from typing import Any
from app.database_tools.database import Photo, get_db, commit_or_rollback, User, Folder

router = APIRouter(prefix="/api", tags=["Photo download"])

@router.get("/photos/{photo_id}/download", response_class=FileResponse)
async def download_photo(photo_id: int,
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
) -> Any:
    response = await db.execute(
        select(Photo).join(Folder).filter(
        Photo.photo_id == photo_id, Folder.folder_user_id == current_user.user_id)
    )
    photo = response.scalar_one_or_none()
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")

    if photo.folder.folder_user_id != current_user.user_id:
        raise HTTPException(status_code=409, detail="No user")

    return FileResponse(
        path=photo.file_url ,
        media_type="image/jpeg",
        headers={
            "Content-Disposition": f'attachment; filename="photo.jpg"'
        }
    )