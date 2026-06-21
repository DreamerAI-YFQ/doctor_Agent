"""
限流服务 - 使用 Redis 防止恶意攻击
"""
import redis.asyncio as redis
from datetime import datetime

class RateLimiter:
    """API 限流器"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_rate_limit(
        self, 
        user_id: str, 
        action: str, 
        max_requests: int, 
        window_seconds: int
    ) -> tuple[bool, int]:
        """
        检查是否超过限流
        
        场景：防止用户疯狂点击按钮
        - 比如：1分钟内最多发送10条消息
        - 比如：1分钟内最多上传5张图片
        
        参数：
        - user_id: 用户ID
        - action: 操作类型（如 "send_message", "upload_image"）
        - max_requests: 最大请求数
        - window_seconds: 时间窗口（秒）
        
        返回：
        - (是否允许, 剩余次数)
        
        为什么用 Redis？
        - 速度快：每次请求都要检查
        - 计数器：Redis 的 INCR 命令天生适合计数
        - 自动过期：时间窗口过后自动重置
        """
        # Redis Key: "ratelimit:{user_id}:{action}"
        key = f"ratelimit:{user_id}:{action}"
        
        # 获取当前计数
        current = await self.redis.get(key)
        
        if current is None:
            # 第一次请求，设置计数为 1
            await self.redis.setex(key, window_seconds, "1")
            remaining = max_requests - 1
            return True, remaining
        
        current_count = int(current)
        
        if current_count >= max_requests:
            # 超过限制
            return False, 0
        
        # 增加计数
        new_count = await self.redis.incr(key)
        remaining = max_requests - new_count
        
        return True, remaining


# 使用示例
async def send_message_example(user_id: str, redis_client: redis.Redis):
    """发送消息示例"""
    limiter = RateLimiter(redis_client)
    
    # 检查限流：1分钟内最多10条消息
    allowed, remaining = await limiter.check_rate_limit(
        user_id=user_id,
        action="send_message",
        max_requests=10,
        window_seconds=60
    )
    
    if not allowed:
        print("❌ 发送太频繁，请稍后再试")
        return
    
    print(f"✅ 消息已发送，剩余 {remaining} 次")


async def upload_image_example(user_id: str, redis_client: redis.Redis):
    """上传图片示例"""
    limiter = RateLimiter(redis_client)
    
    # 检查限流：1分钟内最多5张图片
    allowed, remaining = await limiter.check_rate_limit(
        user_id=user_id,
        action="upload_image",
        max_requests=5,
        window_seconds=60
    )
    
    if not allowed:
        print("❌ 上传太频繁，请稍后再试")
        return
    
    print(f"✅ 图片已上传，剩余 {remaining} 次")
