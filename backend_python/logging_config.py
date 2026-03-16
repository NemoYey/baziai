import logging
import os
from datetime import datetime

def setup_logging():
    """配置日志系统"""
    
    # 创建logs目录
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 生成带时间戳的日志文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"breath_earth_{timestamp}.log")
    
    # 配置日志格式
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # 配置根日志记录器
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            # 文件处理器 - 详细日志
            logging.FileHandler(log_file, encoding='utf-8'),
            # 控制台处理器 - 重要信息
            logging.StreamHandler()
        ]
    )
    
    # 为不同模块设置不同的日志级别
    logging.getLogger('siliconflow_client').setLevel(logging.DEBUG)
    logging.getLogger('llm_service').setLevel(logging.INFO)
    logging.getLogger('main').setLevel(logging.INFO)
    
    # 禁用第三方库的详细日志
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    
    logging.info("=" * 80)
    logging.info("🚀 息壤服务启动")
    logging.info("=" * 80)
    logging.info(f"📅 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logging.info(f"📂 日志文件: {log_file}")
    logging.info("=" * 80)

def get_logger(name):
    """获取命名的日志记录器"""
    return logging.getLogger(name)