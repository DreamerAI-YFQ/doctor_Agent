"""
LLM API 测试脚本

用途：快速验证 API 配置是否正确

使用方法：
    python test_llm_api.py
"""
import asyncio
import sys
from app.services.llm_client import LLMClient
from app.config import settings


async def test_llm_api():
    """测试 LLM API 连接"""
    
    print("=" * 60)
    print("🧪 LLM API 测试")
    print("=" * 60)
    
    # 1. 检查配置
    print(f"\n📋 当前配置：")
    print(f"  提供商：{settings.LLM_PROVIDER}")
    print(f"  模型：{settings.LLM_MODEL}")
    print(f"  API Key：{'已配置 ✅' if settings.LLM_API_KEY else '未配置 ❌'}")
    
    if not settings.LLM_API_KEY:
        print("\n❌ 错误：API Key 未配置")
        print("请在 .env 文件中设置 LLM_API_KEY")
        return False
    
    # 2. 初始化客户端
    print(f"\n🔌 正在连接 {settings.LLM_PROVIDER}...")
    try:
        client = LLMClient(
            provider=settings.LLM_PROVIDER,
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL or None,
            model=settings.LLM_MODEL,
        )
        print("✅ 客户端初始化成功")
    except Exception as e:
        print(f"❌ 客户端初始化失败：{e}")
        return False
    
    # 3. 测试非流式调用
    print(f"\n🤖 测试非流式调用...")
    try:
        messages = [
            {"role": "system", "content": "你是一个医疗助手"},
            {"role": "user", "content": "你好，请简单介绍一下自己"},
        ]
        response = await client.chat(messages, temperature=0.7, max_tokens=100)
        print(f"✅ 非流式调用成功")
        print(f"📝 AI 回复：\n{response}\n")
    except Exception as e:
        print(f"❌ 非流式调用失败：{e}")
        return False
    
    # 4. 测试流式调用
    print(f"🌊 测试流式调用...")
    try:
        messages = [
            {"role": "system", "content": "你是一个医疗助手"},
            {"role": "user", "content": "患者说头疼，你应该问什么？"},
        ]
        print("📝 AI 回复（流式）：", end="", flush=True)
        
        full_response = ""
        async for token in await client.chat(messages, temperature=0.7, max_tokens=200, stream=True):
            print(token, end="", flush=True)
            full_response += token
        
        print("\n")
        print(f"✅ 流式调用成功（共 {len(full_response)} 字符）")
    except Exception as e:
        print(f"\n❌ 流式调用失败：{e}")
        return False
    
    # 5. 测试医疗场景
    print(f"🏥 测试医疗问诊场景...")
    try:
        messages = [
            {"role": "system", "content": "你是一个基层医疗问诊助手，用简单的语言询问患者症状。"},
            {"role": "user", "content": "我头疼"},
        ]
        response = await client.chat(messages, temperature=0.7, max_tokens=150)
        print(f"✅ 医疗场景测试成功")
        print(f"📝 AI 回复：\n{response}\n")
    except Exception as e:
        print(f"❌ 医疗场景测试失败：{e}")
        return False
    
    # 6. 总结
    print("=" * 60)
    print("✅ 所有测试通过！")
    print("=" * 60)
    print("\n🎉 恭喜！你的 LLM API 配置正确，可以开始使用了。")
    print("\n📌 下一步：")
    print("  1. 启动后端：python -m uvicorn app.main:app --reload")
    print("  2. 启动前端：cd frontend && pnpm dev")
    print("  3. 打开浏览器：http://localhost:3000")
    print("  4. 测试对话功能")
    
    return True


async def main():
    """主函数"""
    try:
        success = await test_llm_api()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ 测试被中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
