import asyncio
import json
from typing import Optional

from fastapi import WebSocket, WebSocketDisconnect, Query
from starlette.websockets import WebSocketState

from app.core.security import decode_token
from app.database import async_session_maker
from app.models.user import User
from app.models.session import Session, SessionStatus
from app.models.message import Message
from app.services.llm_client import LLMClient
from app.config import settings
from sqlalchemy import select
import structlog

logger = structlog.get_logger()


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, session_id: int) -> bool:
        await websocket.accept()

        if session_id not in self.active_connections:
            self.active_connections[session_id] = []
        self.active_connections[session_id].append(websocket)
        return True

    def disconnect(self, websocket: WebSocket, session_id: int) -> None:
        if session_id in self.active_connections:
            if websocket in self.active_connections[session_id]:
                self.active_connections[session_id].remove(websocket)
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]

    async def send_json(self, websocket: WebSocket, data: dict) -> None:
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.send_json(data)

    async def broadcast_to_session(self, session_id: int, data: dict) -> None:
        if session_id in self.active_connections:
            dead_connections = []
            for connection in self.active_connections[session_id]:
                try:
                    await self.send_json(connection, data)
                except Exception:
                    dead_connections.append(connection)
            for dead in dead_connections:
                self.disconnect(dead, session_id)


manager = ConnectionManager()

# 初始化 LLM 客户端
llm_client = LLMClient(
    provider=settings.LLM_PROVIDER,
    api_key=settings.LLM_API_KEY,
    base_url=settings.LLM_BASE_URL or None,
    model=settings.LLM_MODEL,
)

# Mock 响应（当 API Key 未配置时使用）
MOCK_RESPONSES = [
    "您好，请描述症状。",
    "请问这种情况持续多久了？",
    "有没有发烧、咳嗽等其他表现？",
    "我已记录您的情况，正在为您生成诊疗建议。",
]


async def save_message(session_id: int, role: str, agent_name: Optional[str], content: str) -> Optional[Message]:
    try:
        async with async_session_maker() as session:
            message = Message(
                session_id=session_id,
                role=role,
                agent_name=agent_name,
                content=content,
                media_keys=[],
            )
            session.add(message)
            await session.commit()
            await session.refresh(message)
            return message
    except Exception:
        return None


async def validate_session(session_id: int, user_id: int) -> Optional[Session]:
    try:
        async with async_session_maker() as session:
            result = await session.execute(
                select(Session).where(
                    Session.id == session_id,
                    Session.doctor_id == user_id,
                    Session.status == SessionStatus.ACTIVE,
                )
            )
            return result.scalar_one_or_none()
    except Exception:
        return None


async def get_conversation_history(session_id: int, limit: int = 10) -> list[dict]:
    """获取对话历史"""
    try:
        async with async_session_maker() as session:
            result = await session.execute(
                select(Message)
                .where(Message.session_id == session_id)
                .order_by(Message.created_at.desc())
                .limit(limit)
            )
            messages = result.scalars().all()
            
            # 转换为 LLM 格式（倒序）
            history = []
            for msg in reversed(messages):
                if msg.role == "user":
                    history.append({"role": "user", "content": msg.content})
                elif msg.role == "assistant":
                    history.append({"role": "assistant", "content": msg.content})
            
            return history
    except Exception as e:
        logger.error("get_conversation_history_failed", error=str(e))
        return []


async def real_agent_response(session_id: int, user_message: str) -> None:
    """
    真实的 AI 响应（调用 LLM API）
    
    流程：
    1. 获取对话历史
    2. 构建 Prompt
    3. 调用 LLM API（流式）
    4. 逐 token 推送给前端
    5. 保存 AI 回复到数据库
    """
    try:
        # 1. 发送状态：思考中
        await manager.broadcast_to_session(
            session_id,
            {"type": "status", "payload": {"agent": "inquiry", "status": "thinking"}},
        )
        
        # 2. 获取对话历史
        history = await get_conversation_history(session_id, limit=10)
        
        # 3. 构建 Prompt
        system_prompt = """你是一个基层医疗问诊助手，帮助乡村医生进行初步问诊。

你的任务：
1. 询问患者的症状、持续时间、伴随症状等
2. 用简单、口语化的语言交流
3. 每次只问1-2个问题，不要一次问太多
4. 如果信息不足，继续追问
5. 如果发现危险症状（如剧烈头痛、胸痛、呼吸困难等），立即建议转诊

注意：
- 不要直接给出诊断，只负责收集信息
- 语言要通俗易懂，适合老年人理解
- 保持耐心和同理心"""
        
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_message})
        
        # 4. 调用 LLM API（流式）
        full_response = ""
        message_id = f"agent-{session_id}-{int(asyncio.get_event_loop().time() * 1000)}"
        
        async for token in await llm_client.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=500,
            stream=True,
        ):
            full_response += token
            
            # 推送给前端
            await manager.broadcast_to_session(
                session_id,
                {
                    "type": "agent_stream",
                    "payload": {
                        "id": message_id,
                        "token": token,
                        "agentName": "system",
                        "isFinal": False,
                    },
                },
            )
            
            # 控制速度，避免太快
            await asyncio.sleep(0.02)
        
        # 5. 发送完成信号
        await manager.broadcast_to_session(
            session_id,
            {
                "type": "agent_stream",
                "payload": {
                    "id": message_id,
                    "token": "",
                    "agentName": "system",
                    "isFinal": True,
                },
            },
        )
        
        # 6. 保存 AI 回复到数据库
        await save_message(session_id, "assistant", "inquiry", full_response)
        
        # 7. 生成 Smart Chips（简化版，将来可以用 LLM 生成）
        chips = [
            {"id": "chip-1", "label": "持续3天", "text": "持续3天"},
            {"id": "chip-2", "label": "偶尔发作", "text": "偶尔发作"},
            {"id": "chip-3", "label": "伴有发热", "text": "伴有发热"},
            {"id": "chip-4", "label": "影响睡眠", "text": "影响睡眠"},
            {"id": "chip-5", "label": "没有其他症状", "text": "没有其他症状"},
        ]
        await manager.broadcast_to_session(
            session_id,
            {
                "type": "smart_chips",
                "payload": {"chips": chips},
            },
        )
        
        logger.info(
            "ai_response_completed",
            session_id=session_id,
            response_length=len(full_response),
        )
    
    except Exception as e:
        logger.error(
            "ai_response_failed",
            session_id=session_id,
            error=str(e),
        )
        
        # 发送错误信息
        await manager.broadcast_to_session(
            session_id,
            {
                "type": "error",
                "payload": {
                    "code": "AI_ERROR",
                    "message": "AI 服务暂时不可用，请稍后重试",
                },
            },
        )


