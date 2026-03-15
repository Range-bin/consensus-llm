# plot_figure3.py
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 读取结果文件
result_files = [f for f in os.listdir('data/results') if f.startswith('topology_results')]
latest_file = sorted(result_files)[-1]  # 取最新的
df = pd.read_csv(f'data/results/{latest_file}')

# 过滤掉未收敛的实验
df = df[df['converged'] == True]

# 按拓扑和温度分组
groups = df.groupby(['topology', 'temperature'])

# 创建画布
fig, ax = plt.subplots(figsize=(10, 6))

# 准备数据
topologies = ['fully_connected', 'ring', 'star']  # 排除未收敛的directed_line
temperatures = sorted(df['temperature'].unique())

# 颜色设置
colors = {0.0: 'teal', 0.7: 'coral'}

# 为每个温度绘制箱线图和散点图
for temp in temperatures:
    # 准备箱线图数据
    data = [df[(df['topology'] == t) & (df['temperature'] == temp)]['consensus_value'].values for t in topologies]
    # 绘制箱线图
    box = ax.boxplot(data, positions=[i * 2 + (temp == 0.7) for i in range(len(topologies))], 
                    widths=0.6, patch_artist=True, 
                    boxprops={'facecolor': colors[temp], 'alpha': 0.5}, 
                    whiskerprops={'color': colors[temp]}, 
                    capprops={'color': colors[temp]}, 
                    medianprops={'color': 'black'})
    
    # 绘制散点图
    for i, t in enumerate(topologies):
        x = i * 2 + (temp == 0.7)
        y = df[(df['topology'] == t) & (df['temperature'] == temp)]['consensus_value'].values
        ax.scatter([x] * len(y), y, color=colors[temp], alpha=0.6, s=20)

# 设置标签和标题
ax.set_xticks([i * 2 + 0.5 for i in range(len(topologies))])
ax.set_xticklabels(['全连接', '环形', '星形'])
ax.set_xlabel('网络拓扑')
ax.set_ylabel('共识值')
ax.set_title('网络拓扑对共识形成的影响')

# 添加图例
ax.legend(['温度=0', '温度=0.7'], loc='upper right')

# 保存图片
plt.tight_layout()
plt.savefig('data/results/figure3.png')
print("图3已保存至: data/results/figure3.png")