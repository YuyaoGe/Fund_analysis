"""
策略对比脚本
同时运行多个策略并生成对比报告
"""
from batch_backtest import BatchBacktest, parse_fund_codes
from strategies import list_strategies
from strategy_comparison_visualizer import StrategyComparisonVisualizer
from fund_visualization import FundVisualizer
import pandas as pd
import os
from datetime import datetime


def compare_strategies(fund_codes, strategies_to_compare, num_periods=20, period_days=60, 
                      num_threads=3, output_dir="strategy_comparison"):
    """
    对比多个策略
    
    参数:
        fund_codes: 基金代码列表
        strategies_to_compare: 要对比的策略列表 ['basic', 'aggressive', ...]
        num_periods: 每个基金每个策略的回测次数
        period_days: 每次回测天数
        num_threads: 并发线程数
        output_dir: 输出目录
    
    返回:
        Dict: {strategy_name: (detail_results, summary)}
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print("\n" + "=" * 80)
    print("策略对比测试")
    print("=" * 80)
    print(f"基金数量: {len(fund_codes)}")
    print(f"对比策略: {', '.join(strategies_to_compare)}")
    print(f"每策略回测次数: {num_periods}")
    print(f"每次回测天数: {period_days}")
    print("=" * 80)
    
    all_strategy_results = {}
    
    for strategy_name in strategies_to_compare:
        print(f"\n\n{'='*80}")
        print(f"正在测试策略: {strategy_name}")
        print(f"{'='*80}")
        
        try:
            # 创建批量回测器
            batch_backtest = BatchBacktest(num_threads=num_threads)
            
            # 执行回测
            all_results, summary = batch_backtest.run_batch_backtest(
                fund_codes=fund_codes,
                num_periods=num_periods,
                period_days=period_days,
                strategy_name=strategy_name,
                output_dir=output_dir
            )
            
            if all_results is not None and summary is not None:
                all_strategy_results[strategy_name] = (all_results, summary)
        
        except Exception as e:
            print(f"\n[错误] 策略 {strategy_name} 测试失败: {e}")
            import traceback
            traceback.print_exc()
    
    # 生成对比报告和合并CSV
    if len(all_strategy_results) > 0:
        generate_comparison_report(all_strategy_results, output_dir)
        
        # 合并所有策略的详细结果和汇总到单个CSV
        save_merged_results(all_strategy_results, output_dir)
        
        # 生成基金K线图
        # generate_fund_charts(fund_codes, output_dir)
    
    return all_strategy_results


def generate_comparison_report(all_strategy_results, output_dir):
    """
    生成策略对比报告
    
    参数:
        all_strategy_results: {strategy_name: (detail_results, summary)}
        output_dir: 输出目录
    """
    print("\n" + "=" * 80)
    print("正在生成策略对比报告...")
    print("=" * 80)
    
    # 1. 汇总各策略的整体表现
    comparison_data = []
    
    for strategy_name, (detail_results, summary) in all_strategy_results.items():
        comparison_data.append({
            '策略名称': strategy_name,
            '策略显示名': detail_results['strategy_display'].iloc[0] if len(detail_results) > 0 else strategy_name,
            '测试基金数': len(summary),
            '总回测次数': len(detail_results),
            
            # 收益率统计
            '平均收益率(%)': detail_results['return_rate'].mean(),
            '收益率中位数(%)': detail_results['return_rate'].median(),
            '收益率标准差(%)': detail_results['return_rate'].std(),
            '最高收益率(%)': detail_results['return_rate'].max(),
            '最低收益率(%)': detail_results['return_rate'].min(),
            '胜率(%)': (detail_results['return_rate'] > 0).sum() / len(detail_results) * 100,
            
            # 投入统计
            '平均投入(元)': detail_results['total_invested'].mean(),
            '最大投入(元)': detail_results['total_invested'].max(),
            '最小投入(元)': detail_results['total_invested'].min(),
            
            # 总收益统计
            '平均总收益(元)': detail_results['total_profit'].mean(),
            '最高总收益(元)': detail_results['total_profit'].max(),
            '最低总收益(元)': detail_results['total_profit'].min(),
            
            # 交易次数统计
            '平均买入次数': detail_results['buy_count'].mean(),
            '最多买入次数': detail_results['buy_count'].max(),
            '最少买入次数': detail_results['buy_count'].min(),
            '平均卖出次数': detail_results['sell_count'].mean(),
            '最多卖出次数': detail_results['sell_count'].max(),
            '最少卖出次数': detail_results['sell_count'].min(),
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    comparison_df = comparison_df.sort_values('平均收益率(%)', ascending=False)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 生成Markdown报告
    report_lines = []
    report_lines.append("# 策略对比分析报告\n")
    report_lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    report_lines.append(f"**对比策略数**: {len(comparison_data)}\n")
    report_lines.append("---\n")
    
    # 一、策略对比数据表
    report_lines.append("## 一、策略对比数据表\n")
    
    # 使用Markdown表格
    report_lines.append("| 策略名称 | 测试基金数 | 回测次数 | 平均收益率 | 收益率中位数 | 收益率标准差 | 胜率 | 平均投入 | 平均总收益 | 平均买入次数 | 平均卖出次数 |")
    report_lines.append("|---------|----------|---------|-----------|------------|------------|------|---------|-----------|------------|------------|")
    
    for idx, row in comparison_df.iterrows():
        report_lines.append(
            f"| {row['策略显示名']} | {row['测试基金数']} | {row['总回测次数']} | "
            f"{row['平均收益率(%)']:.2f}% | {row['收益率中位数(%)']:.2f}% | {row['收益率标准差(%)']:.2f}% | "
            f"{row['胜率(%)']:.2f}% | {row['平均投入(元)']:,.2f}元 | {row['平均总收益(元)']:,.2f}元 | "
            f"{row['平均买入次数']:.2f}次 | {row['平均卖出次数']:.2f}次 |"
        )
    
    report_lines.append("\n---\n")
    report_lines.append("## 二、策略整体表现对比\n")
    
    # 按收益率排名（Markdown表格）
    report_lines.append("| 排名 | 策略 | 平均收益率 | 胜率 | 标准差 | 平均投入 |")
    report_lines.append("|-----|------|-----------|------|--------|---------|")
    
    for i, row in comparison_df.iterrows():
        rank = comparison_df.index.tolist().index(i) + 1
        report_lines.append(
            f"| {rank} | {row['策略显示名']} | {row['平均收益率(%)']:.2f}% | "
            f"{row['胜率(%)']:.2f}% | {row['收益率标准差(%)']:.2f}% | {row['平均投入(元)']:,.2f}元 |"
        )
    
    report_lines.append("\n---\n")
    report_lines.append("## 三、详细指标对比\n")
    
    for i, row in comparison_df.iterrows():
        report_lines.append(f"### 【{row['策略显示名']}】\n")
        report_lines.append(f"- **平均收益率**: {row['平均收益率(%)']:.2f}%")
        report_lines.append(f"- **收益率中位数**: {row['收益率中位数(%)']:.2f}%")
        report_lines.append(f"- **最高/最低收益率**: {row['最高收益率(%)']:.2f}% / {row['最低收益率(%)']:.2f}%")
        report_lines.append(f"- **收益率标准差**: {row['收益率标准差(%)']:.2f}%")
        report_lines.append(f"- **胜率**: {row['胜率(%)']:.2f}%")
        report_lines.append(f"- **平均投入**: {row['平均投入(元)']:,.2f} 元")
        report_lines.append(f"- **平均总收益**: {row['平均总收益(元)']:,.2f} 元")
        report_lines.append(f"- **平均买入次数**: {row['平均买入次数']:.2f}")
        report_lines.append(f"- **平均卖出次数**: {row['平均卖出次数']:.2f}\n")
    
    # 计算风险收益比和最佳策略
    comparison_df['风险收益比'] = comparison_df['平均收益率(%)'] / comparison_df['收益率标准差(%)']
    best_return = comparison_df.iloc[0]
    best_winrate = comparison_df.nlargest(1, '胜率(%)').iloc[0]
    best_ratio = comparison_df.nlargest(1, '风险收益比').iloc[0]
    
    report_lines.append("\n---\n")
    report_lines.append("## 四、策略选择建议\n")
    
    report_lines.append(f"### ✓ 最高收益率策略: **{best_return['策略显示名']}**\n")
    report_lines.append(f"- 平均收益率: {best_return['平均收益率(%)']:.2f}%")
    report_lines.append(f"- 胜率: {best_return['胜率(%)']:.2f}%\n")
    
    if best_winrate['策略名称'] != best_return['策略名称']:
        report_lines.append(f"### ✓ 最高胜率策略: **{best_winrate['策略显示名']}**\n")
        report_lines.append(f"- 胜率: {best_winrate['胜率(%)']:.2f}%")
        report_lines.append(f"- 平均收益率: {best_winrate['平均收益率(%)']:.2f}%\n")
    
    report_lines.append(f"### ✓ 最佳风险收益比策略: **{best_ratio['策略显示名']}**\n")
    report_lines.append(f"- 风险收益比: {best_ratio['风险收益比']:.2f}")
    report_lines.append(f"- 平均收益率: {best_ratio['平均收益率(%)']:.2f}%")
    report_lines.append(f"- 收益率标准差: {best_ratio['收益率标准差(%)']:.2f}%\n")
    
    report_lines.append("---\n")
    
    # 添加基金对比分析
    _generate_fund_comparison(all_strategy_results, report_lines)
    
    report_lines.append("\n---\n")
    report_lines.append("## 五、结论与建议\n")
    
    if best_return['平均收益率(%)'] > 5 and best_return['胜率(%)'] > 60:
        report_lines.append(f"### ✅ 推荐使用 **{best_return['策略显示名']}** 策略\n")
        report_lines.append(f"> 该策略表现优秀，具有较高的收益率和胜率\n")
    else:
        report_lines.append(f"### ⚠️ 所有策略表现一般，建议：\n")
        report_lines.append(f"1. 调整策略参数")
        report_lines.append(f"2. 选择其他基金")
        report_lines.append(f"3. 考虑市场环境\n")
    
    # 保存Markdown报告
    report_file = os.path.join(output_dir, f"策略对比报告_{timestamp}.md")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"\n[成功] 策略对比报告已保存到: {report_file}")
    
    # 生成可视化图表
    print("\n" + "=" * 80)
    print("正在生成策略对比可视化图表...")
    print("=" * 80)
    
    chart_dir = os.path.join(output_dir, f"策略对比图表_{timestamp}")
    try:
        visualizer = StrategyComparisonVisualizer(comparison_df)
        visualizer.generate_all_charts(chart_dir)
        print(f"[成功] 可视化图表已保存到: {chart_dir}")
    except Exception as e:
        print(f"[错误] 生成可视化图表失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 打印核心结论到控制台
    print("\n" + "=" * 80)
    print("策略对比核心结论")
    print("=" * 80)
    print(f"最高收益率策略: {best_return['策略显示名']} - {best_return['平均收益率(%)']:.2f}%")
    print(f"  平均累计投入: {best_return['平均投入(元)']:,.2f} 元")
    print(f"最高胜率策略: {best_winrate['策略显示名']} - {best_winrate['胜率(%)']:.2f}%")
    print(f"  平均累计投入: {best_winrate['平均投入(元)']:,.2f} 元")
    print(f"最佳风险收益比: {best_ratio['策略显示名']} - {best_ratio['风险收益比']:.2f}")
    print(f"  平均累计投入: {best_ratio['平均投入(元)']:,.2f} 元")
    print("=" * 80)


def _generate_fund_comparison(all_strategy_results, report_lines):
    """
    生成基金对比分析
    
    参数:
        all_strategy_results: {strategy_name: (detail_results, summary)}
        report_lines: 报告行列表
    """
    report_lines.append("## 四、基金表现对比分析\n")
    
    # 收集所有基金的数据
    fund_performance = {}
    
    for strategy_name, (detail_results, summary) in all_strategy_results.items():
        strategy_display = detail_results['strategy_display'].iloc[0] if len(detail_results) > 0 else strategy_name
        
        for idx, fund_row in summary.iterrows():
            fund_code = fund_row['基金代码']
            fund_name = fund_row['基金名称']
            
            if fund_code not in fund_performance:
                fund_performance[fund_code] = {
                    'name': fund_name,
                    'strategies': {}
                }
            
            fund_performance[fund_code]['strategies'][strategy_display] = {
                '平均收益率': fund_row['平均收益率(%)'],
                '胜率': fund_row['胜率(%)'],
                '平均总收益': fund_row['平均总收益(元)'],
                '平均投入': fund_row['平均投入(元)'],
                '收益率标准差': fund_row['收益率标准差(%)'],
                '最高收益率': fund_row['最高收益率(%)'],
                '最低收益率': fund_row['最低收益率(%)'],
            }
    
    # 计算每个基金的综合得分（平均收益率）
    fund_scores = []
    for fund_code, data in fund_performance.items():
        avg_return = sum([s['平均收益率'] for s in data['strategies'].values()]) / len(data['strategies'])
        fund_scores.append((fund_code, data['name'], avg_return, data))
    
    # 按综合得分排序
    fund_scores.sort(key=lambda x: x[2], reverse=True)
    
    # 生成基金排名
    report_lines.append("### 4.1 基金综合表现排名\n")
    report_lines.append("> 按所有策略的平均收益率排序\n")
    report_lines.append("| 排名 | 基金代码 | 基金名称 | 综合平均收益率 | 最佳策略 | 最佳策略收益率 |")
    report_lines.append("|-----|---------|---------|---------------|---------|---------------|")
    
    for rank, (fund_code, fund_name, avg_return, data) in enumerate(fund_scores[:20], 1):
        # 找出最佳策略
        best_strategy = max(data['strategies'].items(), key=lambda x: x[1]['平均收益率'])
        report_lines.append(
            f"| {rank} | {fund_code} | {fund_name} | {avg_return:.2f}% | "
            f"{best_strategy[0]} | {best_strategy[1]['平均收益率']:.2f}% |"
        )
    
    # 详细的基金对比分析（TOP 10）
    report_lines.append("\n### 4.2 TOP 10 基金详细分析\n")
    
    for rank, (fund_code, fund_name, avg_return, data) in enumerate(fund_scores[:10], 1):
        report_lines.append(f"#### {rank}. {fund_name} ({fund_code})\n")
        report_lines.append(f"**综合平均收益率**: {avg_return:.2f}%\n")
        
        # 各策略表现对比表
        report_lines.append("| 策略 | 平均收益率 | 胜率 | 平均总收益 | 收益率范围 |")
        report_lines.append("|------|-----------|------|-----------|-----------|")
        
        # 按收益率排序策略
        sorted_strategies = sorted(data['strategies'].items(), 
                                  key=lambda x: x[1]['平均收益率'], 
                                  reverse=True)
        
        for strategy_name, stats in sorted_strategies:
            report_lines.append(
                f"| {strategy_name} | {stats['平均收益率']:.2f}% | {stats['胜率']:.2f}% | "
                f"{stats['平均总收益']:,.2f}元 | {stats['最低收益率']:.2f}% ~ {stats['最高收益率']:.2f}% |"
            )
        
        # 策略推荐
        best_strat = sorted_strategies[0]
        worst_strat = sorted_strategies[-1]
        report_lines.append(f"\n**💡 策略建议**: 该基金最适合使用 **{best_strat[0]}** 策略（平均收益率 {best_strat[1]['平均收益率']:.2f}%），"
                          f"比表现最差的 {worst_strat[0]} 策略高出 {best_strat[1]['平均收益率'] - worst_strat[1]['平均收益率']:.2f}%\n")
    
    # 策略适配性分析
    report_lines.append("\n### 4.3 策略适配性分析\n")
    report_lines.append("> 不同策略在各基金上的表现差异\n")
    
    # 统计每个策略的表现
    strategy_stats = {}
    for fund_code, data in fund_performance.items():
        for strategy_name, stats in data['strategies'].items():
            if strategy_name not in strategy_stats:
                strategy_stats[strategy_name] = {
                    'returns': [],
                    'best_funds': [],
                    'worst_funds': []
                }
            strategy_stats[strategy_name]['returns'].append({
                'fund': f"{data['name']} ({fund_code})",
                'return': stats['平均收益率']
            })
    
    # 为每个策略找出最佳和最差的基金
    for strategy_name, stats in strategy_stats.items():
        sorted_returns = sorted(stats['returns'], key=lambda x: x['return'], reverse=True)
        strategy_stats[strategy_name]['best_funds'] = sorted_returns[:3]
        strategy_stats[strategy_name]['worst_funds'] = sorted_returns[-3:]
    
    for strategy_name, stats in strategy_stats.items():
        report_lines.append(f"#### {strategy_name}\n")
        
        report_lines.append(f"**表现最佳的3支基金**:")
        for i, item in enumerate(stats['best_funds'], 1):
            report_lines.append(f"- {i}. {item['fund']}: {item['return']:.2f}%")
        
        report_lines.append(f"\n**表现最差的3支基金**:")
        for i, item in enumerate(stats['worst_funds'], 1):
            report_lines.append(f"- {i}. {item['fund']}: {item['return']:.2f}%")
        report_lines.append("")


def save_merged_results(all_strategy_results, output_dir):
    """
    合并所有策略的结果并保存为统一的CSV文件
    
    参数:
        all_strategy_results: {strategy_name: (detail_results, summary)}
        output_dir: 输出目录
    """
    print("\n" + "=" * 80)
    print("正在合并所有策略的结果...")
    print("=" * 80)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 1. 合并所有详细回测结果
    all_details = []
    for strategy_name, (detail_results, summary) in all_strategy_results.items():
        all_details.append(detail_results)
    
    if len(all_details) > 0:
        merged_details = pd.concat(all_details, ignore_index=True)
        
        # 重命名列名为中文
        column_mapping = {
            'strategy_name': '策略代码',
            'strategy_display': '策略名称',
            'fund_code': '基金代码',
            'fund_name': '基金名称',
            'start_date': '开始日期',
            'end_date': '结束日期',
            'trading_days': '交易天数',
            'total_invested': '累计投入(元)',
            'realized_profit': '已实现收益(元)',
            'floating_profit': '浮动盈亏(元)',
            'total_profit': '总收益(元)',
            'final_value': '最终价值(元)',
            'return_rate': '收益率(%)',
            'buy_count': '买入次数',
            'sell_count': '卖出次数',
            'final_shares': '最终持仓份额',
            'avg_cost': '平均成本',
            'final_price': '最终价格'
        }
        merged_details_cn = merged_details.rename(columns=column_mapping)
        
        # 按总收益排序（从高到低）
        merged_details_cn = merged_details_cn.sort_values('总收益(元)', ascending=False)
        
        # 格式化所有数字列，保留两位小数
        numeric_columns = ['累计投入(元)', '已实现收益(元)', '浮动盈亏(元)', '总收益(元)', 
                         '最终价值(元)', '收益率(%)', '最终持仓份额', '平均成本', '最终价格']
        for col in numeric_columns:
            if col in merged_details_cn.columns:
                merged_details_cn[col] = merged_details_cn[col].round(2)
        
        detail_file = os.path.join(output_dir, f"详细回测结果_ALL_{timestamp}.csv")
        merged_details_cn.to_csv(detail_file, index=False, encoding='utf-8-sig', float_format='%.2f')
        print(f"\n[成功] 合并的详细回测结果已保存到: {detail_file}（按总收益排序）")
    
    # 2. 合并所有汇总结果
    all_summaries = []
    for strategy_name, (detail_results, summary) in all_strategy_results.items():
        # 添加策略列
        summary_copy = summary.copy()
        summary_copy['策略'] = detail_results['strategy_display'].iloc[0] if len(detail_results) > 0 else strategy_name
        all_summaries.append(summary_copy)
    
    if len(all_summaries) > 0:
        merged_summary = pd.concat(all_summaries, ignore_index=True)
        
        # 调整列顺序，将策略列放在最前面
        cols = merged_summary.columns.tolist()
        cols = ['策略'] + [col for col in cols if col != '策略']
        merged_summary = merged_summary[cols]
        
        # 按平均总收益排序（从高到低）
        merged_summary = merged_summary.sort_values('平均总收益(元)', ascending=False)
        
        # 格式化所有数字列，保留两位小数
        numeric_cols = merged_summary.select_dtypes(include=['float64', 'float32']).columns
        for col in numeric_cols:
            merged_summary[col] = merged_summary[col].round(2)
        
        summary_file = os.path.join(output_dir, f"回测汇总_ALL_{timestamp}.csv")
        merged_summary.to_csv(summary_file, index=False, encoding='utf-8-sig', float_format='%.2f')
        print(f"[成功] 合并的回测汇总已保存到: {summary_file}")
    
    print("=" * 80)


def generate_fund_charts(fund_codes, output_dir, num_threads=3):
    """
    生成基金K线图（多线程版本）
    
    参数:
        fund_codes: 基金代码列表
        output_dir: 输出目录
        num_threads: 并发线程数
    """
    import threading
    from queue import Queue
    import time
    
    print("\n" + "=" * 80)
    print(f"正在生成基金K线图（多线程模式，{num_threads}个线程）...")
    print("=" * 80)
    
    # 创建图表保存目录
    chart_dir = os.path.join(output_dir, "基金K线图")
    os.makedirs(chart_dir, exist_ok=True)
    
    # 统计变量（使用字典以便在闭包中修改）
    stats = {
        'success_count': 0,
        'fail_count': 0,
        'failed_funds': []
    }
    lock = threading.Lock()
    stop_flag = threading.Event()
    
    def worker(task_queue, total_count):
        """工作线程"""
        visualizer = FundVisualizer()
        
        while not stop_flag.is_set():
            try:
                fund_code = task_queue.get(timeout=1)
                
                if stop_flag.is_set():
                    task_queue.task_done()
                    break
                
                # 计算当前进度
                with lock:
                    current = stats['success_count'] + stats['fail_count'] + 1
                
                print(f"\n[{current}/{total_count}] 正在生成基金 {fund_code} 的K线图...")
                
                try:
                    # 获取基金名称
                    import xalpha as xa
                    try:
                        fund = xa.fundinfo(fund_code)
                        fund_name = getattr(fund, 'name', fund_code)
                    except:
                        fund_name = fund_code
                    
                    # 清理文件名
                    safe_name = fund_name.replace('/', '_').replace('\\', '_').replace(':', '_')
                    safe_name = safe_name.replace('*', '_').replace('?', '_').replace('"', '_')
                    safe_name = safe_name.replace('<', '_').replace('>', '_').replace('|', '_')
                    
                    filename = f"{fund_code}_{safe_name}.png"
                    save_path = os.path.join(chart_dir, filename)
                    
                    # 绘制K线图
                    visualizer.plot_kline(
                        fund_code=fund_code,
                        save_path=save_path,
                        prefer_daily=False,  # 使用净值数据
                        show_volume=False
                    )
                    
                    with lock:
                        stats['success_count'] += 1
                    print(f"[成功] {fund_code} ({fund_name}) K线图已生成")
                    
                except Exception as e:
                    with lock:
                        stats['fail_count'] += 1
                        stats['failed_funds'].append(fund_code)
                    print(f"[失败] {fund_code} 生成失败: {e}")
                
                task_queue.task_done()
                
            except:
                break
    
    # 去重
    fund_codes = list(set(fund_codes))
    total_count = len(fund_codes)
    
    # 创建任务队列
    task_queue = Queue()
    for fund_code in fund_codes:
        task_queue.put(fund_code)
    
    # 创建并启动工作线程
    threads = []
    for i in range(num_threads):
        thread = threading.Thread(
            target=worker,
            args=(task_queue, total_count),
            daemon=True
        )
        thread.start()
        threads.append(thread)
    
    try:
        # 等待所有任务完成
        while not task_queue.empty():
            if stop_flag.is_set():
                break
            time.sleep(0.5)
        
        task_queue.join()
        
        # 等待所有线程结束
        for thread in threads:
            thread.join(timeout=1)
    
    except KeyboardInterrupt:
        print("\n\n[中断] 用户中断操作，正在停止所有线程...")
        stop_flag.set()
        
        while not task_queue.empty():
            try:
                task_queue.get_nowait()
                task_queue.task_done()
            except:
                break
        
        for thread in threads:
            thread.join(timeout=1)
        
        print("所有线程已停止")
    
    print("\n" + "=" * 80)
    print(f"基金K线图生成完成！")
    print(f"成功: {stats['success_count']}/{total_count}, 失败: {stats['fail_count']}")
    if stats['failed_funds']:
        print(f"失败的基金: {', '.join(stats['failed_funds'])}")
    print(f"图表已保存到: {chart_dir}")
    print("=" * 80)


def main():
    """主函数"""
    # 基金代码列表
    fund_codes_str = """
    013841,007301,012553,009239,002112,018957,017103,007531,014320,015642,
    018123,022243,018113,016550,012414,022452,015311
    """
    
    fund_codes = parse_fund_codes(fund_codes_str)
    
    # 选择要对比的策略
    strategies_to_compare = [
        'basic',        # 基础策略
        'aggressive',   # 激进策略
        'conservative', # 保守策略
        'pyramid',      # 金字塔策略
        'stop_loss',    # 动态止损策略
    ]
    
    # 执行策略对比
    results = compare_strategies(
        fund_codes=fund_codes,
        strategies_to_compare=strategies_to_compare,
        num_periods=1000,  
        period_days=120,  
        num_threads=100,   
        output_dir="strategy_comparison"
    )
    
    print("\n" + "=" * 80)
    print("策略对比完成！")
    print("所有结果已保存到 strategy_comparison 目录")
    print("=" * 80)


if __name__ == "__main__":
    main()

