"""
Token 服务 - 使用 Redis 管理 Token 黑名单
"""
import redis.asyncio as redis
from datetime import timedelta

class TokenService:
    """JWT Token 管理服务"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def blacklist_token(self, token: str, expire_seconds: int):
        """
        将 Token 加入黑名单（用户登出时调用）
        
        场景：用户点击"退出登录"
        - Token 还在有效期内（比如还有1小时过期）
        - 但我们要立即让它失效
        - 把 Token 存入 Redis 黑名单
        
        为什么用 Redis？
        - 速度快：每次请求都要检查，必须快
        - 自动过期：Token 过期后自动从黑名单删除
        """
        # Redis Key: "blacklist:token:{token}"
        key = f"blacklist:token:{token}"
        
        # 存入 Redis，值为 "1"，过期时间为 Token 剩余有效期
        await self.redis.setex(key, expire_seconds, "1")
        
        print(f"✅ Token 已加入黑名单，{expire_seconds}秒后自动删除")
    
    async def is_token_blacklisted(self, token: str) -> bool:
        """
        检查 Token 是否在黑名单中
        
        每次 API 请求都会调用这个函数
        - 如果在黑名单 → 拒绝访问
        - 如果不在 → 允许访问
        """
        key = f"blacklist:token:{token}"
        exists = await self.redis.exists(key)
        return exists > 0


# 使用示例
async def logout_example(token: str, redis_client: redis.Redis):
    """用户登出示例"""
    service = TokenService(redis_client)
    
    # 假设 Token 还有 3600 秒（1小时）过期
    await service.blacklist_token(token, expire_seconds=3600)
    
    print("用户已登出，Token 已失效")


async def check_token_example(token: str, redis_client: redis.Redis):
    """检查 Token 示例"""
    service = TokenService(redis_client)
    
    if await service.is_token_blacklisted(token):
        print("❌ Token 已失效，拒绝访问")
    else:
        print("✅ Token 有效，允许访问")
