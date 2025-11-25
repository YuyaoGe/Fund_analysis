"""
回测结果分析报告生成器
对批量回测结果进行深入分析并生成报告
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from datetime import datetime
import os
from typing import Tuple


def setup_chinese_font():
    """设置中文字体"""
    import platform
    
    if platform.system() == 'Windows':
        matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
    elif platform.system() == 'Darwin':
        matplotlib.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC']
    else:
        matplotlib.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei']
    
    matplotlib.rcParams['axes.unicode_minus'] = False


setup_chinese_font()


class ReportGenerator:
    """分析报告生成器"""
    
    def __init__(self, detail_results: pd.DataFrame, summary: pd.DataFrame):
        """
        初始化
        
        参数:
            detail_results: 详细回测结果
            summary: 汇总结果
        """
        self.detail_results = detail_results
        self.summary = summary
        self.report_lines = []
    
    def generate_full_report(self, output_dir="backtest_results"):
        """
        生成完整分析报告
        
        参数:
            output_dir: 输出目录
        
        返回:
            str: 报告文件路径
        """
        print("\n" + "=" * 80)
        print("开始生成分析报告...")
        print("=" * 80)
        
        self.report_lines.append("# 基金策略回测分析报告\n")
        self.report_lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.report_lines.append("---\n")
        
        # 1. 基本统计分析
        self._add_section("一、基本统计分析")
        self._analyze_basic_stats()
        
        # 2. 收益率分析
        self._add_section("二、收益率分析")
        self._analyze_returns()
        
        # 3. 风险分析
        self._add_section("三、风险分析")
        self._analyze_risks()
        
        # 4. 基金排名分析
        self._add_section("四、基金表现排名")
        self._analyze_rankings()
        
        # 5. 策略有效性分析
        self._add_section("五、策略有效性分析")
        self._analyze_strategy_effectiveness()
        
        # 6. 交易行为分析
        self._add_section("六、交易行为分析")
        self._analyze_trading_behavior()
        
        # 7. 结论与建议
        self._add_section("七、结论与建议")
        self._generate_conclusions()
        
        # 保存Markdown报告
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = os.path.join(output_dir, f"分析报告_{timestamp}.md")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.report_lines))
        
        print(f"\n[成功] 文本报告已保存到: {report_file}")
        
        # 生成可视化图表
        chart_dir = os.path.join(output_dir, f"分析图表_{timestamp}")
        os.makedirs(chart_dir, exist_ok=True)
        self._generate_charts(chart_dir)
        
        print(f"[成功] 图表已保存到: {chart_dir}")
        
        return report_file
    
    def _add_section(self, title: str):
        """添加章节标题（Markdown格式）"""
        self.report_lines.append(f"\n## {title}\n")
    
    def _add_line(self, text: str):
        """添加一行文本"""
        self.report_lines.append(text)
    
    def _analyze_basic_stats(self):
        """基本统计分析"""
        total_funds = len(self.summary)
        total_tests = len(self.detail_results)
        avg_tests_per_fund = total_tests / total_funds if total_funds > 0 else 0
        
        self._add_line(f"\n回测基金数量: {total_funds}")
        self._add_line(f"总回测次数: {total_tests}")
        self._add_line(f"平均每基金回测次数: {avg_tests_per_fund:.2f}")
        
        # 投入统计
        total_invested = self.detail_results['total_invested'].sum()
        avg_invested = self.detail_results['total_invested'].mean()
        
        self._add_line(f"\n总投入金额: {total_invested:,.2f} 元")
        self._add_line(f"平均单次投入: {avg_invested:,.2f} 元")
        
        # 收益统计
        total_profit = self.detail_results['total_profit'].sum()
        avg_profit = self.detail_results['total_profit'].mean()
        
        self._add_line(f"\n总收益: {total_profit:,.2f} 元")
        self._add_line(f"平均单次收益: {avg_profit:,.2f} 元")
        self._add_line(f"整体收益率: {(total_profit / total_invested * 100) if total_invested > 0 else 0:.2f}%")
    
    def _analyze_returns(self):
        """收益率分析"""
        returns = self.detail_results['return_rate']
        
        self._add_line(f"\n收益率统计:")
        self._add_line(f"  平均值: {returns.mean():.2f}%")
        self._add_line(f"  中位数: {returns.median():.2f}%")
        self._add_line(f"  最大值: {returns.max():.2f}%")
        self._add_line(f"  最小值: {returns.min():.2f}%")
        self._add_line(f"  标准差: {returns.std():.2f}%")
        
        # 分位数分析
        self._add_line(f"\n收益率分位数:")
        for q in [0.25, 0.5, 0.75, 0.9, 0.95]:
            value = returns.quantile(q)
            self._add_line(f"  {int(q*100)}%分位数: {value:.2f}%")
        
        # 收益率区间分布
        self._add_line(f"\n收益率区间分布:")
        bins = [float('-inf'), -10, -5, 0, 5, 10, 20, 50, float('inf')]
        labels = ['<-10%', '-10%~-5%', '-5%~0%', '0%~5%', '5%~10%', '10%~20%', '20%~50%', '>50%']
        
        for i, label in enumerate(labels):
            count = len(returns[(returns > bins[i]) & (returns <= bins[i+1])])
            pct = count / len(returns) * 100
            self._add_line(f"  {label:12s}: {count:4d} 次 ({pct:5.2f}%)")
        
        # 胜率分析
        win_rate = (returns > 0).sum() / len(returns) * 100
        self._add_line(f"\n整体胜率: {win_rate:.2f}%")
    
    def _analyze_risks(self):
        """风险分析"""
        returns = self.detail_results['return_rate']
        
        # 下行风险（负收益的标准差）
        negative_returns = returns[returns < 0]
        downside_risk = negative_returns.std() if len(negative_returns) > 0 else 0
        
        self._add_line(f"\n风险指标:")
        self._add_line(f"  收益率标准差: {returns.std():.2f}%")
        self._add_line(f"  下行风险: {downside_risk:.2f}%")
        
        # 夏普比率（假设无风险利率为2%）
        risk_free_rate = 2.0
        if returns.std() > 0:
            sharpe_ratio = (returns.mean() - risk_free_rate) / returns.std()
            self._add_line(f"  夏普比率: {sharpe_ratio:.2f}")
        
        # 最大回撤（基于单次回测）
        max_loss_rate = returns.min()
        self._add_line(f"  单次最大损失: {max_loss_rate:.2f}%")
        
        # 风险收益比
        if returns.std() > 0:
            risk_return_ratio = returns.mean() / returns.std()
            self._add_line(f"  风险收益比: {risk_return_ratio:.2f}")
    
    def _analyze_rankings(self):
        """基金排名分析"""
        # 按平均收益率排名
        self._add_line(f"\n【收益率排名 TOP 10】")
        self._add_line(f"{'排名':<6}{'基金代码':<10}{'基金名称':<30}{'平均收益率':<12}{'胜率':<10}")
        self._add_line("-" * 80)
        
        for i, row in self.summary.head(10).iterrows():
            rank = self.summary.index.tolist().index(i) + 1
            self._add_line(
                f"{rank:<6}{row['基金代码']:<10}{row['基金名称']:<30}"
                f"{row['平均收益率(%)']:>10.2f}%  {row['胜率(%)']:>8.2f}%"
            )
        
        # 按胜率排名
        self._add_line(f"\n【胜率排名 TOP 10】")
        top_win_rate = self.summary.nlargest(10, '胜率(%)')
        self._add_line(f"{'排名':<6}{'基金代码':<10}{'基金名称':<30}{'胜率':<12}{'平均收益率':<12}")
        self._add_line("-" * 80)
        
        for i, (idx, row) in enumerate(top_win_rate.iterrows(), 1):
            self._add_line(
                f"{i:<6}{row['基金代码']:<10}{row['基金名称']:<30}"
                f"{row['胜率(%)']:>10.2f}%  {row['平均收益率(%)']:>10.2f}%"
            )
        
        # 风险收益比排名（收益率/标准差）
        self._add_line(f"\n【风险收益比排名 TOP 10】")
        summary_with_ratio = self.summary.copy()
        summary_with_ratio['风险收益比'] = summary_with_ratio['平均收益率(%)'] / summary_with_ratio['收益率标准差(%)']
        top_ratio = summary_with_ratio.nlargest(10, '风险收益比')
        
        self._add_line(f"{'排名':<6}{'基金代码':<10}{'基金名称':<30}{'风险收益比':<12}")
        self._add_line("-" * 80)
        
        for i, (idx, row) in enumerate(top_ratio.iterrows(), 1):
            self._add_line(
                f"{i:<6}{row['基金代码']:<10}{row['基金名称']:<30}"
                f"{row['风险收益比']:>10.2f}"
            )
    
    def _analyze_strategy_effectiveness(self):
        """策略有效性分析"""
        # 按基金类型分析（如果能从名称推断）
        self._add_line(f"\n策略整体表现:")
        
        avg_return = self.detail_results['return_rate'].mean()
        win_rate = (self.detail_results['return_rate'] > 0).sum() / len(self.detail_results) * 100
        
        self._add_line(f"  平均收益率: {avg_return:.2f}%")
        self._add_line(f"  胜率: {win_rate:.2f}%")
        
        # 交易频率与收益的关系
        self._add_line(f"\n交易频率分析:")
        avg_buy = self.detail_results['buy_count'].mean()
        avg_sell = self.detail_results['sell_count'].mean()
        
        self._add_line(f"  平均买入次数: {avg_buy:.2f}")
        self._add_line(f"  平均卖出次数: {avg_sell:.2f}")
        
        # 按交易次数分组分析
        self.detail_results['buy_group'] = pd.cut(
            self.detail_results['buy_count'],
            bins=[0, 5, 10, 15, 100],
            labels=['1-5次', '6-10次', '11-15次', '>15次']
        )
        
        self._add_line(f"\n按买入次数分组的收益率:")
        for group in ['1-5次', '6-10次', '11-15次', '>15次']:
            group_data = self.detail_results[self.detail_results['buy_group'] == group]
            if len(group_data) > 0:
                avg_ret = group_data['return_rate'].mean()
                count = len(group_data)
                self._add_line(f"  {group}: {avg_ret:7.2f}% (样本数: {count})")
        
        # 已实现收益 vs 浮动盈亏
        avg_realized = self.detail_results['realized_profit'].mean()
        avg_floating = self.detail_results['floating_profit'].mean()
        
        self._add_line(f"\n收益构成:")
        self._add_line(f"  平均已实现收益: {avg_realized:,.2f} 元")
        self._add_line(f"  平均浮动盈亏: {avg_floating:,.2f} 元")
        
        if avg_realized + avg_floating != 0:
            realized_ratio = avg_realized / (avg_realized + avg_floating) * 100
            self._add_line(f"  已实现收益占比: {realized_ratio:.1f}%")
    
    def _analyze_trading_behavior(self):
        """交易行为分析"""
        # 买入卖出比例
        total_buys = self.detail_results['buy_count'].sum()
        total_sells = self.detail_results['sell_count'].sum()
        
        self._add_line(f"\n交易统计:")
        self._add_line(f"  总买入次数: {total_buys}")
        self._add_line(f"  总卖出次数: {total_sells}")
        self._add_line(f"  买卖比: {total_buys/total_sells:.2f}" if total_sells > 0 else "  买卖比: N/A")
        
        # 平均持仓份额分析
        avg_final_shares = self.detail_results['final_shares'].mean()
        avg_final_value = (self.detail_results['final_shares'] * self.detail_results['final_price']).mean()
        
        self._add_line(f"\n持仓分析:")
        self._add_line(f"  平均最终持仓份额: {avg_final_shares:.2f}")
        self._add_line(f"  平均最终持仓市值: {avg_final_value:,.2f} 元")
    
    def _generate_conclusions(self):
        """生成结论与建议"""
        avg_return = self.detail_results['return_rate'].mean()
        win_rate = (self.detail_results['return_rate'] > 0).sum() / len(self.detail_results) * 100
        
        self._add_line(f"\n核心结论:")
        
        # 1. 策略整体评价
        if avg_return > 5 and win_rate > 60:
            self._add_line(f"✓ 该策略表现优秀，平均收益率{avg_return:.2f}%，胜率{win_rate:.2f}%")
        elif avg_return > 0 and win_rate > 50:
            self._add_line(f"✓ 该策略表现良好，具有正期望值")
        else:
            self._add_line(f"✗ 该策略表现欠佳，需要优化")
        
        # 2. 最佳基金推荐
        best_fund = self.summary.iloc[0]
        self._add_line(f"\n✓ 表现最佳基金: {best_fund['基金代码']} ({best_fund['基金名称']})")
        self._add_line(f"  平均收益率: {best_fund['平均收益率(%)']:.2f}%")
        self._add_line(f"  胜率: {best_fund['胜率(%)']:.2f}%")
        
        # 3. 风险提示
        self._add_line(f"\n风险提示:")
        max_loss = self.detail_results['return_rate'].min()
        if max_loss < -10:
            self._add_line(f"✗ 单次最大损失达{max_loss:.2f}%，存在较大风险")
        
        loss_rate = (self.detail_results['return_rate'] < 0).sum() / len(self.detail_results) * 100
        if loss_rate > 30:
            self._add_line(f"✗ 亏损概率{loss_rate:.1f}%，需谨慎对待")
        
        # 4. 优化建议
        self._add_line(f"\n优化建议:")
        
        if self.detail_results['buy_count'].mean() > 15:
            self._add_line(f"- 考虑减少加仓频率，避免过度交易")
        
        if self.detail_results['sell_count'].mean() < 3:
            self._add_line(f"- 考虑降低止盈阈值，提高资金利用率")
        
        # 5. 适用场景
        self._add_line(f"\n适用场景:")
        if avg_return > 0:
            self._add_line(f"- 该策略适合震荡市场，通过低买高卖获取收益")
            self._add_line(f"- 建议在市场回调时使用，避免在单边上涨行情中错失机会")
    
    def _generate_charts(self, chart_dir: str):
        """生成可视化图表"""
        print("\n正在生成可视化图表...")
        
        # 1. 收益率分布直方图
        self._plot_return_distribution(chart_dir)
        
        # 2. 基金收益率对比图
        self._plot_fund_comparison(chart_dir)
        
        # 3. 胜率 vs 收益率散点图
        self._plot_winrate_vs_return(chart_dir)
        
        # 4. 交易次数分析
        self._plot_trading_analysis(chart_dir)
        
        print("图表生成完成！")
    
    def _plot_return_distribution(self, chart_dir: str):
        """绘制收益率分布图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(24, 6))
        
        # 直方图
        returns = self.detail_results['return_rate']
        ax1.hist(returns, bins=50, edgecolor='black', alpha=0.7)
        ax1.axvline(returns.mean(), color='red', linestyle='--', linewidth=2, label=f'平均值: {returns.mean():.2f}%')
        ax1.axvline(returns.median(), color='green', linestyle='--', linewidth=2, label=f'中位数: {returns.median():.2f}%')
        ax1.set_xlabel('收益率 (%)', fontsize=12)
        ax1.set_ylabel('频数', fontsize=12)
        ax1.set_title('收益率分布直方图', fontsize=14, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 箱线图
        ax2.boxplot([returns], labels=['收益率'])
        ax2.set_ylabel('收益率 (%)', fontsize=12)
        ax2.set_title('收益率箱线图', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(chart_dir, '01_收益率分布.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_fund_comparison(self, chart_dir: str):
        """绘制基金对比图"""
        fig, ax = plt.subplots(figsize=(24, 12))
        
        # 按收益率排序
        summary_sorted = self.summary.sort_values('平均收益率(%)', ascending=True)
        
        # 绘制水平柱状图
        colors = ['red' if x < 0 else 'green' for x in summary_sorted['平均收益率(%)']]
        bars = ax.barh(range(len(summary_sorted)), summary_sorted['平均收益率(%)'], color=colors, alpha=0.7)
        
        # 设置y轴标签（基金代码 + 名称）
        labels = [f"{code}\n{name[:15]}" for code, name in 
                 zip(summary_sorted['基金代码'], summary_sorted['基金名称'])]
        ax.set_yticks(range(len(summary_sorted)))
        ax.set_yticklabels(labels, fontsize=8)
        
        ax.set_xlabel('平均收益率 (%)', fontsize=12)
        ax.set_title('各基金平均收益率对比', fontsize=14, fontweight='bold')
        ax.axvline(0, color='black', linestyle='-', linewidth=0.8)
        ax.grid(True, alpha=0.3, axis='x')
        
        # 添加数值标签
        for i, (bar, value) in enumerate(zip(bars, summary_sorted['平均收益率(%)'])):
            ax.text(value, i, f' {value:.1f}%', va='center', fontsize=8)
        
        plt.tight_layout()
        plt.savefig(os.path.join(chart_dir, '02_基金收益率对比.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_winrate_vs_return(self, chart_dir: str):
        """绘制胜率 vs 收益率散点图"""
        fig, ax = plt.subplots(figsize=(24, 6))
        
        scatter = ax.scatter(
            self.summary['胜率(%)'],
            self.summary['平均收益率(%)'],
            s=self.summary['回测次数'] * 10,
            alpha=0.6,
            c=self.summary['平均收益率(%)'],
            cmap='RdYlGn'
        )
        
        # 添加基金代码标签
        for idx, row in self.summary.iterrows():
            ax.annotate(
                row['基金代码'],
                (row['胜率(%)'], row['平均收益率(%)']),
                fontsize=8,
                alpha=0.7
            )
        
        ax.set_xlabel('胜率 (%)', fontsize=12)
        ax.set_ylabel('平均收益率 (%)', fontsize=12)
        ax.set_title('胜率 vs 收益率散点图（气泡大小表示回测次数）', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 添加参考线
        ax.axhline(0, color='black', linestyle='--', linewidth=0.8)
        ax.axvline(50, color='black', linestyle='--', linewidth=0.8)
        
        plt.colorbar(scatter, ax=ax, label='平均收益率 (%)')
        plt.tight_layout()
        plt.savefig(os.path.join(chart_dir, '03_胜率vs收益率.png'), dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_trading_analysis(self, chart_dir: str):
        """绘制交易分析图"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(24, 12))
        
        # 1. 买入次数分布
        ax1.hist(self.detail_results['buy_count'], bins=20, edgecolor='black', alpha=0.7, color='blue')
        ax1.set_xlabel('买入次数', fontsize=12)
        ax1.set_ylabel('频数', fontsize=12)
        ax1.set_title('买入次数分布', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # 2. 卖出次数分布
        ax2.hist(self.detail_results['sell_count'], bins=20, edgecolor='black', alpha=0.7, color='orange')
        ax2.set_xlabel('卖出次数', fontsize=12)
        ax2.set_ylabel('频数', fontsize=12)
        ax2.set_title('卖出次数分布', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 3. 买入次数 vs 收益率
        ax3.scatter(self.detail_results['buy_count'], self.detail_results['return_rate'], alpha=0.5)
        ax3.set_xlabel('买入次数', fontsize=12)
        ax3.set_ylabel('收益率 (%)', fontsize=12)
        ax3.set_title('买入次数 vs 收益率', fontsize=14, fontweight='bold')
        ax3.axhline(0, color='red', linestyle='--', linewidth=0.8)
        ax3.grid(True, alpha=0.3)
        
        # 4. 已实现收益 vs 浮动盈亏
        ax4.scatter(self.detail_results['realized_profit'], self.detail_results['floating_profit'], alpha=0.5)
        ax4.set_xlabel('已实现收益 (元)', fontsize=12)
        ax4.set_ylabel('浮动盈亏 (元)', fontsize=12)
        ax4.set_title('已实现收益 vs 浮动盈亏', fontsize=14, fontweight='bold')
        ax4.axhline(0, color='red', linestyle='--', linewidth=0.8)
        ax4.axvline(0, color='red', linestyle='--', linewidth=0.8)
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(chart_dir, '04_交易行为分析.png'), dpi=150, bbox_inches='tight')
        plt.close()


def generate_analysis_report(detail_file: str, summary_file: str, output_dir="backtest_results"):
    """
    生成分析报告（外部调用接口）
    
    参数:
        detail_file: 详细结果文件路径
        summary_file: 汇总结果文件路径
        output_dir: 输出目录
    
    返回:
        str: 报告文件路径
    """
    # 读取数据
    detail_results = pd.read_csv(detail_file, encoding='utf-8-sig')
    summary = pd.read_csv(summary_file, encoding='utf-8-sig')
    
    # 生成报告
    generator = ReportGenerator(detail_results, summary)
    report_file = generator.generate_full_report(output_dir)
    
    return report_file

