"""
策略对比可视化工具
生成多策略对比的可视化图表
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from datetime import datetime
import os
import platform


def setup_chinese_font():
    """设置中文字体"""
    if platform.system() == 'Windows':
        matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
    elif platform.system() == 'Darwin':
        matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC']
    else:
        matplotlib.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']
    
    matplotlib.rcParams['axes.unicode_minus'] = False


setup_chinese_font()


class StrategyComparisonVisualizer:
    """策略对比可视化器"""
    
    def __init__(self, comparison_df: pd.DataFrame):
        """
        初始化
        
        参数:
            comparison_df: 策略对比数据DataFrame
        """
        self.comparison_df = comparison_df
    
    def generate_all_charts(self, output_dir: str):
        """
        生成所有对比图表
        
        参数:
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)
        
        print("\n正在生成策略对比图表...")
        
        # 1. 策略收益率对比柱状图
        self._plot_return_comparison(output_dir)
        
        # 2. 策略胜率对比柱状图
        self._plot_winrate_comparison(output_dir)
        
        # 3. 风险收益比对比
        self._plot_risk_return_ratio(output_dir)
        
        # 4. 综合雷达图
        self._plot_radar_chart(output_dir)
        
        # 5. 收益率vs标准差散点图
        self._plot_return_vs_std(output_dir)
        
        print("策略对比图表生成完成！")
    
    def _plot_return_comparison(self, output_dir: str):
        """绘制策略收益率对比柱状图"""
        fig, ax = plt.subplots(figsize=(24, 8))
        
        # 按收益率排序
        df_sorted = self.comparison_df.sort_values('平均收益率(%)', ascending=True)
        
        # 绘制水平柱状图
        colors = ['red' if x < 0 else 'green' for x in df_sorted['平均收益率(%)']]
        bars = ax.barh(range(len(df_sorted)), df_sorted['平均收益率(%)'], color=colors, alpha=0.7)
        
        # 设置y轴标签
        ax.set_yticks(range(len(df_sorted)))
        ax.set_yticklabels(df_sorted['策略显示名'], fontsize=12)
        
        ax.set_xlabel('平均收益率 (%)', fontsize=14, fontweight='bold')
        ax.set_title('各策略平均收益率对比', fontsize=16, fontweight='bold', pad=20)
        ax.axvline(0, color='black', linestyle='-', linewidth=1)
        ax.grid(True, alpha=0.3, axis='x')
        
        # 添加数值标签
        for i, (bar, value) in enumerate(zip(bars, df_sorted['平均收益率(%)'])):
            ax.text(value, i, f' {value:.2f}%', va='center', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, '01_策略收益率对比.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_winrate_comparison(self, output_dir: str):
        """绘制策略胜率对比柱状图"""
        fig, ax = plt.subplots(figsize=(24, 8))
        
        # 按胜率排序
        df_sorted = self.comparison_df.sort_values('胜率(%)', ascending=True)
        
        # 绘制水平柱状图
        colors = ['orange' if x < 50 else 'blue' for x in df_sorted['胜率(%)']]
        bars = ax.barh(range(len(df_sorted)), df_sorted['胜率(%)'], color=colors, alpha=0.7)
        
        # 设置y轴标签
        ax.set_yticks(range(len(df_sorted)))
        ax.set_yticklabels(df_sorted['策略显示名'], fontsize=12)
        
        ax.set_xlabel('胜率 (%)', fontsize=14, fontweight='bold')
        ax.set_title('各策略胜率对比', fontsize=16, fontweight='bold', pad=20)
        ax.axvline(50, color='red', linestyle='--', linewidth=2, label='50%基准线')
        ax.grid(True, alpha=0.3, axis='x')
        ax.legend(fontsize=12)
        
        # 添加数值标签
        for i, (bar, value) in enumerate(zip(bars, df_sorted['胜率(%)'])):
            ax.text(value, i, f' {value:.2f}%', va='center', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, '02_策略胜率对比.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_risk_return_ratio(self, output_dir: str):
        """绘制风险收益比对比"""
        fig, ax = plt.subplots(figsize=(24, 8))
        
        # 计算风险收益比
        self.comparison_df['风险收益比'] = self.comparison_df['平均收益率(%)'] / self.comparison_df['收益率标准差(%)']
        df_sorted = self.comparison_df.sort_values('风险收益比', ascending=True)
        
        # 绘制水平柱状图
        colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(df_sorted)))
        bars = ax.barh(range(len(df_sorted)), df_sorted['风险收益比'], color=colors, alpha=0.8)
        
        # 设置y轴标签
        ax.set_yticks(range(len(df_sorted)))
        ax.set_yticklabels(df_sorted['策略显示名'], fontsize=12)
        
        ax.set_xlabel('风险收益比 (收益率/标准差)', fontsize=14, fontweight='bold')
        ax.set_title('各策略风险收益比对比（越高越好）', fontsize=16, fontweight='bold', pad=20)
        ax.axvline(0, color='black', linestyle='-', linewidth=1)
        ax.grid(True, alpha=0.3, axis='x')
        
        # 添加数值标签
        for i, (bar, value) in enumerate(zip(bars, df_sorted['风险收益比'])):
            ax.text(value, i, f' {value:.2f}', va='center', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, '03_风险收益比对比.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_radar_chart(self, output_dir: str):
        """绘制综合雷达图"""
        fig, ax = plt.subplots(figsize=(20, 20), subplot_kw=dict(projection='polar'))
        
        # 选择指标并归一化（0-100分制）
        metrics = ['平均收益率(%)', '胜率(%)', '风险收益比']
        
        # 归一化函数
        def normalize(series):
            if series.max() == series.min():
                return pd.Series([50] * len(series))
            return ((series - series.min()) / (series.max() - series.min())) * 100
        
        # 归一化数据
        normalized_data = pd.DataFrame()
        normalized_data['收益率得分'] = normalize(self.comparison_df['平均收益率(%)'])
        normalized_data['胜率得分'] = self.comparison_df['胜率(%)']  # 已经是百分比
        normalized_data['风险收益比得分'] = normalize(self.comparison_df['风险收益比'])
        normalized_data['策略'] = self.comparison_df['策略显示名'].values
        
        # 设置角度
        categories = ['收益率', '胜率', '风险收益比']
        N = len(categories)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]
        
        # 绘制每个策略
        colors = plt.cm.tab10(np.linspace(0, 1, len(normalized_data)))
        
        for idx, row in normalized_data.iterrows():
            values = [row['收益率得分'], row['胜率得分'], row['风险收益比得分']]
            values += values[:1]
            
            ax.plot(angles, values, 'o-', linewidth=2, label=row['策略'], color=colors[idx])
            ax.fill(angles, values, alpha=0.15, color=colors[idx])
        
        # 设置标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=14, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.set_yticks([20, 40, 60, 80, 100])
        ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=10)
        ax.grid(True)
        
        ax.set_title('策略综合表现雷达图', fontsize=18, fontweight='bold', pad=30)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=12)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, '04_策略综合雷达图.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_return_vs_std(self, output_dir: str):
        """绘制收益率vs标准差散点图"""
        fig, ax = plt.subplots(figsize=(24, 12))
        
        # 绘制散点图
        scatter = ax.scatter(
            self.comparison_df['收益率标准差(%)'],
            self.comparison_df['平均收益率(%)'],
            s=self.comparison_df['胜率(%)'] * 10,  # 气泡大小表示胜率
            c=self.comparison_df['平均投入(元)'],
            cmap='viridis',
            alpha=0.6,
            edgecolors='black',
            linewidth=2
        )
        
        # 添加策略名称标签
        for idx, row in self.comparison_df.iterrows():
            ax.annotate(
                row['策略显示名'],
                (row['收益率标准差(%)'], row['平均收益率(%)']),
                fontsize=12,
                fontweight='bold',
                xytext=(10, 10),
                textcoords='offset points',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.5),
                arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0')
            )
        
        ax.set_xlabel('收益率标准差 (%) - 风险', fontsize=14, fontweight='bold')
        ax.set_ylabel('平均收益率 (%) - 收益', fontsize=14, fontweight='bold')
        ax.set_title('策略风险-收益分析图\n（气泡大小=胜率，颜色=平均投入）', fontsize=16, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)
        
        # 添加参考线
        ax.axhline(0, color='red', linestyle='--', linewidth=1, alpha=0.5)
        
        # 添加颜色条
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('平均投入 (元)', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, '05_风险收益散点图.png'), dpi=150, bbox_inches='tight')
        plt.close()

