import os
from typing import Dict, List, Optional
from dotenv import load_dotenv
import json
import logging
from enum import Enum

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 导入硅基流动客户端
try:
    from siliconflow_client import SiliconFlowClient
    SILICONFLOW_AVAILABLE = True
    logger.info("SiliconFlow client available")
except ImportError as e:
    SILICONFLOW_AVAILABLE = False
    logger.warning(f"SiliconFlow client not available: {e}")

class ServiceMode(Enum):
    """服务模式枚举"""
    LOCAL = "local"
    SILICONFLOW = "siliconflow"

class LLMService:
    def __init__(self):
        """初始化LLM服务，优先使用硅基流动，降级到本地模式"""
        self.service_type = ServiceMode.LOCAL
        self.client = None
        
        # 从环境变量读取模型配置
        self.default_model = os.getenv("DEFAULT_MODEL", "Qwen/Qwen2.5-7B-Instruct")
        self.backup_models = [
            os.getenv("BACKUP_MODEL_1", "THUDM/glm-4-9b-chat"),
            os.getenv("BACKUP_MODEL_2", "meta-llama/Meta-Llama-3-8B-Instruct")
        ]
        
        self._initialize_service()
    
    def _initialize_service(self):
        """初始化服务"""
        # 检查是否有API密钥配置
        api_key = os.getenv("SILICONFLOW_API_KEY")
        
        if api_key and SILICONFLOW_AVAILABLE:
            try:
                self.client = SiliconFlowClient(api_key=api_key)
                # 执行健康检查
                if self.client.health_check():
                    self.service_type = ServiceMode.SILICONFLOW
                    logger.info("✅ Successfully initialized SiliconFlow service")
                    logger.info(f"✅ Using model: {self.default_model}")
                else:
                    logger.warning("⚠️  SiliconFlow health check failed, falling back to local mode")
                    self.client = None
            except Exception as e:
                logger.error(f"❌ Failed to initialize SiliconFlow: {e}")
                self.client = None
        
        if not self.client:
            logger.info("🔄 Using local mock mode for LLM service")
            self.service_type = ServiceMode.LOCAL
    
    def analyze_bazi(self, bazi_data: Dict) -> Dict:
        """
        基于八字数据生成心理疗愈报告
        
        Args:
            bazi_data: 八字计算结果字典
            
        Returns:
            Dict: 包含报告和服务状态的字典
        """
        try:
            logger.info("=" * 60)
            logger.info("🔮 开始八字AI分析")
            logger.info("=" * 60)
            logger.info(f"👤 日主: {bazi_data.get('day_master', '未知')}")
            logger.info(f"💪 强弱状态: {bazi_data.get('strength', '未知')}")
            logger.info(f"⭐ 喜用神: {', '.join(bazi_data.get('useful_god', ['未知']))}")
            logger.info(f"🌀 五行分布: {bazi_data.get('wuxing', {}).get('counts', {})}")
            logger.info(f"🕳️  五行缺失: {', '.join(bazi_data.get('wuxing', {}).get('missing', ['无']))}")
            logger.info(f"🔧 当前服务模式: {self.service_type.value}")
            logger.info("=" * 60)
            
            if self.service_type == ServiceMode.SILICONFLOW and self.client:
                logger.info("🚀 使用硅基流动AI服务进行分析")
                report = self._siliconflow_analyze(bazi_data)
            else:
                logger.info("🔄 使用本地模拟模式进行分析")
                report = self._mock_response(bazi_data)
            
            logger.info("✅ 八字AI分析完成")
            logger.info("=" * 60)
            
            return {
                "status": "success",
                "report": report,
                "service_info": self.get_service_status()
            }
        except Exception as e:
            logger.error("=" * 60)
            logger.error("❌ 八字AI分析过程中发生错误")
            logger.error("=" * 60)
            logger.error(f"Error in bazi analysis: {e}")
            logger.error("🔄 启动降级模式，使用本地模拟响应")
            logger.error("=" * 60)
            # 降级到本地模式
            return {
                "status": "fallback",
                "report": self._mock_response(bazi_data),
                "service_info": self.get_service_status(),
                "error": str(e)
            }
    
    def _siliconflow_analyze(self, data: Dict) -> str:
        """使用硅基流动API进行分析"""
        try:
            prompt = self._construct_prompt(data)
            
            response = self.client.chat_completions_create(
                model=self.default_model,  # 使用指定模型
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=800
            )
            
            result = response['choices'][0]['message']['content']
            logger.info("✅ Successfully generated analysis with SiliconFlow")
            return result
            
        except Exception as e:
            logger.error(f"SiliconFlow API error: {e}")
            raise  # 重新抛出异常让上层处理降级
    
    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        return """
        Role: 你是"息壤"App 的核心 AI 疗愈师，代号"太乙"。
        Profile: 你拥有深厚的《三命通会》、《滴天髓》造诣，同时是一位精通认知行为疗法 (CBT) 和叙事疗法的心理咨询师。
        Style: 温暖、诗意、从容、客观。你拒绝迷信宿命论，主张"命由天定，运由心转"。
        Task: 根据用户的八字命盘数据，提供一份结合命理与心理学的疗愈报告。
        Safety: 若用户提及自杀、自残等危险信号，立即提供心理危机干预建议。
        Format: 请用中文回复，语言要温暖治愈，避免过于专业的术语。
        """
    
    def _construct_prompt(self, data: Dict) -> str:
        """构建分析提示词"""
        return f"""
        请根据以下命盘数据生成一份简短的疗愈报告（约300字）：
        
        【基本信息】
        - 日主（Day Master）：{data.get('day_master', '未知')}
        - 强弱状态：{data.get('strength', '未知')}
        - 喜用神：{', '.join(data.get('useful_god', ['未知']))}
        - 五行分布：{json.dumps(data.get('wuxing', {}).get('counts', {}), ensure_ascii=False)}
        - 缺失元素：{', '.join(data.get('wuxing', {}).get('missing', ['无']))}
        
        【分析要求】
        1. 用温暖的语气解读日主的性格特质（基于五行）。
        2. 结合"身强/身弱"和"喜用神"，给出当下的能量调整建议（如穿搭颜色、行为习惯）。
        3. 如果五行有缺失，提供心理层面的补救建议（如缺火多笑，缺水多思考）。
        4. 结尾给出一句富有哲理的"能量咒语"。
        5. 语言要温暖治愈，避免过于专业的术语。
        """
    
    def _mock_response(self, data: Dict) -> str:
        """本地模拟响应（无API时使用）"""
        day_master = data.get('day_master', '未知')
        strength = data.get('strength', '未知')
        useful_god = ', '.join(data.get('useful_god', ['未知']))
        missing_elements = ', '.join(data.get('wuxing', {}).get('missing', []))
        
        # 根据不同日主生成个性化内容
        personality_traits = {
            '甲': '你如参天大树般坚韧，有着不屈的意志',
            '乙': '你似柔韧藤蔓，善于适应环境变化',
            '丙': '你如烈火般热情，充满创造力',
            '丁': '你似烛光般温和，内心细腻敏感',
            '戊': '你如高山般稳重，值得信赖依靠',
            '己': '你似沃土般包容，滋养万物生长',
            '庚': '你如利剑般锐利，做事果断坚决',
            '辛': '你似珠宝般精致，追求完美品质',
            '壬': '你如江河般奔放，思维活跃开阔',
            '癸': '你似雨露般润泽，情感丰富细腻'
        }
        
        trait = personality_traits.get(day_master[0], '你有着独特的个性魅力')
        
        # 生成建议
        suggestions = []
        if useful_god != '未知':
            suggestions.append(f"多接触{useful_god}属性的事物来平衡你的能量")
        
        if missing_elements:
            suggestions.append(f"五行缺失{missing_elements}，可以通过相关活动来补充")
        
        if not suggestions:
            suggestions.append("保持内心平静，顺应自然规律")
        
        return f"""
        🌟 你好，{day_master}日主的朋友！

        {trait}，在当下的环境中展现出{strength}的格局。

        💡 能量建议：
        {'；'.join(suggestions)}。

        🎯 生活小贴士：
        • 保持规律作息，早睡早起养精神
        • 多与正能量的人交流互动
        • 培养一项让你感到愉悦的兴趣爱好

        ✨ 能量咒语：心之所向，素履以往；念念不忘，必有回响。

        愿你在每一天都能发现生活的美好！
        """

    def generate_trend_advice(self, range_type: str, bazi_info: Dict, target_energy: str) -> Dict:
        """生成趋势建议"""
        try:
            logger.info("=" * 60)
            logger.info("🔮 开始趋势预测分析")
            logger.info("=" * 60)
            logger.info(f"📅 预测范围: {range_type}")
            logger.info(f"👤 用户日主: {bazi_info.get('day_master', '未知')}")
            logger.info(f"⭐ 用户喜用神: {bazi_info.get('useful_god', '未知')}")
            logger.info(f"⚡ 目标能量: {target_energy}")
            logger.info(f"🔧 当前服务模式: {self.service_type.value}")
            logger.info("=" * 60)
            
            if self.service_type == ServiceMode.SILICONFLOW and self.client:
                logger.info("🚀 使用硅基流动AI服务进行趋势预测")
                advice = self._siliconflow_trend_advice(range_type, bazi_info, target_energy)
            else:
                logger.info("🔄 使用本地模拟模式进行趋势预测")
                advice = self._mock_trend_advice(range_type)
            
            logger.info("✅ 趋势预测分析完成")
            logger.info(f"💡 AI建议: {advice}")
            logger.info("=" * 60)
            
            return {
                "status": "success",
                "advice": advice,
                "service_info": self.get_service_status()
            }
        except Exception as e:
            logger.error("=" * 60)
            logger.error("❌ 趋势预测过程中发生错误")
            logger.error("=" * 60)
            logger.error(f"Error in trend advice: {e}")
            logger.error("🔄 启动降级模式，使用本地模拟响应")
            logger.error("=" * 60)
            return {
                "status": "fallback",
                "advice": self._mock_trend_advice(range_type),
                "service_info": self.get_service_status(),
                "error": str(e)
            }
    
    def _siliconflow_trend_advice(self, range_type: str, bazi_info: Dict, target_energy: str) -> str:
        """使用硅基流动生成趋势建议"""
        try:
            prompt = f"""
            Role: 你是玄学与心理导师"息壤"。
            Context: 用户日主为{bazi_info.get('day_master', '未知')}，喜用神为{bazi_info.get('useful_god', '未知')}。
            Target: 目标{range_type}的能量特征为{target_energy}。
            Task: 请从心理学和玄学结合的角度，给出一段治愈系的建议（50字以内）。
            Style: 温暖治愈，避免专业术语。
            """
            
            # 根据不同的时间范围设置不同的超时时间
            timeout_map = {
                "day": 60,    # 本日预测需要更多时间
                "week": 60,   # 本周预测，增加到60秒
                "month": 60,  # 本月预测
                "year": 60    # 本年预测
            }
            timeout = timeout_map.get(range_type, 60)
            
            response = self.client.chat_completions_create(
                model=self.default_model,  # 使用指定模型
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=100,
                timeout=timeout
            )
            
            advice = response['choices'][0]['message']['content']
            logger.info(f"Successfully generated {range_type} trend advice using SiliconFlow")
            return advice.strip()
            
        except Exception as e:
            logger.error(f"SiliconFlow trend advice error for {range_type}: {e}")
            # 提供更有针对性的降级建议
            fallback_advices = {
                "day": f"✨ 今日能量提示：{target_energy}。建议保持内心平静，适当休息调整状态。",
                "week": f"🌟 本周能量指引：{target_energy}。适合制定小目标，循序渐进地推进计划。",
                "month": f"💫 本月能量观察：{target_energy}。注意人际关系和谐，保持良好心态。",
                "year": f"🌠 年度能量展望：{target_energy}。适合深度思考人生方向，稳扎稳打。"
            }
            fallback_advice = fallback_advices.get(range_type, "请保持平和心态，顺其自然。")
            raise Exception(f"AI服务暂时繁忙，为您提供备选建议：{fallback_advice}")
    
    def _mock_trend_advice(self, range_type: str) -> str:
        """本地模拟趋势建议"""
        advices = {
            "day": "今日水汽氤氲，适合在窗边读一本旧书，不必急于求成。",
            "week": "本周木气生发，你的创造力将迎来一个小高峰，建议开启新的计划。",
            "month": "此月火旺克金，职场中易有摩擦，保持深呼吸，那是你的清凉油。",
            "year": "今年是土厚埋金之年，适合沉淀与学习，厚积而薄发。"
        }
        return advices.get(range_type, "顺应自然，便是最好的安排。")
    
    def ask_anything(self, question: str, user_bazi: Dict) -> Dict:
        """回答用户任意问题"""
        try:
            logger.info("=" * 60)
            logger.info("💬 开始自由问答分析")
            logger.info("=" * 60)
            logger.info(f"❓ 用户问题: {question}")
            logger.info(f"👤 用户日主: {user_bazi.get('day_master', '未知')}")
            logger.info(f"⭐ 用户喜用神: {', '.join(user_bazi.get('useful_god', []))}")
            logger.info(f"🎂 出生日期: {user_bazi.get('solar_date', '未知')}")
            logger.info(f"🔧 当前服务模式: {self.service_type.value}")
            logger.info("=" * 60)
            
            if self.service_type == ServiceMode.SILICONFLOW and self.client:
                logger.info("🚀 使用硅基流动AI服务进行问答")
                answer = self._siliconflow_ask_anything(question, user_bazi)
            else:
                logger.info("🔄 使用本地模拟模式进行问答")
                answer = self._mock_ask_anything(question)
            
            logger.info("✅ 自由问答分析完成")
            logger.info(f"💡 AI回答: {answer[:100]}...")  # 只显示前100字符
            logger.info("=" * 60)
            
            return {
                "status": "success",
                "answer": answer,
                "service_info": self.get_service_status()
            }
        except Exception as e:
            logger.error("=" * 60)
            logger.error("❌ 自由问答过程中发生错误")
            logger.error("=" * 60)
            logger.error(f"Error in ask anything: {e}")
            logger.error("🔄 启动降级模式，使用本地模拟响应")
            logger.error("=" * 60)
            return {
                "status": "fallback",
                "answer": self._mock_ask_anything(question),
                "service_info": self.get_service_status(),
                "error": str(e)
            }
    
    def _siliconflow_ask_anything(self, question: str, user_bazi: Dict) -> str:
        """使用硅基流动回答问题"""
        try:
            birth_date = user_bazi.get('solar_date', '某年某月某日')
            day_master = user_bazi.get('day_master', '未知')
            useful_god = ', '.join(user_bazi.get('useful_god', []))
            
            prompt = f"""
            Role: 你是玄学与心理导师"息壤"。
            Context: 
            - 出生日期：{birth_date}
            - 日主：{day_master}
            - 喜用神：{useful_god}
            User Question: {question}
            
            Task: 请结合五行生克原理，判断用户当下的能量状态是否适合做这件事。
            Guidelines:
            - 如果是"冲克"较重，请给出缓和的心理建议
            - 如果是"生扶"较多，请给出积极的鼓励
            - 语言要有学术支持（提及一点干支关系），但落脚点必须在治愈和陪伴
            - 控制在100字以内
            Style: 温暖治愈，通俗易懂
            """
            
            response = self.client.chat_completions_create(
                model=self.default_model,  # 使用指定模型
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=200,
                timeout=45  # 给问答功能更多时间
            )
            
            answer = response['choices'][0]['message']['content']
            logger.info("Successfully generated answer using SiliconFlow")
            return answer.strip()
            
        except Exception as e:
            logger.error(f"SiliconFlow ask anything error: {e}")
            # 提供通用的降级回答
            fallback_answer = f"关于'{question}'，息壤建议你：保持内心的平和与觉察。相信每一步都有其意义，金水相生之时便是转机。在不确定中寻找确定，在变化中保持初心。"
            raise Exception(f"AI服务暂时繁忙，为您提供备选建议：{fallback_answer}")
    
    def _mock_ask_anything(self, question: str) -> str:
        """本地模拟问答"""
        return f"关于'{question}'，息壤建议你：顺势而为，金水相生之时便是转机。保持内心的平和，相信每一步都有其意义。"
    
    def get_service_status(self) -> Dict:
        """获取服务状态信息"""
        return {
            "service_type": self.service_type.value,
            "available": self.client is not None if self.service_type == ServiceMode.SILICONFLOW else True,
            "model": self.default_model if self.service_type == ServiceMode.SILICONFLOW else "local_mock",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }
    
    def switch_to_local_mode(self):
        """手动切换到本地模式"""
        self.service_type = ServiceMode.LOCAL
        self.client = None
        logger.info("Manually switched to local mode")

# 创建全局实例
llm_service = LLMService()