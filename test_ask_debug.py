#!/usr/bin/env python3
"""
问问息壤功能调试测试脚本
用于验证前端-后端通信是否正常
"""

import requests
import json
import time

def test_backend_connectivity():
    """测试后端连接性"""
    print("=" * 50)
    print("📡 后端连接性测试")
    print("=" * 50)
    
    base_url = "http://localhost:8001"
    
    # 1. 测试健康检查
    print("🧪 测试健康检查端点...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"✅ 健康检查: {response.status_code}")
        print(f"   响应: {response.json()}")
    except Exception as e:
        print(f"❌ 健康检查失败: {e}")
        return False
    
    # 2. 测试问问息壤接口
    print("\n🧪 测试问问息壤接口...")
    test_data = {
        "question": "测试问题：今天天气怎么样？",
        "user_bazi": {
            "day_master": "癸水",
            "strength": "身弱",
            "useful_god": ["木", "火"],
            "wuxing": {
                "counts": {"金": 2, "木": 1, "水": 3, "火": 1, "土": 1},
                "missing": ["木"]
            }
        }
    }
    
    try:
        print("📤 发送测试请求...")
        start_time = time.time()
        response = requests.post(
            f"{base_url}/ask_anything",
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        end_time = time.time()
        
        print(f"✅ 请求成功: {response.status_code}")
        print(f"⏱️  响应时间: {end_time - start_time:.2f}秒")
        
        if response.status_code == 200:
            result = response.json()
            print(f"📄 响应内容: {json.dumps(result, ensure_ascii=False, indent=2)}")
            return True
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            print(f"📄 错误详情: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

def test_network_diagnosis():
    """模拟网络诊断"""
    print("\n" + "=" * 50)
    print("🔍 网络诊断模拟")
    print("=" * 50)
    
    import socket
    
    # 测试端口连通性
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex(('localhost', 8001))
        sock.close()
        
        if result == 0:
            print("✅ 端口8001可达")
        else:
            print("❌ 端口8001不可达")
            return False
    except Exception as e:
        print(f"❌ 端口测试失败: {e}")
        return False
    
    # 测试DNS解析
    try:
        addr = socket.gethostbyname('localhost')
        print(f"✅ DNS解析成功: localhost -> {addr}")
    except Exception as e:
        print(f"❌ DNS解析失败: {e}")
        return False
    
    return True

def main():
    """主测试函数"""
    print("🚀 息壤问问功能调试测试")
    print("请确保后端Python服务已在端口8001运行")
    print()
    
    # 执行测试
    network_ok = test_network_diagnosis()
    if not network_ok:
        print("\n❌ 网络诊断失败，请检查后端服务是否运行")
        return
    
    backend_ok = test_backend_connectivity()
    
    print("\n" + "=" * 50)
    print("📋 测试总结")
    print("=" * 50)
    print(f"🌐 网络连接: {'✅ 通过' if network_ok else '❌ 失败'}")
    print(f"🖥️  后端服务: {'✅ 通过' if backend_ok else '❌ 失败'}")
    
    if network_ok and backend_ok:
        print("\n🎉 所有测试通过！")
        print("💡 前端应该能够正常调用问问息壤功能")
    else:
        print("\n⚠️  存在问题，请检查:")
        if not network_ok:
            print("   - 后端服务是否启动")
            print("   - 端口8001是否被占用")
        if not backend_ok:
            print("   - 后端API接口是否正常")
            print("   - 请求数据格式是否正确")

if __name__ == "__main__":
    main()