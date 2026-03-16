#!/usr/bin/env python3
"""
AI模型管理工具
用于查看、测试和切换不同的AI模型
"""

import os
import sys
from typing import List, Dict
from dotenv import load_dotenv

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

try:
    from siliconflow_client import SiliconFlowClient
    from llm_service import LLMService
except ImportError as e:
    print(f"导入模块失败: {e}")
    sys.exit(1)

class ModelManager:
    def __init__(self):
        """初始化模型管理器"""
        self.api_key = os.getenv("SILICONFLOW_API_KEY")
        if not self.api_key:
            raise ValueError("请先配置SILICONFLOW_API_KEY环境变量")
        
        self.client = SiliconFlowClient(api_key=self.api_key)
        self.llm_service = LLMService()
    
    def list_available_models(self) -> List[Dict]:
        """列出所有可用模型"""
        try:
            models = self.client.get_available_models()
            return models
        except Exception as e:
            print(f"获取模型列表失败: {e}")
            return []
    
    def filter_models_by_provider(self, provider: str = "Qwen") -> List[str]:
        """按提供商筛选模型"""
        models = self.list_available_models()
        filtered_models = [model['id'] for model in models if provider.lower() in model['id'].lower()]
        return filtered_models
    
    def test_model(self, model_name: str, test_prompt: str = "你好，请用一句话介绍自己") -> str:
        """测试指定模型"""
        try:
            print(f"🧪 测试模型: {model_name}")
            response = self.client.chat_completions_create(
                model=model_name,
                messages=[{"role": "user", "content": test_prompt}],
                temperature=0.7,
                max_tokens=100,
                timeout=30
            )
            result = response['choices'][0]['message']['content']
            print(f"✅ 测试成功: {result[:100]}...")
            return result
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            return ""
    
    def benchmark_models(self, models: List[str], test_prompt: str = "请简要介绍一下人工智能") -> Dict:
        """基准测试多个模型"""
        results = {}
        for model in models:
            print(f"\n🚀 基准测试: {model}")
            try:
                import time
                start_time = time.time()
                response = self.test_model(model, test_prompt)
                end_time = time.time()
                
                results[model] = {
                    "success": bool(response),
                    "response_time": round(end_time - start_time, 2),
                    "response_length": len(response) if response else 0,
                    "first_50_chars": response[:50] if response else ""
                }
            except Exception as e:
                results[model] = {
                    "success": False,
                    "error": str(e),
                    "response_time": 0,
                    "response_length": 0
                }
        return results
    
    def set_default_model(self, model_name: str):
        """设置默认模型（更新环境变量）"""
        env_file = ".env"
        if not os.path.exists(env_file):
            print(f"❌ 环境文件 {env_file} 不存在")
            return False
        
        # 读取现有配置
        with open(env_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 更新或添加DEFAULT_MODEL行
        model_line = f"DEFAULT_MODEL={model_name}\n"
        model_found = False
        
        for i, line in enumerate(lines):
            if line.startswith("DEFAULT_MODEL="):
                lines[i] = model_line
                model_found = True
                break
        
        if not model_found:
            lines.append(model_line)
        
        # 写回文件
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        print(f"✅ 默认模型已设置为: {model_name}")
        print("💡 重启服务后生效")
        return True

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI模型管理工具')
    parser.add_argument('--list', action='store_true', help='列出所有可用模型')
    parser.add_argument('--filter', type=str, help='按提供商筛选模型 (如: Qwen, THUDM)')
    parser.add_argument('--test', type=str, help='测试指定模型')
    parser.add_argument('--benchmark', type=str, nargs='+', help='基准测试多个模型')
    parser.add_argument('--set-default', type=str, help='设置默认模型')
    parser.add_argument('--interactive', action='store_true', help='交互式模式')
    
    args = parser.parse_args()
    
    try:
        manager = ModelManager()
    except ValueError as e:
        print(f"❌ {e}")
        return
    
    if args.list:
        print("📋 所有可用模型:")
        models = manager.list_available_models()
        for model in models:
            print(f"  • {model['id']}")
        print(f"\n总计: {len(models)} 个模型")
    
    elif args.filter:
        print(f"🔍 {args.filter} 系列模型:")
        filtered = manager.filter_models_by_provider(args.filter)
        for model in filtered:
            print(f"  • {model}")
        print(f"\n总计: {len(filtered)} 个模型")
    
    elif args.test:
        manager.test_model(args.test)
    
    elif args.benchmark:
        results = manager.benchmark_models(args.benchmark)
        print("\n📊 基准测试结果:")
        print("-" * 80)
        for model, result in results.items():
            if result['success']:
                print(f"{model:40} | ✓ {result['response_time']}s | {result['response_length']}字符")
            else:
                print(f"{model:40} | ✗ 错误: {result.get('error', '未知')}")
    
    elif args.set_default:
        manager.set_default_model(args.set_default)
    
    elif args.interactive:
        interactive_mode(manager)
    
    else:
        # 默认显示帮助信息
        parser.print_help()

def interactive_mode(manager):
    """交互式模式"""
    print("🎮 交互式模型管理")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("1. 查看所有模型")
        print("2. 按提供商筛选")
        print("3. 测试模型")
        print("4. 基准测试")
        print("5. 设置默认模型")
        print("0. 退出")
        
        choice = input("\n请输入选择 (0-5): ").strip()
        
        if choice == '0':
            print("👋 再见!")
            break
        elif choice == '1':
            models = manager.list_available_models()
            print(f"\n📋 可用模型 ({len(models)} 个):")
            for i, model in enumerate(models[:20]):  # 只显示前20个
                print(f"  {i+1:2d}. {model['id']}")
            if len(models) > 20:
                print(f"  ... 还有 {len(models) - 20} 个模型")
        elif choice == '2':
            provider = input("请输入提供商名称 (如 Qwen, THUDM): ").strip()
            if provider:
                filtered = manager.filter_models_by_provider(provider)
                print(f"\n🔍 {provider} 系列模型 ({len(filtered)} 个):")
                for model in filtered[:10]:  # 只显示前10个
                    print(f"  • {model}")
        elif choice == '3':
            model = input("请输入要测试的模型名称: ").strip()
            if model:
                manager.test_model(model)
        elif choice == '4':
            models_input = input("请输入要测试的模型名称(用逗号分隔): ").strip()
            if models_input:
                models = [m.strip() for m in models_input.split(',')]
                results = manager.benchmark_models(models)
                print("\n📊 测试结果:")
                for model, result in results.items():
                    status = "✓" if result['success'] else "✗"
                    print(f"  {model:30} {status} {result.get('response_time', 0)}s")
        elif choice == '5':
            model = input("请输入要设为默认的模型名称: ").strip()
            if model:
                manager.set_default_model(model)
        else:
            print("❌ 无效选择，请重新输入")

if __name__ == "__main__":
    main()