import uuid
from typing import Optional
from io import BytesIO

from minio import Minio
from fastapi import UploadFile

from app.config import settings
from app.schemas.media import MediaUploadResponse


class MediaService:
    def __init__(self):
        self._client: Optional[Minio] = None

    @property
    def client(self) -> Minio:
        if self._client is None:
            self._client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=False,
            )
        self._ensure_bucket_exists()
        return self._client

    def _ensure_bucket_exists(self) -> None:
        if not self.client.bucket_exists(settings.MINIO_BUCKET):
            self.client.make_bucket(settings.MINIO_BUCKET)

    async def upload_image(self, file: UploadFile, user_id: int) -> MediaUploadResponse:
        file_extension = file.filename.split(".")[-1] if file.filename else "jpg"
        unique_key = f"images/{user_id}/{uuid.uuid4()}.{file_extension}"

        contents = await file.read()

        image_bytes = await self._preprocess_image(contents)

        self.client.put_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=unique_key,
            data=BytesIO(image_bytes),
            length=len(image_bytes),
            content_type=file.content_type or "image/jpeg",
        )

        url = f"http://{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET}/{unique_key}"

        return MediaUploadResponse(
            key=unique_key,
            url=url,
            content_type=file.content_type or "image/jpeg",
        )

    async def upload_audio(self, file: UploadFile, user_id: int) -> MediaUploadResponse:
        file_extension = file.filename.split(".")[-1] if file.filename else "webm"
        unique_key = f"audio/{user_id}/{uuid.uuid4()}.{file_extension}"

        contents = await file.read()

        self.client.put_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=unique_key,
            data=BytesIO(contents),
            length=len(contents),
            content_type=file.content_type or "audio/webm",
        )

        url = f"http://{settings.MINIO_ENDPOINT}/{settings.MINIO_BUCKET}/{unique_key}"

        return MediaUploadResponse(
            key=unique_key,
            url=url,
            content_type=file.content_type or "audio/webm",
        )

    async def _preprocess_image(self, contents: bytes) -> bytes:
        return contents

    def get_presigned_url(self, key: str, expires_seconds: int = 3600) -> str:
        return self.client.presigned_get_object(settings.MINIO_BUCKET, key, expires=expires_seconds)
