from fastapi import FastAPI, Query, Body
from lunar_python import Solar, Lunar
from lunar_python.util import LunarUtil
from datetime import datetime
from llm_service import LLMService
import uvicorn
import json
import logging

# 导入并设置日志配置
from logging_config import setup_logging, get_logger
setup_logging()
logger = get_logger(__name__)

app = FastAPI()
llm_service = LLMService()

def calculate_strength_and_useful_god(bazi, counts):
    """
    Simplified algorithm to determine Day Master strength and Useful God.
    """
    day_gan = bazi.getDayGan()
    day_gan_wuxing = LunarUtil.WU_XING_GAN[day_gan]
    
    # Define generating relationships (Mother generates Child)
    # Wood -> Fire -> Earth -> Metal -> Water -> Wood
    generating = {
        "木": "水",
        "火": "木",
        "土": "火",
        "金": "土",
        "水": "金"
    }
    
    same_element_count = counts.get(day_gan_wuxing, 0)
    mother_element = generating[day_gan_wuxing]
    mother_element_count = counts.get(mother_element, 0)
    
    # Total support score (Self + Mother)
    # Total 8 characters. If Self + Mother >= 4 (simplified), likely Strong.
    # More precise: Month Zhi (Yue Ling) has high weight.
    
    month_zhi = bazi.getMonthZhi()
    month_zhi_wuxing = LunarUtil.WU_XING_ZHI[month_zhi]
    
    is_month_supporting = (month_zhi_wuxing == day_gan_wuxing) or (month_zhi_wuxing == mother_element)
    
    # Simple Point System
    # Month Zhi: 40 points if supporting
    # Other 6 (excluding Day Gan itself): 10 points each if supporting
    
    score = 0
    if is_month_supporting:
        score += 40
    
    # Check other pillars (Year Gan/Zhi, Month Gan, Day Zhi, Time Gan/Zhi)
    # We use the 'counts' which already aggregated them, but we need to subtract Day Gan itself (1 count)
    # and check Month Zhi again if we double counted?
    # Let's iterate explicitly for clarity.
    
    pillars = [
        (bazi.getYearGan(), "gan"), (bazi.getYearZhi(), "zhi"),
        (bazi.getMonthGan(), "gan"), # Month Zhi handled separately? No, let's include all.
        (bazi.getDayZhi(), "zhi"),
        (bazi.getTimeGan(), "gan"), (bazi.getTimeZhi(), "zhi")
    ]
    
    # Add Month Zhi separately if not in loop above?
    # Wait, getYearWuXing returns combined string.
    # Let's re-evaluate based on the 'counts' map which is already computed.
    
    # Total units of Support = (Same Element Count) + (Mother Element Count)
    # Note: 'counts' includes the Day Gan itself.
    support_units = same_element_count + mother_element_count
    
    # Basic Rule:
    # If Support Units >= 4 (out of 8) AND Month Zhi supports -> Strong (Shen Qiang)
    # If Support Units < 4 -> Weak (Shen Ruo)
    # Adjust for Month Zhi dominance.
    
    is_strong = False
    if is_month_supporting:
        if support_units >= 3: # Month(40%) + 2 others -> Strong
            is_strong = True
    else:
        if support_units >= 6: # Need many to overcome Month
            is_strong = True
            
    strength_msg = "身强" if is_strong else "身弱"
    
    # Determine Useful God (Xi Yong Shen)
    # Strong: Suppress (Ke), Drain (Xie), Consume (Hao)
    # Weak: Support (Sheng), Help (Fu/Bi)
    
    # Relations:
    # Ke (Control): Metal controls Wood
    # Xie (Drain): Wood generates Fire (Fire drains Wood)
    # Hao (Consume): Wood controls Earth (Earth consumes Wood's energy)
    
    control_map = {"木": "金", "火": "水", "土": "木", "金": "火", "水": "土"}
    drain_map = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    consume_map = {"木": "土", "火": "金", "土": "水", "金": "木", "水": "火"}
    
    useful_gods = []
    
    if is_strong:
        # Priority: Control > Drain > Consume (Simplified)
        # 1. Control (Officer/Kill)
        useful_gods.append(control_map[day_gan_wuxing] + " (官杀)")
        # 2. Drain (Food/Hurting Officer)
        useful_gods.append(drain_map[day_gan_wuxing] + " (食伤)")
        # 3. Consume (Wealth)
        useful_gods.append(consume_map[day_gan_wuxing] + " (财星)")
    else:
        # Weak: Support (Resource) > Help (Peer)
        # 1. Support (Mother/Resource)
        useful_gods.append(mother_element + " (印枭)")
        # 2. Help (Self/Rob Wealth)
        useful_gods.append(day_gan_wuxing + " (比劫)")
        
    return strength_msg, useful_gods

