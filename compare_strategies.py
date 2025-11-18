"""
策略对比脚本
同时运行多个策略并生成对比报告
"""
from batch_backtest import BatchBacktest, parse_fund_codes
from strategies import list_strategies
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
    
    # 生成对比报告
    if len(all_strategy_results) > 0:
        generate_comparison_report(all_strategy_results, output_dir)
    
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
            '平均收益率(%)': detail_results['return_rate'].mean(),
            '收益率中位数(%)': detail_results['return_rate'].median(),
            '收益率标准差(%)': detail_results['return_rate'].std(),
            '最高收益率(%)': detail_results['return_rate'].max(),
            '最低收益率(%)': detail_results['return_rate'].min(),
            '胜率(%)': (detail_results['return_rate'] > 0).sum() / len(detail_results) * 100,
            '平均投入(元)': detail_results['total_invested'].mean(),
            '平均总收益(元)': detail_results['total_profit'].mean(),
            '平均买入次数': detail_results['buy_count'].mean(),
            '平均卖出次数': detail_results['sell_count'].mean(),
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    comparison_df = comparison_df.sort_values('平均收益率(%)', ascending=False)
    
    # 保存对比表格
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    comparison_file = os.path.join(output_dir, f"策略对比_{timestamp}.csv")
    comparison_df.to_csv(comparison_file, index=False, encoding='utf-8-sig')
    print(f"\n[成功] 策略对比表格已保存到: {comparison_file}")
    
    # 生成文本报告
    report_lines = []
    report_lines.append("=" * 80)
    report_lines.append("策略对比分析报告")
    report_lines.append("=" * 80)
    report_lines.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"对比策略数: {len(comparison_data)}")
    
    report_lines.append("\n\n" + "=" * 80)
    report_lines.append("一、策略整体表现对比")
    report_lines.append("=" * 80)
    
    # 按收益率排名
    report_lines.append(f"\n{'排名':<6}{'策略':<20}{'平均收益率':<12}{'胜率':<10}{'标准差':<10}")
    report_lines.append("-" * 80)
    
    for i, row in comparison_df.iterrows():
        rank = comparison_df.index.tolist().index(i) + 1
        report_lines.append(
            f"{rank:<6}{row['策略显示名']:<20}{row['平均收益率(%)']:>10.2f}%  "
            f"{row['胜率(%)']:>8.2f}%  {row['收益率标准差(%)']:>8.2f}%"
        )
    
    report_lines.append("\n\n" + "=" * 80)
    report_lines.append("二、详细指标对比")
    report_lines.append("=" * 80)
    
    for i, row in comparison_df.iterrows():
        report_lines.append(f"\n【策略: {row['策略显示名']}】")
        report_lines.append(f"  平均收益率: {row['平均收益率(%)']:.2f}%")
        report_lines.append(f"  收益率中位数: {row['收益率中位数(%)']:.2f}%")
        report_lines.append(f"  最高/最低收益率: {row['最高收益率(%)']:.2f}% / {row['最低收益率(%)']:.2f}%")
        report_lines.append(f"  收益率标准差: {row['收益率标准差(%)']:.2f}%")
        report_lines.append(f"  胜率: {row['胜率(%)']:.2f}%")
        report_lines.append(f"  平均投入: {row['平均投入(元)']:,.2f} 元")
        report_lines.append(f"  平均总收益: {row['平均总收益(元)']:,.2f} 元")
        report_lines.append(f"  平均买入次数: {row['平均买入次数']:.2f}")
        report_lines.append(f"  平均卖出次数: {row['平均卖出次数']:.2f}")
    
    report_lines.append("\n\n" + "=" * 80)
    report_lines.append("三、策略选择建议")
    report_lines.append("=" * 80)
    
    best_return = comparison_df.iloc[0]
    report_lines.append(f"\n✓ 最高收益率策略: {best_return['策略显示名']}")
    report_lines.append(f"  平均收益率: {best_return['平均收益率(%)']:.2f}%")
    report_lines.append(f"  胜率: {best_return['胜率(%)']:.2f}%")
    
    best_winrate = comparison_df.nlargest(1, '胜率(%)').iloc[0]
    if best_winrate['策略名称'] != best_return['策略名称']:
        report_lines.append(f"\n✓ 最高胜率策略: {best_winrate['策略显示名']}")
        report_lines.append(f"  胜率: {best_winrate['胜率(%)']:.2f}%")
        report_lines.append(f"  平均收益率: {best_winrate['平均收益率(%)']:.2f}%")
    
    # 计算风险收益比
    comparison_df['风险收益比'] = comparison_df['平均收益率(%)'] / comparison_df['收益率标准差(%)']
    best_ratio = comparison_df.nlargest(1, '风险收益比').iloc[0]
    
    report_lines.append(f"\n✓ 最佳风险收益比策略: {best_ratio['策略显示名']}")
    report_lines.append(f"  风险收益比: {best_ratio['风险收益比']:.2f}")
    report_lines.append(f"  平均收益率: {best_ratio['平均收益率(%)']:.2f}%")
    report_lines.append(f"  收益率标准差: {best_ratio['收益率标准差(%)']:.2f}%")
    
    report_lines.append("\n\n" + "=" * 80)
    report_lines.append("四、结论")
    report_lines.append("=" * 80)
    
    if best_return['平均收益率(%)'] > 5 and best_return['胜率(%)'] > 60:
        report_lines.append(f"\n✓ 推荐使用 {best_return['策略显示名']} 策略")
        report_lines.append(f"  该策略表现优秀，具有较高的收益率和胜率")
    else:
        report_lines.append(f"\n! 所有策略表现一般，建议：")
        report_lines.append(f"  1. 调整策略参数")
        report_lines.append(f"  2. 选择其他基金")
        report_lines.append(f"  3. 考虑市场环境")
    
    # 保存文本报告
    report_file = os.path.join(output_dir, f"策略对比报告_{timestamp}.txt")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"[成功] 策略对比报告已保存到: {report_file}")
    
    # 打印核心结论到控制台
    print("\n" + "=" * 80)
    print("策略对比核心结论")
    print("=" * 80)
    print(f"最高收益率策略: {best_return['策略显示名']} - {best_return['平均收益率(%)']:.2f}%")
    print(f"最高胜率策略: {best_winrate['策略显示名']} - {best_winrate['胜率(%)']:.2f}%")
    print(f"最佳风险收益比: {best_ratio['策略显示名']} - {best_ratio['风险收益比']:.2f}")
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
        num_periods=20,  # 每个策略回测20次
        period_days=60,  # 每次回测60天
        num_threads=3,   # 3个并发线程
        output_dir="strategy_comparison"
    )
    
    print("\n" + "=" * 80)
    print("策略对比完成！")
    print("所有结果已保存到 strategy_comparison 目录")
    print("=" * 80)


if __name__ == "__main__":
    main()

