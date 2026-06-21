"""
LLM 客户端 - 统一接口，支持多种 API 提供商

设计理念：
1. 统一接口：所有 LLM 调用都通过这个类
2. 易于切换：通过配置切换不同的 API 提供商
3. 将来迁移：切换到自部署 vLLM 只需改配置，代码不变
"""
from typing import AsyncIterator, Optional
from openai import AsyncOpenAI
import structlog

logger = structlog.get_logger()


class LLMClient:
    """
    LLM 统一客户端
    
    支持的提供商：
    - aliyun: 阿里云百炼（推荐）
    - zhipu: 智谱 AI
    - deepseek: DeepSeek
    - openai: OpenAI
    - vllm: 自部署 vLLM（将来）
    """
    
    def __init__(
        self,
        provider: str = "aliyun",
        api_key: str = "",
        base_url: Optional[str] = None,
        model: str = "qwen-plus",
    ):
        self.provider = provider
        self.model = model
        
        # 根据提供商设置 base_url
        if base_url is None:
            base_url = self._get_default_base_url(provider)
        
        # 创建 OpenAI 兼容客户端
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
        )
        
        logger.info(
            "llm_client_initialized",
            provider=provider,
            model=model,
            base_url=base_url,
        )
    
    def _get_default_base_url(self, provider: str) -> str:
        """获取默认的 API 地址"""
        urls = {
            "aliyun": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "zhipu": "https://open.bigmodel.cn/api/paas/v4",
            "deepseek": "https://api.deepseek.com/v1",
            "openai": "https://api.openai.com/v1",
            "vllm": "http://localhost:8000/v1",  # 自部署时的地址
        }
        return urls.get(provider, urls["aliyun"])
    
    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> str | AsyncIterator[str]:
        """
        对话接口
        
        Args:
            messages: 对话历史 [{"role": "user", "content": "..."}]
            temperature: 温度（0-1，越高越随机）
            max_tokens: 最大生成长度
            stream: 是否流式返回
        
        Returns:
            非流式：完整回复文本
            流式：AsyncIterator，逐 token 返回
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
            )
            
            if stream:
                return self._stream_response(response)
            else:
                return response.choices[0].message.content
        
        except Exception as e:
            logger.error(
                "llm_call_failed",
                provider=self.provider,
                model=self.model,
                error=str(e),
            )
            raise
    
    async def _stream_response(self, response) -> AsyncIterator[str]:
        """处理流式响应"""
        async for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


# ==========================================
# 使用示例
# ==========================================

async def example_usage():
    """使用示例"""
    
    # 1. 初始化客户端（阿里云百炼）
    client = LLMClient(
        provider="aliyun",
        api_key="your-api-key-here",  # 从环境变量读取
        model="qwen-plus",  # 或 qwen-turbo（更快更便宜）
    )
    
    # 2. 非流式调用
    messages = [
        {"role": "system", "content": "你是一个医疗助手"},
        {"role": "user", "content": "我头疼怎么办？"},
    ]
    response = await client.chat(messages)
    print(f"AI 回复: {response}")
    
    # 3. 流式调用（实时返回）
    async for token in await client.chat(messages, stream=True):
        print(token, end="", flush=True)


# ==========================================
# 配置说明
# ==========================================
"""
阿里云百炼配置：
1. 注册：https://bailian.console.aliyun.com/
2. 开通服务（免费额度：100万 tokens）
3. 创建 API Key
4. 添加到 .env：
   ALIYUN_API_KEY=sk-xxx

推荐模型：
- qwen-turbo: 最快最便宜（¥0.0008/1K tokens）
- qwen-plus: 平衡性能和价格（¥0.004/1K tokens）
- qwen-max: 最强（¥0.04/1K tokens）
- qwen-vl-max: 多模态，可以看图（¥0.02/1K tokens）

智谱 AI 配置：
1. 注册：https://open.bigmodel.cn/
2. 创建 API Key
3. 添加到 .env：
   ZHIPU_API_KEY=xxx

DeepSeek 配置：
1. 注册：https://platform.deepseek.com/
2. 创建 API Key
3. 添加到 .env：
   DEEPSEEK_API_KEY=sk-xxx
"""
