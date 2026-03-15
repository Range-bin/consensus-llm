# run_personality_experiments.py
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
    stats['personality_distribution'] = str([personalities.count('stubborn'), personalities.count('suggestible'), personalities.count(None)])
    
    return stats

def generate_personalities(num_agents, distribution):
    """根据分布生成人格列表"""
    personalities = []
    for i in range(num_agents):
        r = np.random.random()
        if r < distribution[0]:
            personalities.append('stubborn')  # 固执
        elif r < distribution[0] + distribution[1]:
            personalities.append('suggestible')  # 顺从
        else:
            personalities.append(None)  # 无个性
    return personalities

def main():
    # 加载配置
    config = load_config()
    
    # 实验参数
    num_agents = 4  # 固定智能体数量
    temperatures = [0.0, 0.7]  # 要测试的温度
    personality_distributions = [
        [1.0, 0.0, 0.0],  # 全固执
        [0.0, 1.0, 0.0],  # 全顺从
        [0.5, 0.5, 0.0],  # 一半固执一半顺从
        [0.2, 0.2, 0.6],  # 混合分布
        [0.0, 0.0, 1.0]   # 无个性
    ]
    experiments_per_setting = config.get('experiments_per_setting', 100)  # 每组实验次数
    
    # 结果存储
    all_results = []
    
    # 创建保存目录
    os.makedirs('data/results', exist_ok=True)
    
    # 开始实验
    exp_id = 0
    for temp in temperatures:
        for distribution in personality_distributions:
            print(f"\n=== 开始实验: temperature={temp}, distribution={distribution} ===")
            for i in tqdm(range(experiments_per_setting), desc=f"进度"):
                # 生成人格列表
                personalities = generate_personalities(num_agents, distribution)
                
                # 运行单个实验
                result = run_single_experiment(
                    config=config,
                    exp_id=exp_id,
                    num_agents=num_agents,
                    temperature=temp,
                    personalities=personalities
                )
                all_results.append(result)
                exp_id += 1
    
    # 保存结果到CSV
    df = pd.DataFrame(all_results)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'data/results/personality_results_{timestamp}.csv'
    df.to_csv(filename, index=False)
    print(f"\n✅ 所有实验完成，结果已保存至: {filename}")
    
    # 打印基本统计信息
    print("\n=== 初步统计 ===")
    summary = df.groupby(['temperature', 'personality_distribution']).agg({
        'consensus_value': ['mean', 'std'],
        'converged': 'mean'
    }).round(3)
    print(summary)

if __name__ == '__main__':
    main()