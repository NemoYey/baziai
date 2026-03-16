#!/usr/bin/env python3
"""
测试问问息壤功能的脚本
"""

import requests
import json
from datetime import datetime

def test_ask_anything_api():
    """测试问问息壤API功能"""
    print("=" * 50)
    print("🧪 测试问问息壤功能")
    print("=" * 50)
    
    # 首先进行八字计算获取必要数据
    print("🧮 正在进行八字计算...")
    calc_params = {
        "year": 1995,
        "month": 10,
        "day": 24,
        "hour": 10,
        "minute": 30
    }
    
    try:
        calc_response = requests.get(
            "http://127.0.0.1:8001/calculate", 
            params=calc_params, 
            timeout=10
        )
        
        if calc_response.status_code != 200:
            print(f"❌ 八字计算失败: {calc_response.status_code}")
            return False
            
        bazi_data = calc_response.json()
        print("✅ 八字计算成功")
        print(f"   日主: {bazi_data.get('day_master')}")
        print(f"   强弱: {bazi_data.get('strength')}")
        
        # 测试问问息壤功能
        print("\n💬 测试问问息壤功能...")
        ask_payload = {
            "question": "我最近工作压力很大，该怎么办？",
            "user_bazi": bazi_data
        }
        
        ask_response = requests.post(
            "http://127.0.0.1:8001/ask_anything",
            json=ask_payload,
            headers={"Content-Type": "application/json"},
            timeout=60  # 给AI服务更多时间
        )
        
        if ask_response.status_code == 200:
            result = ask_response.json()
            print("✅ 问问息壤功能正常")
            print(f"   服务状态: {result.get('status')}")
            
            service_info = result.get('service_info', {})
            print(f"   使用模式: {service_info.get('service_type')}")
            print(f"   使用模型: {service_info.get('model')}")
            
            answer = result.get('answer', '')
            print(f"   AI回答: {answer[:100]}..." if len(answer) > 100 else f"   AI回答: {answer}")
            
            return True
        else:
            print(f"❌ 问问息壤API调用失败: {ask_response.status_code}")
            print(f"   错误信息: {ask_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False

def main():
    """主测试函数"""
    print(f"🕒 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 测试地址: http://127.0.0.1:8001")
    print()
    
    success = test_ask_anything_api()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 测试通过！问问息壤功能正常工作")
        print("📱 前端Flutter应用现在应该可以正常使用此功能了")
    else:
        print("❌ 测试失败！请检查后端服务状态")
    print("=" * 50)

if __name__ == "__main__":
    main()