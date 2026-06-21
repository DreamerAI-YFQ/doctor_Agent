# 这是未来要创建的服务层代码示例

from typing import AsyncIterator
from app.models.message import Message
from app.models.session import Session
from sqlalchemy.ext.asyncio import AsyncSession

class ConsultationService:
    """问诊服务层 - 业务逻辑处理中心"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def process_user_message(
        self, 
        session_id: int, 
        user_text: str
    ) -> AsyncIterator[dict]:
        """
        处理用户消息的完整业务流程
        
        这个函数负责：
        1. 保存用户消息到数据库
        2. 获取历史对话
        3. 调用AI Agent
        4. 流式返回AI响应
        5. 保存AI响应到数据库
        """
        
        # 步骤1: 保存用户消息
        user_msg = Message(
            session_id=session_id,
            role="user",
            content=user_text,
        )
        self.db.add(user_msg)
        await self.db.commit()
        
        # 步骤2: 获取历史对话（用于AI上下文）
        history = await self._get_conversation_history(session_id)
        
        # 步骤3: 调用AI Agent（未来实现）
        # from app.agents.graph import consultation_graph
        # async for chunk in consultation_graph.astream(history):
        #     yield chunk
        
        # 目前是Mock响应
        response_text = "请问这种情况持续多久了？"
        
        # 步骤4: 流式返回（一个字一个字）
        for char in response_text:
            yield {
                "type": "agent_stream",
                "payload": {"token": char, "done": False}
            }
        
        yield {
            "type": "agent_stream",
            "payload": {"token": "", "done": True}
        }
        
        # 步骤5: 保存AI响应
        agent_msg = Message(
            session_id=session_id,
            role="agent",
            agent_name="inquiry",
            content=response_text,
        )
        self.db.add(agent_msg)
        await self.db.commit()
        
        # 步骤6: 生成Smart Chips
        chips = await self._generate_smart_chips(history, response_text)
        yield {
            "type": "smart_chips",
            "payload": {"chips": chips}
        }
    
    async def _get_conversation_history(self, session_id: int) -> list[dict]:
        """获取对话历史"""
        result = await self.db.execute(
            select(Message)
            .where(Message.session_id == session_id)
            .order_by(Message.created_at)
        )
        messages = result.scalars().all()
        
        return [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]
    
    async def _generate_smart_chips(
        self, 
        history: list[dict], 
        last_response: str
    ) -> list[str]:
        """生成Smart Chips快捷回复"""
        # 未来会调用AI生成
        # 目前返回固定选项
        return ["隐隐作痛", "一跳一跳地疼", "持续3天", "伴有发热"]


class MediaService:
    """媒体处理服务层"""
    
    async def process_image(self, image_bytes: bytes) -> dict:
        """
        处理上传的图片
        
        业务流程：
        1. 验证图片格式
        2. OpenCV预处理（增强、去噪）
        3. 上传到MinIO
        4. 返回存储路径
        """
        # 步骤1: 验证
        if len(image_bytes) > 10 * 1024 * 1024:  # 10MB
            raise ValueError("图片太大")
        
        # 步骤2: OpenCV处理（未来实现）
        # processed = await self._enhance_image(image_bytes)
        
        # 步骤3: 上传MinIO（未来实现）
        # object_key = await self._upload_to_minio(processed)
        
        # 目前返回Mock
        return {
            "object_key": "medical-images/mock-image.jpg",
            "url": "http://minio:9000/medical-images/mock-image.jpg"
        }
    
    async def process_audio(self, audio_bytes: bytes) -> dict:
        """
        处理上传的音频
        
        业务流程：
        1. ffmpeg转换格式（webm → wav）
        2. 调用ASR识别（Qwen3-ASR）
        3. 方言归一化（LLM）
        4. 返回文本
        """
        # 步骤1: 格式转换（未来实现）
        # wav_bytes = await self._convert_to_wav(audio_bytes)
        
        # 步骤2: ASR识别（未来实现）
        # from app.services.asr_service import DialectASRService
        # asr = DialectASRService()
        # raw_text = await asr.transcribe(wav_bytes)
        
        # 步骤3: 方言归一化（未来实现）
        # from app.services.dialect_normalizer import DialectNormalizer
        # normalizer = DialectNormalizer()
        # normalized = await normalizer.normalize(raw_text)
        
        # 目前返回Mock
        return {
            "raw_text": "我脑壳疼得很",
            "normalized_text": "患者主诉头痛剧烈",
            "confidence": 0.95
        }
