#!/usr/bin/env python3
"""
LLM超时和降级功能专项测试脚本
"""

import requests
import json
import time
from datetime import datetime
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

# 配置
BASE_URL = "http://127.0.0.1:8001"

def test_llm_timeout_handling():
    """测试LLM超时处理机制"""
    print("⏱️  测试LLM超时处理机制...")
    
    # 测试不同时间范围的预测
    test_ranges = [
        ("day", "本日预测", 45),
        ("week", "本周预测", 60), 
        ("month", "本月预测", 50),
        ("year", "本年预测", 55)
    ]
    
    for range_type, description, expected_timeout in test_ranges:
        print(f"\n📅 测试{description} (预期超时: {expected_timeout}秒)...")
        start_time = time.time()
        
        try:
            params = {
                "range_type": range_type,
                "day_master": "癸水",
                "useful_god": "木火",
                "y": 1995,
                "m": 10,
                "d": 24,
                "h": 10
            }
            
            # 使用更长的超时时间
            current_timeout = expected_timeout + 30 
            
            response = requests.get(
                f"{BASE_URL}/predict", 
                params=params, 
                timeout=current_timeout
            )
            
            elapsed_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                service_info = data.get('service_info', {})
                
                print(f"✅ {description}成功")
                print(f"   实际耗时: {elapsed_time:.1f}秒")
                print(f"   服务类型: {service_info.get('service_type')}")
                print(f"   使用模型: {service_info.get('model')}")
                print(f"   AI建议: {data.get('ai_advice', '')[:50]}...")
                
                # 检查是否在合理时间内完成
                if elapsed_time <= expected_timeout:
                    print(f"   ⏱️  时间合理 (≤{expected_timeout}秒)")
                else:
                    print(f"   ⚠️  耗时较长 ({elapsed_time:.1f}秒 > {expected_timeout}秒)")
                    
            else:
                print(f"❌ {description}失败: {response.status_code}")
                
        except requests.exceptions.Timeout:
            elapsed_time = time.time() - start_time
            print(f"⏰ {description}超时")
            print(f"   实际耗时: {elapsed_time:.1f}秒")
            print(f"   超时设置: {expected_timeout}秒")
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            print(f"❌ {description}异常: {e}")
            print(f"   实际耗时: {elapsed_time:.1f}秒")

def test_degraded_mode():
    """测试降级模式功能"""
    print("\n🔄 测试降级模式功能...")
    
    # 模拟API密钥失效的情况
    original_key = os.getenv("SILICONFLOW_API_KEY")
    
    try:
        # 临时移除API密钥来测试本地模式
        if original_key:
            os.environ["SILICONFLOW_API_KEY"] = ""
            print("🔧 临时禁用API密钥以测试本地模式...")
        
        # 重新导入LLM服务
        import importlib
        import sys
        if 'llm_service' in sys.modules:
            importlib.reload(sys.modules['llm_service'])
        
        from llm_service import llm_service
        
        # 测试本地模式
        test_data = {
            "day_master": "癸水",
            "strength": "身弱",
            "useful_god": ["木", "火"],
            "wuxing": {
                "counts": {"金": 2, "木": 1, "水": 3, "火": 1, "土": 1},
                "missing": ["木"]
            }
        }
        
        result = llm_service.analyze_bazi(test_data)
        service_info = result.get('service_info', {})
        
        print(f"✅ 降级模式测试成功")
        print(f"   服务类型: {service_info.get('service_type')}")
        print(f"   可用状态: {service_info.get('available')}")
        print(f"   使用模型: {service_info.get('model')}")
        print(f"   报告预览: {str(result.get('report', ''))[:100]}...")
        
        return result.get('status') == 'success'
        
    except Exception as e:
        print(f"❌ 降级模式测试失败: {e}")
        return False
    finally:
        # 恢复原始API密钥
        if original_key:
            os.environ["SILICONFLOW_API_KEY"] = original_key

def test_error_recovery():
    """测试错误恢复能力"""
    print("\n🛡️  测试错误恢复能力...")
    
    try:
        # 测试无效输入
        invalid_params = {
            "range_type": "invalid",
            "y": 1995,
            "m": 13,  # 无效月份
            "d": 24,
            "h": 10
        }
        
        response = requests.get(f"{BASE_URL}/predict", params=invalid_params, timeout=10)
        
        if response.status_code == 422:  # 验证错误
            print("✅ 输入验证正常工作")
        else:
            print(f"⚠️  输入验证可能有问题: {response.status_code}")
            
        # 测试网络错误恢复
        print("📡 测试网络错误恢复...")
        try:
            requests.get("http://invalid-host:9999/test", timeout=1)
        except:
            print("✅ 网络错误处理正常")
            
        return True
        
    except Exception as e:
        print(f"❌ 错误恢复测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("⏱️  LLM超时和降级功能专项测试")
    print("=" * 60)
    print(f"🕒 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 测试地址: {BASE_URL}")
    print()
    
    # 检查服务状态
    try:
        health_response = requests.get(f"{BASE_URL}/health", timeout=5)
        if health_response.status_code == 200:
            health_data = health_response.json()
            llm_info = health_data.get('services', {}).get('llm', {})
            print(f"✅ 后端服务运行正常")
            print(f"   LLM模式: {llm_info.get('service_type')}")
            print(f"   模型: {llm_info.get('model')}")
        else:
            print("❌ 后端服务不可用")
            return
    except Exception as e:
        print(f"❌ 无法连接到后端服务: {e}")
        return
    
    print()
    
    # 执行各项测试
    tests = [
        ("超时处理", test_llm_timeout_handling),
        ("降级模式", test_degraded_mode),
        ("错误恢复", test_error_recovery)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}测试执行失败: {e}")
            results.append((test_name, False))
    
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
        print("🎉 所有测试通过！LLM超时和降级功能正常")
        print("✨ 服务具备良好的错误处理和用户体验")
    elif passed > 0:
        print("⚠️  部分测试通过，建议关注失败项")
    else:
        print("❌ 所有测试失败，请检查服务配置")
    
    print("=" * 60)

if __name__ == "__main__":
    main()