import requests
import json
from typing import Dict, List, Optional
import logging
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

logger = logging.getLogger(__name__)

class SiliconFlowClient:
    """硅基流动API客户端封装"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化硅基流动客户端
        
        Args:
            api_key: API密钥，如果未提供则从环境变量读取
            base_url: API基础URL，如果未提供则使用默认值
        """
        self.api_key = api_key or os.getenv("SILICONFLOW_API_KEY")
        # 更新基础URL为正确的V1接口地址，确保没有尾部斜杠
        self.base_url = (base_url or os.getenv("SILICONFLOW_BASE_URL") or 
                        "https://api.siliconflow.cn/v1").rstrip('/')
        
        if not self.api_key:
            # 如果没有API密钥，记录警告但不抛出异常，允许降级模式
            logger.warning("SiliconFlow API key is missing. Service will run in degraded mode.")
            
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        logger.info(f"SiliconFlow client initialized with base_url: {self.base_url}")
    
    def chat_completions_create(self, 
                              model: str,
                              messages: List[Dict],
                              temperature: float = 0.7,
                              max_tokens: int = 800,
                              stream: bool = False,
                              timeout: int = 60,  # 增加超时时间到60秒
                              **kwargs) -> Dict:
        """
        创建聊天完成请求
        
        Args:
            model: 模型名称 (如: Qwen/Qwen2.5-7B-Instruct)
            messages: 消息列表 [{"role": "user", "content": "你好"}]
            temperature: 温度参数 (0.0-2.0)
            max_tokens: 最大token数
            stream: 是否流式返回
            timeout: 请求超时时间(秒)
            **kwargs: 其他参数
            
        Returns:
            API响应字典
        """
        # 如果没有API密钥，直接抛出异常触发降级
        if not self.api_key:
            raise Exception("API key not configured")

        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            **kwargs
        }
        
        # 增加默认超时时间到120秒，以应对网络波动和长响应
        timeout = kwargs.get('timeout', 120)
        
        try:
            # 详细的请求日志记录
            logger.info("=" * 50)
            logger.info("🤖 LLM API REQUEST DETAILS")
            logger.info("=" * 50)
            logger.info(f"📡 Request URL: {url}")
            logger.info(f"📱 Model: {model}")
            logger.info(f"⏰ Timeout: {timeout} seconds")
            logger.info(f"🌡️  Temperature: {temperature}")
            logger.info(f"📝 Max Tokens: {max_tokens}")
            logger.info(f"🔁 Stream Mode: {stream}")
            
            # 记录消息内容摘要（避免日志过长）
            if messages:
                logger.info(f"💬 Message Count: {len(messages)}")
                for i, msg in enumerate(messages[:2]):  # 只显示前2条消息
                    role = msg.get('role', 'unknown')
                    content = msg.get('content', '')[:100] + ('...' if len(msg.get('content', '')) > 100 else '')
                    logger.info(f"   [{i+1}] {role}: {content}")
                if len(messages) > 2:
                    logger.info(f"   ... and {len(messages) - 2} more messages")
            
            # 记录其他参数
            if kwargs:
                logger.info("🔧 Additional Parameters:")
                for key, value in kwargs.items():
                    logger.info(f"   {key}: {value}")
            
            logger.info("=" * 50)
            logger.info("📤 Sending request to SiliconFlow API...")
            
            # 使用 requests 发送 POST 请求
            response = requests.post(
                url, 
                headers=self.headers, 
                json=payload, 
                timeout=timeout
            )
            
            # 记录响应信息
            logger.info("=" * 50)
            logger.info("📥 LLM API RESPONSE DETAILS")
            logger.info("=" * 50)
            logger.info(f"📊 Status Code: {response.status_code}")
            logger.info(f"⏱️  Response Time: {response.elapsed.total_seconds():.2f} seconds")
            
            # 检查响应状态码
            response.raise_for_status()
            
            # 解析 JSON 响应
            data = response.json()
            
            # 记录响应内容摘要
            if 'choices' in data and len(data['choices']) > 0:
                choice = data['choices'][0]
                if 'message' in choice and 'content' in choice['message']:
                    content_length = len(choice['message']['content'])
                    logger.info(f"📄 Response Content Length: {content_length} characters")
                    logger.info(f"📝 First 200 chars: {choice['message']['content'][:200]}...")
            
            logger.info("✅ Successfully received response from SiliconFlow API")
            logger.info("=" * 50)
            
            return data
            
        except requests.exceptions.Timeout:
            logger.error("=" * 50)
            logger.error("⏰ LLM API TIMEOUT ERROR")
            logger.error("=" * 50)
            logger.error(f"SiliconFlow API request timeout after {timeout} seconds")
            logger.error(f"Request URL: {url}")
            logger.error(f"Model: {model}")
            logger.error("=" * 50)
            raise Exception(f"API请求超时({timeout}秒)，请稍后重试或选择其他时间段")
        except requests.exceptions.ConnectionError:
            logger.error("=" * 50)
            logger.error("🔌 LLM API CONNECTION ERROR")
            logger.error("=" * 50)
            logger.error("SiliconFlow API connection error")
            logger.error(f"Request URL: {url}")
            logger.error("=" * 50)
            raise Exception("无法连接到AI服务，请检查网络连接")
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP Error: {e}"
            if response.status_code == 401:
                error_msg = "API密钥无效或已过期"
            elif response.status_code == 429:
                error_msg = "API调用频率超限，请稍后重试"
            elif response.status_code >= 500:
                error_msg = "AI服务暂时不可用，请稍后重试"
            
            logger.error("=" * 50)
            logger.error("🚨 LLM API HTTP ERROR")
            logger.error("=" * 50)
            logger.error(f"SiliconFlow API HTTP error: {e}")
            logger.error(f"Status Code: {response.status_code}")
            logger.error(f"Error Message: {error_msg}")
            logger.error(f"Request URL: {url}")
            try:
                error_detail = response.json()
                logger.error(f"Error Detail: {error_detail}")
            except:
                pass
            logger.error("=" * 50)
                
            raise Exception(error_msg)
        except Exception as e:
            logger.error("=" * 50)
            logger.error("💥 LLM API UNEXPECTED ERROR")
            logger.error("=" * 50)
            logger.error(f"SiliconFlow API unexpected error: {e}")
            logger.error(f"Request URL: {url}")
            logger.error("=" * 50)
            raise Exception(f"AI服务异常: {str(e)}")
    
    def get_available_models(self) -> List[Dict]:
        """获取可用模型列表"""
        url = f"{self.base_url}/models"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            models = data.get('data', [])
            logger.info(f"Retrieved {len(models)} available models from SiliconFlow")
            return models
        except Exception as e:
            logger.error(f"Failed to get models from SiliconFlow: {e}")
            return []
    
    def health_check(self) -> bool:
        """健康检查"""
        try:
            # 尝试获取模型列表作为健康检查
            models = self.get_available_models()
            return len(models) > 0
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

# 兼容性包装器（如果需要兼容OpenAI接口）
class SiliconFlowOpenAICompat:
    """兼容OpenAI接口的包装器"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.siliconflow.cn/v1"):
        self.client = SiliconFlowClient(api_key, base_url)
        self.chat = self.ChatCompletions(self.client)
    
    class ChatCompletions:
        def __init__(self, client):
            self.client = client
            
        def create(self, **kwargs):
            return self.client.chat_completions_create(**kwargs)