"""
会话缓存服务 - 使用 Redis 加速查询
"""
import json
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.session import Session
from app.models.message import Message

class SessionCache:
    """会话缓存服务"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.cache_ttl = 300  # 缓存5分钟
    
    async def get_conversation_history(
        self, 
        session_id: int,
        db: AsyncSession
    ) -> list[dict]:
        """
        获取对话历史（带缓存）
        
        场景：AI 需要历史对话作为上下文
        - 每次用户发消息，都要查询历史
        - 如果每次都查数据库，很慢
        - 用 Redis 缓存，速度快 100 倍
        
        流程：
        1. 先查 Redis（快）
        2. 如果没有，查 PostgreSQL（慢）
        3. 把结果存入 Redis（下次就快了）
        
        为什么用 Redis？
        - 速度：内存读取，微秒级
        - PostgreSQL：硬盘读取，毫秒级
        - 100倍速度差距！
        """
        # Redis Key
        cache_key = f"conversation:{session_id}"
        
        # 1. 先查 Redis
        cached = await self.redis.get(cache_key)
        if cached:
            print("✅ 从 Redis 缓存读取（超快）")
            return json.loads(cached)
        
        # 2. Redis 没有，查 PostgreSQL
        print("⏳ 从 PostgreSQL 数据库读取（较慢）")
        result = await db.execute(
            select(Message)
            .where(Message.session_id == session_id)
            .order_by(Message.created_at)
        )
        messages = result.scalars().all()
        
        # 3. 转换为字典
        history = [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.created_at.isoformat()
            }
            for msg in messages
        ]
        
        # 4. 存入 Redis（下次就快了）
        await self.redis.setex(
            cache_key,
            self.cache_ttl,
            json.dumps(history, ensure_ascii=False)
        )
        print(f"✅ 已缓存到 Redis，{self.cache_ttl}秒后过期")
        
        return history
    
    async def invalidate_cache(self, session_id: int):
        """
        清除缓存
        
        场景：用户发送新消息后
        - 对话历史变了
        - 旧缓存不准确了
        - 删除缓存，下次重新查询
        """
        cache_key = f"conversation:{session_id}"
        await self.redis.delete(cache_key)
        print("🗑️ 缓存已清除")


# 使用示例
async def get_history_example(session_id: int, redis_client: redis.Redis, db: AsyncSession):
    """获取历史示例"""
    cache = SessionCache(redis_client)
    
    # 第一次调用：从数据库读取（慢）
    history1 = await cache.get_conversation_history(session_id, db)
    # 输出：⏳ 从 PostgreSQL 数据库读取（较慢）
    
    # 第二次调用：从 Redis 读取（快）
    history2 = await cache.get_conversation_history(session_id, db)
    # 输出：✅ 从 Redis 缓存读取（超快）
    
    print(f"历史消息数：{len(history1)}")


async def send_message_example(session_id: int, redis_client: redis.Redis):
    """发送消息后清除缓存"""
    cache = SessionCache(redis_client)
    
    # 用户发送新消息
    print("用户发送消息...")
    
    # 清除缓存（因为历史变了）
    await cache.invalidate_cache(session_id)
    
    # 下次查询会重新从数据库读取
