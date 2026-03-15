# plot_figure5.py
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 读取结果文件
result_files = [f for f in os.listdir('data/results') if f.startswith('personality_results')]
if result_files:
    latest_file = sorted(result_files)[-1]  # 取最新的
    df = pd.read_csv(f'data/results/{latest_file}')
else:
    print("未找到人格实验结果文件")
    exit()

# 过滤掉未收敛的实验
df = df[df['converged'] == True]

# 按温度和人格分布分组
groups = df.groupby(['temperature', 'personality_distribution'])

# 创建画布
fig, ax = plt.subplots(figsize=(12, 6))

# 准备数据
temperatures = sorted(df['temperature'].unique())
personality_distributions = sorted(df['personality_distribution'].unique())

# 颜色设置
colors = {0.0: 'teal', 0.7: 'coral'}

# 为每个温度绘制箱线图和散点图
for temp in temperatures:
    # 准备箱线图数据
    data = [df[(df['personality_distribution'] == p) & (df['temperature'] == temp)]['consensus_value'].values for p in personality_distributions]
    # 绘制箱线图
    box = ax.boxplot(data, positions=[i * 2 + (temp == 0.7) for i in range(len(personality_distributions))], 
                    widths=0.6, patch_artist=True, 
                    boxprops={'facecolor': colors[temp], 'alpha': 0.5}, 
                    whiskerprops={'color': colors[temp]}, 
                    capprops={'color': colors[temp]}, 
                    medianprops={'color': 'black'})
    
    # 绘制散点图
    for i, p in enumerate(personality_distributions):
        x = i * 2 + (temp == 0.7)
        y = df[(df['personality_distribution'] == p) & (df['temperature'] == temp)]['consensus_value'].values
        ax.scatter([x] * len(y), y, color=colors[temp], alpha=0.6, s=20)

# 设置标签和标题
ax.set_xticks([i * 2 + 0.5 for i in range(len(personality_distributions))])
# 简化人格分布标签
distribution_labels = []
for p in personality_distributions:
    if '1, 0, 0' in p:
        distribution_labels.append('全固执')
    elif '0, 1, 0' in p:
        distribution_labels.append('全顺从')
    elif '2, 2, 0' in p:
        distribution_labels.append('一半固执一半顺从')
    elif '1, 1, 2' in p:
        distribution_labels.append('混合分布')
    elif '0, 0, 4' in p:
        distribution_labels.append('无个性')
    else:
        distribution_labels.append(p)

ax.set_xticklabels(distribution_labels, rotation=45, ha='right')
ax.set_xlabel('人格分布')
ax.set_ylabel('共识值')
ax.set_title('人格分布对共识形成的影响')

# 添加图例
ax.legend(['温度=0', '温度=0.7'], loc='upper right')

# 保存图片
plt.tight_layout()
plt.savefig('data/results/figure5.png')
print("图5已保存至: data/results/figure5.png")