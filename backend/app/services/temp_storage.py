"""
临时数据存储 - 使用 Redis 存储短期数据
"""
import redis.asyncio as redis
import json

class TempStorage:
    """临时数据存储服务"""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def store_verification_code(
        self, 
        phone: str, 
        code: str, 
        expire_seconds: int = 300
    ):
        """
        存储验证码
        
        场景：手机验证码
        - 发送验证码给用户
        - 5分钟内有效
        - 5分钟后自动删除
        
        为什么用 Redis？
        - 自动过期：不需要手动删除
        - 不需要永久保存：验证码用完就没用了
        - 如果存 PostgreSQL，还要定时清理
        """
        key = f"verification:{phone}"
        await self.redis.setex(key, expire_seconds, code)
        print(f"✅ 验证码已发送，{expire_seconds}秒后过期")
    
    async def verify_code(self, phone: str, code: str) -> bool:
        """验证验证码"""
        key = f"verification:{phone}"
        stored_code = await self.redis.get(key)
        
        if stored_code is None:
            print("❌ 验证码已过期")
            return False
        
        if stored_code == code:
            # 验证成功，删除验证码（一次性使用）
            await self.redis.delete(key)
            print("✅ 验证成功")
            return True
        
        print("❌ 验证码错误")
        return False
    
    async def store_upload_progress(
        self, 
        user_id: int, 
        file_id: str, 
        progress: int
    ):
        """
        存储上传进度
        
        场景：大文件上传
        - 用户上传视频/大图片
        - 需要显示进度条
        - 上传完成后，进度数据就没用了
        
        为什么用 Redis？
        - 频繁更新：每秒更新多次进度
        - 临时数据：上传完就删除
        - PostgreSQL 不适合频繁写入
        """
        key = f"upload:{user_id}:{file_id}"
        data = {
            "progress": progress,
            "status": "uploading" if progress < 100 else "completed"
        }
        await self.redis.setex(key, 3600, json.dumps(data))
    
    async def get_upload_progress(
        self, 
        user_id: int, 
        file_id: str
    ) -> dict | None:
        """获取上传进度"""
        key = f"upload:{user_id}:{file_id}"
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        return None
    
    async def store_agent_state(
        self, 
        session_id: int, 
        state: dict
    ):
        """
        存储 Agent 临时状态
        
        场景：多轮对话中的临时状态
        - Agent 正在思考
        - 需要记住当前在哪个步骤
        - 对话结束后，状态就没用了
        
        为什么用 Redis？
        - 临时状态：不需要永久保存
        - 频繁读写：每次对话都要更新
        """
        key = f"agent:state:{session_id}"
        await self.redis.setex(key, 1800, json.dumps(state))  # 30分钟过期
    
    async def get_agent_state(self, session_id: int) -> dict | None:
        """获取 Agent 状态"""
        key = f"agent:state:{session_id}"
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        return None


# 使用示例
async def verification_example(redis_client: redis.Redis):
    """验证码示例"""
    storage = TempStorage(redis_client)
    
    # 发送验证码
    await storage.store_verification_code(
        phone="13800138000",
        code="123456",
        expire_seconds=300  # 5分钟
    )
    
    # 用户输入验证码
    is_valid = await storage.verify_code("13800138000", "123456")
    if is_valid:
        print("验证通过，允许登录")


async def upload_example(redis_client: redis.Redis):
    """上传进度示例"""
    storage = TempStorage(redis_client)
    
    # 模拟上传进度
    for progress in [0, 25, 50, 75, 100]:
        await storage.store_upload_progress(
            user_id=1,
            file_id="file123",
            progress=progress
        )
        print(f"上传进度：{progress}%")
    
    # 查询进度
    progress_data = await storage.get_upload_progress(1, "file123")
    print(f"当前状态：{progress_data}")
