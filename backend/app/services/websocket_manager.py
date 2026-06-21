"""
WebSocket 连接管理 - 使用 Redis 实现分布式
"""
import json
import redis.asyncio as redis

class WebSocketManager:
    """WebSocket 连接管理器（支持多服务器）"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def register_connection(
        self, 
        session_id: int, 
        user_id: int,
        server_id: str
    ):
        """
        注册 WebSocket 连接
        
        场景：用户连接 WebSocket
        - 记录哪个用户在哪个服务器上
        - 如果有多台服务器，需要知道用户在哪台
        
        为什么用 Redis？
        - 多台服务器共享数据
        - 如果用内存，每台服务器数据不同步
        """
        key = f"ws:session:{session_id}"
        data = {
            "user_id": user_id,
            "server_id": server_id,
            "connected_at": "2024-01-01T00:00:00"
        }
        await self.redis.setex(key, 3600, json.dumps(data))
        print(f"✅ 用户 {user_id} 已连接到服务器 {server_id}")
    
    async def get_connection_info(self, session_id: int) -> dict | None:
        """获取连接信息"""
        key = f"ws:session:{session_id}"
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        return None
    
    async def unregister_connection(self, session_id: int):
        """注销连接"""
        key = f"ws:session:{session_id}"
        await self.redis.delete(key)
        print(f"🔌 会话 {session_id} 已断开")
    
    async def broadcast_message(self, session_id: int, message: dict):
        """
        广播消息（发布/订阅模式）
        
        场景：多台服务器时，如何通知其他服务器？
        - 用户在服务器A连接
        - 消息从服务器B发来
        - 服务器B通过Redis通知服务器A
        
        为什么用 Redis？
        - Redis 的 Pub/Sub 功能
        - 服务器之间实时通信
        """
        channel = f"ws:broadcast:{session_id}"
        await self.redis.publish(channel, json.dumps(message))
        print(f"📢 消息已广播到频道 {channel}")


# 使用示例
async def connection_example(redis_client: redis.Redis):
    """连接管理示例"""
    manager = WebSocketManager(redis_client)
    
    # 用户连接
    await manager.register_connection(
        session_id=123,
        user_id=1,
        server_id="server-1"
    )
    
    # 查询连接信息
    info = await manager.get_connection_info(123)
    print(f"连接信息：{info}")
    
    # 广播消息
    await manager.broadcast_message(123, {
        "type": "agent_stream",
        "payload": {"token": "你好"}
    })
    
    # 用户断开
    await manager.unregister_connection(123)
