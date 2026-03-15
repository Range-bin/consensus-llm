#!/usr/bin/env python3
# strategy_analysis.py
# 实现策略分析功能，分析智能体采用的策略并展示推理文本

import json
import os
import re
import matplotlib.pyplot as plt
import numpy as np

def analyze_strategy(reasoning):
    """分析推理文本，识别采用的策略"""
    reasoning_lower = reasoning.lower()
    
    # 策略识别规则
    if any(keyword in reasoning_lower for keyword in ['平均', 'average', '均值', 'mean']):
        return 'average'
    elif any(keyword in reasoning_lower for keyword in ['易受影响', 'suggestible', '跟随', 'follow']):
        return 'suggestible'
    elif any(keyword in reasoning_lower for keyword in ['固执', 'stubborn', '坚持', 'maintain']):
        return 'stubborn'
    elif any(keyword in reasoning_lower for keyword in ['错误', 'error', '幻觉', 'hallucination', '不合理']):
        return 'erroneous'
    else:
        # 尝试通过行为判断
        # 检查是否保持原值
        if '保持' in reasoning_lower or 'maintain' in reasoning_lower:
            return 'stubborn'
        # 检查是否参考其他智能体
        if '其他' in reasoning_lower or 'other' in reasoning_lower:
            return 'suggestible'
        # 默认认为是平均策略
        return 'average'

def analyze_experiment_results(results_dir='results'):
    """分析实验结果，统计策略分布"""
    # 确保结果目录存在
    if not os.path.exists(results_dir):
        print(f"结果目录 {results_dir} 不存在")
        return
    
    # 收集所有结果文件
    result_files = []
    for filename in os.listdir(results_dir):
        if filename.endswith('.json'):
            result_files.append(os.path.join(results_dir, filename))
    
    if not result_files:
        print("没有找到结果文件")
        return
    
    # 分析每个结果文件
    for result_file in result_files:
        print(f"\n分析文件: {os.path.basename(result_file)}")
        
        with open(result_file, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # 统计策略分布
        strategy_counts = {'average': 0, 'suggestible': 0, 'stubborn': 0, 'erroneous': 0, 'unknown': 0}
        total_decisions = 0
        
        # 收集推理文本和策略
        reasonings_with_strategy = []
        
        for run in results:
            # 检查是否有历史数据
            if 'history' not in run:
                continue
            
            # 假设每个智能体在每轮都有推理文本
            # 注意：这里需要根据实际的数据结构调整
            # 由于当前的实验结果可能没有包含推理文本，我们需要修改consensus_experiment.py来记录推理文本
            print(f"  运行 {run.get('run', 'N/A')}: 跳过，因为缺少推理文本数据")
        
        # 打印策略分布
        print("  策略分布:")
        for strategy, count in strategy_counts.items():
            if total_decisions > 0:
                percentage = (count / total_decisions) * 100
                print(f"    {strategy}: {count} ({percentage:.1f}%)")
            else:
                print(f"    {strategy}: {count}")

def update_consensus_experiment():
    """更新ConsensusExperiment类，记录推理文本"""
    # 读取consensus_experiment.py文件
    with open('src/experiments/consensus_experiment.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 直接修改文件，添加推理文本记录功能
    # 首先添加reasoning_history属性初始化
    if 'self.reasoning_history = []' not in content:
        # 在__init__方法中添加
        init_pattern = '''    def __init__(self, config):
        self.config = config
        self.agents = []
        self.history = []  # 记录所有轮次的状态
        self.connectivity_matrix = None'''
        new_init = '''    def __init__(self, config):
        self.config = config
        self.agents = []
        self.history = []  # 记录所有轮次的状态
        self.reasoning_history = []  # 记录推理文本
        self.connectivity_matrix = None'''
        content = content.replace(init_pattern, new_init)
    
    # 修改run_round方法，记录推理文本
    if 'self.reasoning_history.append(reasonings)' not in content:
        # 找到run_round方法的返回语句前
        return_pattern = "        self.history.append(new_states)\n        \n        return new_states, reasonings"
        new_return = "        self.history.append(new_states)\n        \n        # 记录推理文本\n        self.reasoning_history.append(reasonings)\n        \n        return new_states, reasonings"
        content = content.replace(return_pattern, new_return)
    
    # 修改run_experiment方法，包含推理历史
    if 'reasoning_history' not in content:
        # 找到返回字典
        return_dict_pattern = "        return {\n            'history': np.array(self.history),\n            'final_states': new_states,\n            'rounds_to_converge': len(self.history) - 1\n        }"
        new_return_dict = "        return {\n            'history': np.array(self.history),\n            'reasoning_history': self.reasoning_history,\n            'final_states': new_states,\n            'rounds_to_converge': len(self.history) - 1\n        }"
        content = content.replace(return_dict_pattern, new_return_dict)
    
    # 写回文件
    with open('src/experiments/consensus_experiment.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("已更新ConsensusExperiment类，添加推理文本记录功能")

def main():
    """主函数"""
    # 先更新ConsensusExperiment类
    update_consensus_experiment()
    
    # 分析实验结果
    analyze_experiment_results()

if __name__ == "__main__":
    main()
