#!/usr/bin/env python3
"""
简化测试脚本 - 验证基本功能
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

def test_basic_endpoints():
    """测试基本端点"""
    print("🔍 测试基本端点...")
    
    # 测试根路径
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        if response.status_code == 200:
            print("✅ 根路径访问成功")
        else:
            print(f"❌ 根路径访问失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 根路径访问异常: {e}")
    
    # 测试健康检查
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ 健康检查成功")
            print(f"   服务状态: {data.get('status')}")
            llm_info = data.get('services', {}).get('llm', {})
            print(f"   LLM模式: {llm_info.get('service_type')}")
            print(f"   使用模型: {llm_info.get('model')}")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")

def test_bazi_calculation():
    """测试八字计算"""
    print("\n🧮 测试八字计算...")
    try:
        params = {
            "year": 1995,
            "month": 10,
            "day": 24,
            "hour": 10,
            "minute": 30
        }
        response = requests.get(f"{BASE_URL}/calculate", params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print("✅ 八字计算成功")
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

def test_ai_analysis(bazi_data):
    """测试AI分析"""
    print("\n🤖 测试AI分析...")
    if not bazi_data:
        print("❌ 无八字数据，跳过AI分析测试")
        return
    
    try:
        payload = {
            "bazi_result": bazi_data
        }
        response = requests.post(
            f"{BASE_URL}/analyze",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ AI分析成功")
            service_info = data.get('service_info', {})
            print(f"   服务类型: {service_info.get('service_type')}")
            print(f"   使用模型: {service_info.get('model')}")
            print(f"   状态: {data.get('status')}")
        else:
            print(f"❌ AI分析失败: {response.status_code}")
            print(f"   响应: {response.text}")
    except Exception as e:
        print(f"❌ AI分析异常: {e}")

def main():
    """主测试函数"""
    print("=" * 50)
    print("🧪 息壤服务简化测试")
    print("=" * 50)
    print(f"🕒 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 测试地址: {BASE_URL}")
    print()
    
    # 检查API密钥配置
    api_key = os.getenv("SILICONFLOW_API_KEY")
    if api_key:
        print(f"🔑 API密钥已配置: {api_key[:8]}...")
    else:
        print("⚠️  未配置API密钥，将使用本地模式")
    print()
    
    # 执行测试
    test_basic_endpoints()
    bazi_data = test_bazi_calculation()
    test_ai_analysis(bazi_data)
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()