async def mock_agent_response(session_id: int, user_message: str) -> None:
    """Mock 响应（当 API Key 未配置时使用）"""
    await asyncio.sleep(0.1)

    await manager.broadcast_to_session(
        session_id,
        {"type": "status", "payload": {"agent": "system", "status": "thinking"}},
    )

    await asyncio.sleep(0.5)

    message_id = f"agent-{session_id}-{int(asyncio.get_event_loop().time() * 1000)}"
    response_text = MOCK_RESPONSES[0]
    
    for char in response_text:
        await manager.broadcast_to_session(
            session_id,
            {
                "type": "agent_stream",
                "payload": {
                    "id": message_id,
                    "token": char,
                    "agentName": "system",
                    "isFinal": False,
                },
            },
        )
        await asyncio.sleep(0.03)

    await manager.broadcast_to_session(
        session_id,
        {
            "type": "agent_stream",
            "payload": {
                "id": message_id,
                "token": "",
                "agentName": "system",
                "isFinal": True,
            },
        },
    )

    chips = [
        {"id": "chip-1", "label": "头疼", "text": "头疼"},
        {"id": "chip-2", "label": "咳嗽", "text": "咳嗽"},
        {"id": "chip-3", "label": "发热", "text": "发热"},
        {"id": "chip-4", "label": "胸闷", "text": "胸闷"},
        {"id": "chip-5", "label": "腹泻", "text": "腹泻"},
        {"id": "chip-6", "label": "头晕", "text": "头晕"},
    ]
    await manager.broadcast_to_session(
        session_id,
        {
            "type": "smart_chips",
            "payload": {"chips": chips},
        },
    )


async def consultation_ws_endpoint(websocket: WebSocket, session_id: int, token: str) -> None:
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return

    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid token")
        return

    user_id = int(payload.get("sub", 0))
    if not user_id:
        await websocket.close(code=4001, reason="Invalid token payload")
        return

    session = await validate_session(session_id, user_id)
    if not session:
        await websocket.close(code=4003, reason="Session not found or unauthorized")
        return

    await manager.connect(websocket, session_id)

    await manager.broadcast_to_session(
        session_id,
        {"type": "status", "payload": {"agent": "system", "status": "connected"}},
    )

    try:
        await save_message(session_id, "user", None, "")

        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await manager.send_json(
                    websocket,
                    {"type": "error", "payload": {"code": "INVALID_JSON", "message": "Invalid JSON format"}},
                )
                continue

            msg_type = message.get("type", "")
            payload_data = message.get("payload", {})

            if msg_type == "user_message":
                user_text = payload_data.get("text", "")

                await save_message(session_id, "user", None, user_text)

                # 判断是否配置了 API Key
                if settings.LLM_API_KEY:
                    # 使用真实 AI
                    asyncio.create_task(real_agent_response(session_id, user_text))
                else:
                    # 使用 Mock 响应
                    logger.warning("llm_api_key_not_configured", using_mock=True)
                    asyncio.create_task(mock_agent_response(session_id, user_text))

            elif msg_type == "ping":
                await manager.send_json(websocket, {"type": "pong", "payload": {}})

            else:
                await manager.send_json(
                    websocket,
                    {"type": "error", "payload": {"code": "UNKNOWN_TYPE", "message": f"Unknown message type: {msg_type}"}},
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket, session_id)
        await manager.broadcast_to_session(
            session_id,
            {"type": "status", "payload": {"agent": "system", "status": "disconnected"}},
        )
    except Exception as e:
        manager.disconnect(websocket, session_id)
        try:
            await manager.send_json(
                websocket,
                {"type": "error", "payload": {"code": "SERVER_ERROR", "message": str(e)}},
            )
        except Exception:
            pass
