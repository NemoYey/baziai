#!/usr/bin/env python3
"""
快速模型测试脚本
用于快速验证不同模型的基本功能
"""

import os
import sys
from dotenv import load_dotenv

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

def quick_model_test():
    """快速测试当前配置的模型"""
    print("=" * 60)
    print("🚀 快速模型测试")
    print("=" * 60)
    
    try:
        from llm_service import LLMService
        llm_service = LLMService()
        
        print(f"🔧 当前配置:")
        print(f"   服务模式: {llm_service.service_type.value}")
        print(f"   默认模型: {llm_service.default_model}")
        print()
        
        # 测试八字分析功能
        print("📊 测试八字分析功能...")
        test_bazi_data = {
            'day_master': '癸水',
            'strength': '身弱',
            'useful_god': ['木', '火'],
            'wuxing': {
                'counts': {'金': 2, '木': 1, '水': 3, '火': 1, '土': 1},
                'missing': ['木']
            }
        }
        
        result = llm_service.analyze_bazi(test_bazi_data)
        print(f"✅ 分析状态: {result['status']}")
        print(f"   服务类型: {result['service_info']['service_type']}")
        print(f"   使用模型: {result['service_info']['model']}")
        print(f"   报告预览: {result['report'][:100]}...")
        
        # 测试趋势预测
        print("\n🔮 测试趋势预测功能...")
        trend_result = llm_service.generate_trend_advice(
            'week', 
            {'day_master': '癸水', 'useful_god': '木火'}, 
            '木旺之周'
        )
        print(f"✅ 预测状态: {trend_result['status']}")
        print(f"   建议内容: {trend_result['advice']}")
        
        # 测试问答功能
        print("\n💬 测试问答功能...")
        ask_result = llm_service.ask_anything(
            "我最近工作压力很大怎么办？",
            {'day_master': '癸水', 'useful_god': ['木', '火']}
        )
        print(f"✅ 问答状态: {ask_result['status']}")
        print(f"   回答内容: {ask_result['answer']}")
        
        print("\n" + "=" * 60)
        print("🎉 所有测试完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_specific_model(model_name):
    """测试指定模型"""
    print(f"🧪 测试模型: {model_name}")
    
    try:
        from siliconflow_client import SiliconFlowClient
        api_key = os.getenv("SILICONFLOW_API_KEY")
        if not api_key:
            print("❌ 未配置API密钥")
            return
            
        client = SiliconFlowClient(api_key=api_key)
        
        response = client.chat_completions_create(
            model=model_name,
            messages=[{"role": "user", "content": "你好，请用一句话介绍自己"}],
            temperature=0.7,
            max_tokens=100
        )
        
        answer = response['choices'][0]['message']['content']
        print(f"✅ 测试成功: {answer}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='快速模型测试')
    parser.add_argument('--model', type=str, help='测试指定模型')
    
    args = parser.parse_args()
    
    if args.model:
        test_specific_model(args.model)
    else:
        quick_model_test()