from typing import Optional
import openai

from app.config import settings
from app.schemas.media import AudioTranscribeResponse


class ASRService:
    def __init__(self):
        self._client: Optional[openai.AsyncOpenAI] = None

    @property
    def client(self) -> openai.AsyncOpenAI:
        if self._client is None:
            self._client = openai.AsyncOpenAI(
                base_url=settings.VLLM_ASR_URL,
                api_key="EMPTY",
            )
        return self._client

    async def transcribe(self, audio_bytes: bytes) -> AudioTranscribeResponse:
        try:
            import io
            from openai import File

            file_data = io.BytesIO(audio_bytes)
            file_data.name = "audio.webm"

            response = await self.client.audio.transcriptions.create(
                model="Qwen/Qwen3-ASR-0.6B",
                file=file_data,
            )

            return AudioTranscribeResponse(
                raw_text=response.text,
                confidence=0.95,
                normalized_text=None,
                extracted_symptoms=[],
            )

        except Exception as e:
            return AudioTranscribeResponse(
                raw_text="",
                confidence=0.0,
                normalized_text=None,
                extracted_symptoms=[],
            )

    async def normalize_dialect(
        self, raw_text: str, vllm_client: openai.AsyncOpenAI
    ) -> tuple[str, list[str]]:
        dialect_map = {
            "脑壳疼": "头痛",
            "心口窝疼": "胸痛/上腹痛",
            "缓不过来": "呼吸困难",
            "不美气": "不舒服",
            "跑肚": "腹泻",
            "发迷": "头晕",
        }

        normalized = raw_text
        symptoms = []

        for dialect, standard in dialect_map.items():
            if dialect in normalized:
                normalized = normalized.replace(dialect, standard)
                symptoms.append(standard)

        return normalized, list(set(symptoms))
