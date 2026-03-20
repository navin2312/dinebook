from fastapi import APIRouter, Depends, UploadFile, File
from app.models import User
from app.auth import get_current_user
from app.upload import save_upload

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/image")
def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    url = save_upload(file)
    return {"url": url}
