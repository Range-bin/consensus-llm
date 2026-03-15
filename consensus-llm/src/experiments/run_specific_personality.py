# run_specific_personality.py
import os
import sys
import yaml
import numpy as np
import pandas as pd
from datetime import datetime
from tqdm import tqdm   # 可选，显示进度条，如没有可 pip install tqdm

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.experiments.consensus_experiment import ConsensusExperiment

def load_config(config_path='configs/config.yaml'):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def run_single_experiment(config, exp_id, num_agents, temperature, personalities):
    """运行单个实验，返回结果字典"""
    # 创建实验实例，临时修改config中的temperature
    temp_config = config.copy()
    temp_config['temperature'] = temperature
    exp = ConsensusExperiment(temp_config)
    
    # 设置智能体（状态随机）
    exp.setup_agents(
        num_agents=num_agents,
        initial_states=None,  # 自动随机生成 0-100
        personalities=personalities
    )
    
    # 设置拓扑（默认全连接）
    exp.set_topology(temp_config.get('topology', 'fully_connected'))
    
    # 运行实验
    result = exp.run_experiment(max_rounds=config['max_rounds'])
    
    # 获取统计信息
    stats = exp.get_statistics()
    
    # 添加实验参数
    stats['experiment_id'] = exp_id
    stats['num_agents'] = num_agents
    stats['temperature'] = temperature
    stats['personalities'] = str(personalities)
    stats['personality_combo'] = '-'.join([p if p else 'none' for p in personalities])
    stats['history'] = str(result['history'])
    stats['rounds_to_converge'] = result['rounds_to_converge']
    
    return stats

def main():
    # 加载配置
    config = load_config()
    
    # 实验参数
    temperatures = [0.0, 0.7]  # 要测试的温度
    experiments_per_setting = 50  # 每组实验次数
    
    # 特定人格组合
    specific_combinations = [
        # 2个智能体的三种组合
        {'num_agents': 2, 'personalities': ['stubborn', 'suggestible'], 'name': 'stubborn-suggestible'},
        {'num_agents': 2, 'personalities': ['suggestible', 'suggestible'], 'name': 'suggestible-suggestible'},
        {'num_agents': 2, 'personalities': ['stubborn', 'stubborn'], 'name': 'stubborn-stubborn'},
        # 10个智能体的两种场景
        {'num_agents': 10, 'personalities': ['suggestible'] * 10, 'name': 'all-suggestible'},
        {'num_agents': 10, 'personalities': ['stubborn'] * 3 + ['suggestible'] * 7, 'name': '3-stubborn-7-suggestible'}
    ]
    
    # 结果存储
    all_results = []
    
    # 创建保存目录
    os.makedirs('data/results', exist_ok=True)
    
    # 开始实验
    exp_id = 0
    for temp in temperatures:
        for combo in specific_combinations:
            print(f"\n=== 开始实验: temperature={temp}, combo={combo['name']} ===")
            for i in tqdm(range(experiments_per_setting), desc=f"进度"):
                # 运行单个实验
                result = run_single_experiment(
                    config=config,
                    exp_id=exp_id,
                    num_agents=combo['num_agents'],
                    temperature=temp,
                    personalities=combo['personalities']
                )
                all_results.append(result)
                exp_id += 1
    
    # 保存结果到CSV
    df = pd.DataFrame(all_results)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/specific_personality_results_{timestamp}.csv'
    df.to_csv(filename, index=False)
    print(f"\n✅ 所有实验完成，结果已保存至: {filename}")
    
    # 打印基本统计信息
    print("\n=== 初步统计 ===")
    summary = df.groupby(['temperature', 'personality_combo']).agg({
        'consensus_value': ['mean', 'std'],
        'converged': 'mean',
        'rounds_to_converge': 'mean'
    }).round(3)
    print(summary)

if __name__ == '__main__':
    main()