@app.get("/")
def read_root():
    # Get current time
    now = datetime.now()
    # Convert to Solar then to Lunar for Bazi
    solar = Solar.fromYmdHms(now.year, now.month, now.day, now.hour, now.minute, now.second)
    lunar = solar.getLunar()
    
    logger.info("🏠 访问根路径")
    logger.info(f"🕐 当前时间: {now.isoformat()}")
    logger.info(f"📅 农历日期: {lunar.toFullString()}")
    
    return {
        "service": "BreathEarth Python Microservice",
        "status": "active",
        "current_time": now.isoformat(),
        "bazi": {
            "year": lunar.getYearInGanZhi(),
            "month": lunar.getMonthInGanZhi(),
            "day": lunar.getDayInGanZhi(),
            "time": lunar.getTimeInGanZhi()
        }
    }

@app.get("/health")
def health_check():
    """健康检查端点"""
    logger.info("🩺 健康检查请求")
    
    service_status = llm_service.get_service_status()
    logger.info(f"🔧 LLM服务状态: {service_status}")
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "llm": service_status
        }
    }

@app.get("/calculate")
def calculate_bazi(
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month"),
    day: int = Query(..., description="Day"),
    hour: int = Query(..., description="Hour"),
    minute: int = Query(0, description="Minute")
):
    try:
        solar = Solar.fromYmdHms(year, month, day, hour, minute, 0)
        lunar = solar.getLunar()
        bazi = lunar.getEightChar()
        
        # Five Elements Calculation
        year_wuxing = bazi.getYearWuXing()
        month_wuxing = bazi.getMonthWuXing()
        day_wuxing = bazi.getDayWuXing()
        time_wuxing = bazi.getTimeWuXing()
        
        elements = ["金", "木", "水", "火", "土"]
        counts = {e: 0 for e in elements}
        
        all_wuxing = year_wuxing + month_wuxing + day_wuxing + time_wuxing
        for char in all_wuxing:
            if char in counts:
                counts[char] += 1
                
        missing = [e for e, count in counts.items() if count == 0]
        
        # Calculate Strength and Useful God
        strength_msg, useful_gods = calculate_strength_and_useful_god(bazi, counts)
        
        return {
            "status": "success",
            "solar_date": solar.toFullString(),
            "lunar_date": lunar.toFullString(),
            "bazi": {
                "year": bazi.getYear(),
                "month": bazi.getMonth(),
                "day": bazi.getDay(),
                "time": bazi.getTime(),
            },
            "wuxing": {
                "year": year_wuxing,
                "month": month_wuxing,
                "day": day_wuxing,
                "time": time_wuxing,
                "counts": counts,
                "missing": missing
            },
            "day_master": bazi.getDayGan(),
            "strength": strength_msg,
            "useful_god": useful_gods,
            "di_shi": {
                "year": bazi.getYearDiShi(),
                "month": bazi.getMonthDiShi(),
                "day": bazi.getDayDiShi(),
                "time": bazi.getTimeDiShi()
            },
            "hidden_stems": {
                "year": list(bazi.getYearHideGan()),
                "month": list(bazi.getMonthHideGan()),
                "day": list(bazi.getDayHideGan()),
                "time": list(bazi.getTimeHideGan())
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/analyze")
def analyze_bazi_report(
    bazi_result: dict = Body(..., description="Complete Bazi calculation result")
):
    try:
        logger.info("📊 收到八字分析请求")
        logger.info(f"👤 日主: {bazi_result.get('day_master', '未知')}")
        
        # Extract necessary fields for prompt
        analysis_result = llm_service.analyze_bazi(bazi_result)
        
        logger.info("✅ 八字分析请求处理完成")
        return analysis_result
    except Exception as e:
        logger.error(f"❌ 八字分析请求处理失败: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/predict")
async def predict_trend(
    range_type: str = Query(..., regex="^(day|week|month|year)$"),
    day_master: str = Query(None, description="Day Master"),
    useful_god: str = Query(None, description="Useful God"),
    y: int = Query(1995, description="Birth year"),
    m: int = Query(10, description="Birth month"), 
    d: int = Query(24, description="Birth day"),
    h: int = Query(10, description="Birth hour")
):
    try:
        logger.info(f"🔮 收到趋势预测请求: {range_type}")
        logger.info(f"👤 用户信息: 日主={day_master}, 喜用神={useful_god}")
        logger.info(f"🎂 生日信息: {y}-{m:02d}-{d:02d} {h:02d}:00")
        
        # 1. 获取用户本命信息
        user_solar = Solar.fromYmdHms(y, m, d, h, 0, 0)
        user_eight_char = user_solar.getLunar().getEightChar()
        user_day_master = user_eight_char.getDayGan()
        
        # 2. 获取当前（目标）时间的干支能量
        now = datetime.now()
        target_solar = Solar.fromYmdHms(now.year, now.month, now.day, now.hour, 0, 0)
        target_lunar = target_solar.getLunar()
        
        target_energy = ""
        if range_type == "day":
            target_energy = f"流日 {target_lunar.getEightChar().getDay()}"
        elif range_type == "year":
            target_energy = f"流年 {target_lunar.getEightChar().getYear()}"
        # 周和月通常通过大运流月计算，这里简化逻辑
        else:
            target_energy = f"流月 {target_lunar.getEightChar().getMonth()}"

        # 3. 构造用户信息
        bazi_info = {
            "day_master": day_master or user_day_master,
            "useful_god": useful_god or "未知"
        }

        # 4. 调用 LLM 生成建议
        ai_result = llm_service.generate_trend_advice(range_type, bazi_info, target_energy)

        # 5. 构造返回数据 
        response_data = {
            "range": range_type,
            "target_date": now.strftime("%Y-%m-%d"),
            "target_energy": target_energy,
            "ai_advice": ai_result.get("advice", ""),
            "service_info": ai_result.get("service_info", {}),
            "energy_score": {
                "wood": 20, "fire": 10, "earth": 15, "metal": 40, "water": 15
            }
        }
        
        logger.info(f"✅ 趋势预测请求处理完成: {target_energy}")
        logger.info(f"💡 AI建议: {ai_result.get('advice', '')[:50]}...")
        
        return response_data
    except Exception as e:
        logger.error(f"❌ 趋势预测请求处理失败: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/ask_anything")
async def ask_anything(
    question: str = Body(..., embed=True),
    user_bazi: dict = Body(..., embed=True)
):
    try:
        logger.info(f"💬 收到自由问答请求")
        logger.info(f"❓ 问题: {question}")
        logger.info(f"👤 用户日主: {user_bazi.get('day_master', '未知')}")
        
        # 输入型推演：万事问息壤 
        answer_result = llm_service.ask_anything(question, user_bazi)
        
        logger.info("✅ 自由问答请求处理完成")
        return answer_result
    except Exception as e:
        logger.error(f"❌ 自由问答请求处理失败: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/api/models/list")
def list_models():
    """列出所有可用模型"""
    try:
        if hasattr(llm_service, 'client') and llm_service.client:
            models = llm_service.client.get_available_models()
            return {
                "status": "success",
                "models": [model['id'] for model in models],
                "count": len(models)
            }
        else:
            return {
                "status": "error",
                "message": "AI服务未初始化或API密钥未配置"
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"获取模型列表失败: {str(e)}"
        }

@app.get("/api/models/current")
def get_current_model():
    """获取当前使用的模型"""
    return {
        "status": "success",
        "current_model": llm_service.default_model,
        "service_type": llm_service.service_type.value,
        "backup_models": getattr(llm_service, 'backup_models', [])
    }

@app.post("/api/models/test")
def test_model(model_name: str = Body(..., embed=True)):
    """测试指定模型"""
    try:
        if not hasattr(llm_service, 'client') or not llm_service.client:
            return {
                "status": "error",
                "message": "AI服务未初始化"
            }
        
        response = llm_service.client.chat_completions_create(
            model=model_name,
            messages=[{"role": "user", "content": "你好，请用一句话回应"}],
            temperature=0.7,
            max_tokens=100
        )
        
        return {
            "status": "success",
            "model": model_name,
            "response": response['choices'][0]['message']['content']
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"模型测试失败: {str(e)}",
            "model": model_name
        }

@app.post("/api/models/switch")
def switch_model(model_name: str = Body(..., embed=True)):
    """切换默认模型（需要重启服务才能生效）"""
    try:
        # 这里只是更新环境变量，实际生效需要重启服务
        import os
        os.environ["DEFAULT_MODEL"] = model_name
        
        # 更新当前实例的默认模型
        llm_service.default_model = model_name
        
        return {
            "status": "success",
            "message": f"模型已切换为 {model_name}，重启服务后完全生效",
            "new_model": model_name
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"模型切换失败: {str(e)}"
        }

if __name__ == "__main__":
    logger.info("🚀 启动息壤Python服务")
    logger.info("🌐 服务地址: http://127.0.0.1:8001")
    logger.info("🩺 健康检查: http://127.0.0.1:8001/health")
    uvicorn.run(app, host="127.0.0.1", port=8001)