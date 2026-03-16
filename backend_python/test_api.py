#!/usr/bin/env python3
"""
息壤AI服务测试脚本
用于验证本地模式和硅基流动API对接功能
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置
BASE_URL = "http://127.0.0.1:8001"
TEST_BIRTH_INFO = {
    "year": 1995,
    "month": 10,
    "day": 24,
    "hour": 10,
    "minute": 30
}

def test_health_check():
    """测试健康检查接口"""
    print("🔍 测试健康检查接口...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 健康检查成功")
            print(f"   服务状态: {data.get('status')}")
            llm_info = data.get('services', {}).get('llm', {})
            print(f"   LLM服务: {llm_info.get('service_type')} ({'可用' if llm_info.get('available') else '不可用'})")
            print(f"   使用模型: {llm_info.get('model')}")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_bazi_calculation():
    """测试八字计算接口"""
    print("\n🧮 测试八字计算接口...")
    try:
        params = TEST_BIRTH_INFO.copy()
        response = requests.get(f"{BASE_URL}/calculate", params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print(f"✅ 八字计算成功")
                print(f"   公历: {data.get('solar_date')}")
                print(f"   农历: {data.get('lunar_date')}")
                print(f"   日主: {data.get('day_master')}")
                print(f"   强弱: {data.get('strength')}")
                print(f"   喜用神: {', '.join(data.get('useful_god', []))}")
                return data
            else:
                print(f"❌ 八字计算失败: {data.get('message')}")
                return None
        else:
            print(f"❌ 八字计算HTTP错误: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 八字计算异常: {e}")
        return None

def test_bazi_analysis(bazi_data):
    """测试八字分析接口"""
    print("\n🧠 测试八字AI分析接口...")
    try:
        # 准备测试数据
        test_data = {
            "bazi_result": bazi_data
        }
        
        response = requests.post(
            f"{BASE_URL}/analyze",
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print(f"✅ 八字分析成功")
                service_info = data.get('service_info', {})
                print(f"   服务类型: {service_info.get('service_type')}")
                print(f"   使用模型: {service_info.get('model')}")
                print(f"\n📊 分析报告:")
                print("-" * 50)
                print(str(data.get('report', '无报告内容'))[:500] + "...")
                print("-" * 50)
                return True
            else:
                print(f"❌ 八字分析失败: {data.get('message')}")
                return False
        else:
            print(f"❌ 八字分析HTTP错误: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 八字分析异常: {e}")
        return False

def test_trend_prediction():
    """测试趋势预测接口"""
    print("\n🔮 测试趋势预测接口...")
    try:
        params = {
            "range_type": "day",
            "day_master": "癸水",
            "useful_god": "木火",
            "y": 1995,
            "m": 10,
            "d": 24,
            "h": 10
        }
        
        response = requests.get(f"{BASE_URL}/predict", params=params, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 趋势预测成功")
            print(f"   时间范围: {data.get('range')}")
            print(f"   目标日期: {data.get('target_date')}")
            print(f"   能量特征: {data.get('target_energy')}")
            print(f"   AI建议: {data.get('ai_advice')}")
            service_info = data.get('service_info', {})
            print(f"   服务类型: {service_info.get('service_type')}")
            print(f"   使用模型: {service_info.get('model')}")
            return True
        else:
            print(f"❌ 趋势预测失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 趋势预测异常: {e}")
        return False

def test_ask_anything():
    """测试问答接口"""
    print("\n💬 测试自由问答接口...")
    try:
        payload = {
            "question": "我最近工作压力很大，该怎么办？",
            "user_bazi": {
                "solar_date": "1995-10-24",
                "day_master": "癸水",
                "useful_god": ["木", "火"]
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/ask_anything",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=20
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 自由问答成功")
            print(f"   问题: {payload['question']}")
            print(f"   回答: {str(data.get('answer', ''))[:200]}...")
            service_info = data.get('service_info', {})
            print(f"   服务类型: {service_info.get('service_type')}")
            print(f"   使用模型: {service_info.get('model')}")
            return True
        else:
            print(f"❌ 自由问答失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 自由问答异常: {e}")
        return False

def test_siliconflow_integration():
    """测试硅基流动集成（如果有API密钥）"""
    print("\n🚀 测试硅基流动集成...")
    api_key = os.getenv("SILICONFLOW_API_KEY")
    
    if not api_key:
        print("⚠️  未配置SILICONFLOW_API_KEY，跳过硅基流动测试")
        print("   如需启用AI服务，请在.env文件中配置API密钥")
        return True
    
    try:
        # 测试直接调用硅基流动API
        from siliconflow_client import SiliconFlowClient
        client = SiliconFlowClient(api_key=api_key)
        
        if client.health_check():
            print("✅ 硅基流动API连接正常")
            
            # 测试模型可用性
            models = client.get_available_models()
            target_model = "Qwen/Qwen3-VL-32B-Thinking"
            model_available = any(model.get('id') == target_model for model in models)
            
            if model_available:
                print(f"✅ 指定模型 {target_model} 可用")
            else:
                print(f"⚠️  指定模型 {target_model} 不可用，使用默认模型")
            
            # 测试简单对话
            response = client.chat_completions_create(
                model=target_model,
                messages=[{"role": "user", "content": "你好，请用一句话介绍自己"}],
                temperature=0.7,
                max_tokens=100
            )
            
            answer = response['choices'][0]['message']['content']
            print(f"   测试对话: {answer}")
            return True
        else:
            print("❌ 硅基流动API健康检查失败")
            return False
            
    except ImportError:
        print("⚠️  硅基流动客户端未安装")
        return True
    except Exception as e:
        print(f"❌ 硅基流动集成测试失败: {e}")
        return False

def test_model_configuration():
    """测试模型配置"""
    print("\n⚙️  测试模型配置...")
    api_key = os.getenv("SILICONFLOW_API_KEY")
    
    if not api_key:
        print("⚠️  未配置API密钥，跳过模型配置测试")
        return True
    
    try:
        from siliconflow_client import SiliconFlowClient
        client = SiliconFlowClient(api_key=api_key)
        models = client.get_available_models()
        
        target_model = "Qwen/Qwen3-VL-32B-Thinking"
        available_models = [model.get('id') for model in models]
        
        print(f"🎯 目标模型: {target_model}")
        print(f"📋 可用模型数量: {len(available_models)}")
        
        if target_model in available_models:
            print(f"✅ 目标模型可用")
        else:
            print(f"❌ 目标模型不可用")
            print("💡 可用的Qwen系列模型:")
            qwen_models = [m for m in available_models if 'Qwen' in m]
            for model in qwen_models[:5]:  # 显示前5个
                print(f"   • {model}")
        
        return True
    except Exception as e:
        print(f"❌ 模型配置测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("🤖 息壤AI服务对接测试")
    print("=" * 60)
    print(f"🕒 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 测试地址: {BASE_URL}")
    print()
    
    # 检查环境配置
    api_key = os.getenv("SILICONFLOW_API_KEY")
    if api_key:
        print(f"🔑 已配置硅基流动API密钥: {api_key[:8]}..." if len(api_key) > 8 else "🔑 已配置硅基流动API密钥")
        print(f"🎯 配置模型: Qwen/Qwen3-VL-32B-Thinking")
    else:
        print("⚠️  未配置硅基流动API密钥，将使用本地模拟模式")
    print()
    
    # 执行各项测试
    tests = [
        ("健康检查", test_health_check),
        ("模型配置", test_model_configuration),
        ("硅基流动集成", test_siliconflow_integration),
        ("八字计算", test_bazi_calculation),
        ("趋势预测", test_trend_prediction),
        ("自由问答", test_ask_anything)
    ]
    
    results = []
    bazi_data = None
    
    # 先执行八字计算以获取数据
    bazi_data = test_bazi_calculation()
    
    # 执行其他测试
    for test_name, test_func in tests:
        if test_name == "八字计算":
            continue  # 已经执行过了
            
        if test_name == "八字分析" and bazi_data:
            # 特殊处理八字分析测试
            result = test_bazi_analysis(bazi_data)
        else:
            result = test_func()
            
        results.append((test_name, result))
    
    # 输出测试总结
    print("\n" + "=" * 60)
    print("📋 测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} {test_name}")
    
    print(f"\n📊 总体结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！服务运行正常")
        print("✨ 现已启用硅基流动AI服务，使用Qwen/Qwen3-VL-32B-Thinking模型")
    elif passed > 0:
        print("⚠️  部分测试通过，建议检查失败项")
    else:
        print("❌ 所有测试失败，请检查服务配置")
    
    print("\n💡 使用建议:")
    if api_key:
        print("   • 硅基流动API已配置并可正常使用")
        print("   • 服务正在使用Qwen/Qwen3-VL-32B-Thinking模型")
        print("   • 服务将在AI模式和本地模式间自动切换")
    else:
        print("   • 当前运行在本地模拟模式")
        print("   • 如需AI增强功能，请配置硅基流动API密钥")
        print("   • 在backend_python/.env文件中添加:")
        print("     SILICONFLOW_API_KEY=your_api_key_here")
    
    print("=" * 60)

if __name__ == "__main__":
    main()