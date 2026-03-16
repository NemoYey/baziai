#!/usr/bin/env python3
"""
日志分析工具 - 用于分析和查看息壤服务日志
"""

import os
import re
import json
from datetime import datetime
from collections import defaultdict, Counter

class LogAnalyzer:
    def __init__(self, log_directory="logs"):
        self.log_directory = log_directory
        self.log_files = self._get_log_files()
        
    def _get_log_files(self):
        """获取所有日志文件"""
        if not os.path.exists(self.log_directory):
            return []
        
        log_files = []
        for file in os.listdir(self.log_directory):
            if file.startswith("breath_earth_") and file.endswith(".log"):
                log_files.append(os.path.join(self.log_directory, file))
        
        # 按时间排序，最新的在前面
        log_files.sort(reverse=True)
        return log_files
    
    def analyze_recent_logs(self, hours=24):
        """分析最近几小时的日志"""
        print("=" * 80)
        print(f"📊 息壤服务日志分析报告 (最近{hours}小时)")
        print("=" * 80)
        
        if not self.log_files:
            print("❌ 未找到日志文件")
            return
        
        recent_logs = self._filter_recent_logs(hours)
        self._print_summary(recent_logs)
        self._print_detailed_analysis(recent_logs)
        
    def _filter_recent_logs(self, hours):
        """过滤最近几小时的日志"""
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        recent_logs = []
        
        for log_file in self.log_files:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    # 解析时间戳
                    try:
                        timestamp_str = line.split(' - ')[0]
                        log_time = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                        if log_time.timestamp() >= cutoff_time:
                            recent_logs.append(line.strip())
                    except:
                        continue
        
        return recent_logs
    
    def _print_summary(self, logs):
        """打印日志摘要"""
        print("\n📈 日志统计摘要:")
        print("-" * 40)
        
        # 统计各类日志级别
        level_counts = Counter()
        llm_calls = 0
        errors = 0
        
        for line in logs:
            if ' - INFO - ' in line:
                level_counts['INFO'] += 1
            elif ' - ERROR - ' in line:
                level_counts['ERROR'] += 1
                errors += 1
            elif ' - WARNING - ' in line:
                level_counts['WARNING'] += 1
            elif ' - DEBUG - ' in line:
                level_counts['DEBUG'] += 1
            
            # 统计LLM调用
            if '🚀 使用硅基流动AI服务' in line:
                llm_calls += 1
        
        print(f"📝 总日志条数: {len(logs)}")
        print(f"ℹ️  INFO级别: {level_counts['INFO']}")
        print(f"⚠️  WARNING级别: {level_counts['WARNING']}")
        print(f"❌ ERROR级别: {level_counts['ERROR']}")
        print(f"🐛 DEBUG级别: {level_counts['DEBUG']}")
        print(f"🤖 LLM API调用次数: {llm_calls}")
        print(f"💥 错误次数: {errors}")
    
    def _print_detailed_analysis(self, logs):
        """打印详细分析"""
        print("\n🔍 详细分析:")
        print("-" * 40)
        
        # 分析错误模式
        error_patterns = defaultdict(int)
        llm_models = defaultdict(int)
        user_activities = []
        
        for line in logs:
            # 错误分析
            if '❌' in line:
                error_type = self._classify_error(line)
                error_patterns[error_type] += 1
            
            # LLM模型使用统计
            if '📱 Model:' in line:
                model_match = re.search(r'📱 Model: ([\w\/\-]+)', line)
                if model_match:
                    model = model_match.group(1)
                    llm_models[model] += 1
            
            # 用户活动追踪
            if any(keyword in line for keyword in ['👤 用户', '🔮 开始', '📊 收到']):
                user_activities.append(line)
        
        # 打印错误分析
        if error_patterns:
            print("🚨 错误类型统计:")
            for error_type, count in sorted(error_patterns.items(), key=lambda x: x[1], reverse=True):
                print(f"   {error_type}: {count}次")
        
        # 打印模型使用情况
        if llm_models:
            print("\n🤖 AI模型使用统计:")
            for model, count in sorted(llm_models.items(), key=lambda x: x[1], reverse=True):
                print(f"   {model}: {count}次")
        
        # 打印最近用户活动
        if user_activities:
            print("\n👥 最近用户活动 (最近10条):")
            for activity in user_activities[-10:]:
                # 简化显示
                simplified = activity.replace(' - INFO - ', ' | ')
                print(f"   {simplified}")

    def _classify_error(self, line):
        """分类错误类型"""
        if 'timeout' in line.lower():
            return "超时错误"
        elif 'connection' in line.lower():
            return "连接错误"
        elif 'API密钥' in line:
            return "认证错误"
        elif 'frequency' in line.lower() or '429' in line:
            return "频率限制"
        elif '500' in line:
            return "服务器错误"
        else:
            return "其他错误"
    
    def tail_logs(self, lines=20):
        """实时查看最新日志"""
        print("=" * 80)
        print("📋 实时日志查看 (最新{}行)".format(lines))
        print("=" * 80)
        
        if not self.log_files:
            print("❌ 未找到日志文件")
            return
        
        latest_file = self.log_files[0]
        print(f"📂 查看文件: {latest_file}")
        print("-" * 80)
        
        try:
            with open(latest_file, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                
                for line in recent_lines:
                    print(line.strip())
        except Exception as e:
            print(f"❌ 读取日志文件失败: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='息壤服务日志分析工具')
    parser.add_argument('--hours', type=int, default=24, help='分析最近几小时的日志')
    parser.add_argument('--tail', type=int, nargs='?', const=20, help='查看最新N行日志')
    parser.add_argument('--dir', default='logs', help='日志目录路径')
    
    args = parser.parse_args()
    
    analyzer = LogAnalyzer(args.dir)
    
    if args.tail is not None:
        analyzer.tail_logs(args.tail)
    else:
        analyzer.analyze_recent_logs(args.hours)

if __name__ == "__main__":
    main()