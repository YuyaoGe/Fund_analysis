"""
批量基金策略回测
对多个基金执行策略回测并生成汇总报告
"""
from strategy_backtest import StrategyBacktest
from report_generator import ReportGenerator
import pandas as pd
import os
from datetime import datetime
import threading
from queue import Queue
import time


class BatchBacktest:
    """批量回测类"""
    
    def __init__(self, num_threads=3):
        """
        初始化
        
        参数:
            num_threads: 并发线程数
        """
        self.num_threads = num_threads
        self.success_count = 0
        self.fail_count = 0
        self.failed_funds = []
        self.lock = threading.Lock()
        self.stop_flag = threading.Event()
        self.all_results = []
    
    def _worker(self, task_queue, num_periods, period_days, strategy_name, total_count):
        """
        工作线程
        
        参数:
            task_queue: 任务队列
            num_periods: 每个基金回测次数
            period_days: 每次回测天数
            strategy_name: 策略名称
            total_count: 总任务数
        """
        while not self.stop_flag.is_set():
            try:
                fund_code = task_queue.get(timeout=1)
                
                if self.stop_flag.is_set():
                    task_queue.task_done()
                    break
                
                with self.lock:
                    current = self.success_count + self.fail_count + 1
                
                print(f"\n{'='*80}")
                print(f"[{current}/{total_count}] 正在回测基金 {fund_code}...")
                print(f"{'='*80}")
                
                try:
                    # 创建回测实例（使用指定策略）
                    backtest = StrategyBacktest(fund_code, strategy_name=strategy_name)
                    
                    # 执行回测
                    results = backtest.run_multiple_backtests(
                        num_periods=num_periods,
                        period_days=period_days
                    )
                    
                    if results is not None and len(results) > 0:
                        # 添加基金代码和名称
                        results['fund_code'] = fund_code
                        results['fund_name'] = backtest.fund_name
                        
                        # 保存到总结果
                        with self.lock:
                            self.all_results.append(results)
                            self.success_count += 1
                        
                        print(f"\n[成功] {fund_code} ({backtest.fund_name}) 回测完成")
                    else:
                        raise Exception("回测结果为空")
                
                except Exception as e:
                    with self.lock:
                        self.fail_count += 1
                        self.failed_funds.append(fund_code)
                    print(f"\n[失败] {fund_code} 回测失败: {e}")
                
                task_queue.task_done()
                
            except:
                break
    
    def run_batch_backtest(self, fund_codes, num_periods=20, period_days=60, 
                          strategy_name='basic', output_dir="backtest_results"):
        """
        批量执行回测
        
        参数:
            fund_codes: 基金代码列表
            num_periods: 每个基金回测次数
            period_days: 每次回测天数
            strategy_name: 策略名称（basic/aggressive/conservative/pyramid/stop_loss）
            output_dir: 输出目录
        
        返回:
            DataFrame: 汇总结果
        """
        # 导入策略模块以显示策略信息
        from strategies import get_strategy
        strategy = get_strategy(strategy_name)
        
        # 去重
        fund_codes = list(set(fund_codes))
        total_count = len(fund_codes)
        
        print("=" * 80)
        print(f"批量策略回测（多线程模式）")
        print(f"基金数量: {total_count}")
        print(f"每个基金回测次数: {num_periods}")
        print(f"每次回测天数: {period_days}")
        print(f"使用策略: {strategy.name} - {strategy.description}")
        print(f"并发线程数: {self.num_threads}")
        print(f"输出目录: {output_dir}")
        print("=" * 80)
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建任务队列
        task_queue = Queue()
        for fund_code in fund_codes:
            task_queue.put(fund_code)
        
        # 创建并启动工作线程
        threads = []
        for i in range(self.num_threads):
            thread = threading.Thread(
                target=self._worker,
                args=(task_queue, num_periods, period_days, strategy_name, total_count),
                daemon=True
            )
            thread.start()
            threads.append(thread)
        
        try:
            # 等待所有任务完成
            while not task_queue.empty():
                if self.stop_flag.is_set():
                    break
                time.sleep(0.5)
            
            task_queue.join()
            
            # 等待所有线程结束
            for thread in threads:
                thread.join(timeout=1)
        
        except KeyboardInterrupt:
            print("\n\n[中断] 用户中断操作，正在停止所有线程...")
            self.stop_flag.set()
            
            while not task_queue.empty():
                try:
                    task_queue.get_nowait()
                    task_queue.task_done()
                except:
                    break
            
            for thread in threads:
                thread.join(timeout=1)
            
            print("所有线程已停止")
        
        # 合并所有结果
        if len(self.all_results) > 0:
            all_results_df = pd.concat(self.all_results, ignore_index=True)
            
            # 保存详细结果（文件名包含策略名）
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            detail_file = os.path.join(output_dir, f"详细回测结果_{strategy_name}_{timestamp}.csv")
            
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
            all_results_df_cn = all_results_df.rename(columns=column_mapping)
            
            # 按总收益排序（从高到低）
            all_results_df_cn = all_results_df_cn.sort_values('总收益(元)', ascending=False)
            
            # 格式化所有数字列，保留两位小数
            numeric_columns = ['累计投入(元)', '已实现收益(元)', '浮动盈亏(元)', '总收益(元)', 
                             '最终价值(元)', '收益率(%)', '最终持仓份额', '平均成本', '最终价格']
            for col in numeric_columns:
                if col in all_results_df_cn.columns:
                    all_results_df_cn[col] = all_results_df_cn[col].round(2)
            
            all_results_df_cn.to_csv(detail_file, index=False, encoding='utf-8-sig', float_format='%.2f')
            print(f"\n[成功] 详细回测结果已保存到: {detail_file}（按总收益排序）")
            
            # 生成汇总报告
            summary = self._generate_summary(all_results_df)
            summary_file = os.path.join(output_dir, f"回测汇总_{strategy_name}_{timestamp}.csv")
            
            # 格式化所有数字列，保留两位小数
            numeric_cols = summary.select_dtypes(include=['float64', 'float32']).columns
            for col in numeric_cols:
                summary[col] = summary[col].round(2)
            
            summary.to_csv(summary_file, index=False, encoding='utf-8-sig', float_format='%.2f')
            print(f"[成功] 回测汇总已保存到: {summary_file}")
            
            # 打印汇总统计
            self._print_summary(summary)
            
            return all_results_df, summary
        else:
            print("\n[警告] 没有成功的回测结果")
            return None, None
    
    def _generate_summary(self, all_results: pd.DataFrame) -> pd.DataFrame:
        """
        生成汇总报告
        
        参数:
            all_results: 所有回测结果
        
        返回:
            DataFrame: 汇总报告
        """
        summary_data = []
        
        for fund_code in all_results['fund_code'].unique():
            fund_results = all_results[all_results['fund_code'] == fund_code]
            fund_name = fund_results['fund_name'].iloc[0]
            
            summary_data.append({
                '基金代码': fund_code,
                '基金名称': fund_name,
                '回测次数': len(fund_results),
                
                # 投入统计
                '平均投入(元)': fund_results['total_invested'].mean(),
                '最大投入(元)': fund_results['total_invested'].max(),
                '最小投入(元)': fund_results['total_invested'].min(),
                
                # 收益率统计
                '平均收益率(%)': fund_results['return_rate'].mean(),
                '最高收益率(%)': fund_results['return_rate'].max(),
                '最低收益率(%)': fund_results['return_rate'].min(),
                '收益率标准差(%)': fund_results['return_rate'].std(),
                '收益率中位数(%)': fund_results['return_rate'].median(),
                '胜率(%)': (fund_results['return_rate'] > 0).sum() / len(fund_results) * 100,
                
                '平均总收益(元)': fund_results['total_profit'].mean(),
                '最高总收益(元)': fund_results['total_profit'].max(),
                '最低总收益(元)': fund_results['total_profit'].min(),
                
                '平均已实现收益(元)': fund_results['realized_profit'].mean(),
                '最高已实现收益(元)': fund_results['realized_profit'].max(),
                '最低已实现收益(元)': fund_results['realized_profit'].min(),
                
                '平均浮动盈亏(元)': fund_results['floating_profit'].mean(),
                '最高浮动盈亏(元)': fund_results['floating_profit'].max(),
                '最低浮动盈亏(元)': fund_results['floating_profit'].min(),
                
                '平均买入次数': fund_results['buy_count'].mean(),
                '最多买入次数': fund_results['buy_count'].max(),
                '最少买入次数': fund_results['buy_count'].min(),
                '平均卖出次数': fund_results['sell_count'].mean(),
                '最多卖出次数': fund_results['sell_count'].max(),
                '最少卖出次数': fund_results['sell_count'].min(),
            })
        
        summary_df = pd.DataFrame(summary_data)
        
        # 按平均收益率排序
        summary_df = summary_df.sort_values('平均总收益(元)', ascending=False)
        
        return summary_df
    
    def _print_summary(self, summary: pd.DataFrame):
        """
        打印汇总信息
        
        参数:
            summary: 汇总DataFrame
        """
        print("\n" + "=" * 80)
        print("批量回测汇总统计")
        print("=" * 80)
        print(f"成功回测基金数: {len(summary)}")
        print(f"失败基金数: {self.fail_count}")
        
        if len(summary) > 0:
            print(f"\n整体统计:")
            print(f"  平均收益率: {summary['平均收益率(%)'].mean():.2f}%")
            print(f"  收益率中位数: {summary['收益率中位数(%)'].mean():.2f}%")
            print(f"  全局最高收益率: {summary['最高收益率(%)'].max():.2f}%")
            print(f"  全局最低收益率: {summary['最低收益率(%)'].min():.2f}%")
            print(f"  平均胜率: {summary['胜率(%)'].mean():.2f}%")
            
            print(f"\n最佳基金:")
            best = summary.iloc[0]
            print(f"  {best['基金代码']} ({best['基金名称']})")
            print(f"    平均收益率: {best['平均收益率(%)']:.2f}%")
            print(f"    收益率范围: {best['最低收益率(%)']:.2f}% ~ {best['最高收益率(%)']:.2f}%")
            print(f"    胜率: {best['胜率(%)']:.2f}%")
            
            # 显示前5名
            print(f"\n收益率排名前5:")
            print("-" * 100)
            print(f"  {'基金代码':<8s} {'基金名称':<30s} {'平均收益率':<10s} {'收益率范围':<25s} {'胜率':<8s}")
            print("-" * 100)
            for i, row in summary.head(5).iterrows():
                print(f"  {row['基金代码']:<8s} {row['基金名称']:<30s} {row['平均收益率(%)']:>8.2f}%  "
                      f"{row['最低收益率(%)']:>6.2f}% ~ {row['最高收益率(%)']:>6.2f}%  {row['胜率(%)']:>6.2f}%")
        
        if self.failed_funds:
            print(f"\n失败的基金代码:")
            for code in self.failed_funds:
                print(f"  - {code}")
        
        print("=" * 80)


def parse_fund_codes(codes_str):
    """
    解析基金代码字符串
    
    参数:
        codes_str: 基金代码字符串，用。或,分隔
    
    返回:
        List: 基金代码列表
    """
    codes_str = codes_str.replace('。', ',').replace('，', ',')
    codes = [code.strip() for code in codes_str.split(',') if code.strip()]
    return codes


def main():
    """主函数"""
    # 显示所有可用策略
    from strategies import print_strategies
    print_strategies()
    
    # 选择策略（可以在这里修改）
    strategy_name = 'basic'  # 可选: basic/aggressive/conservative/pyramid/stop_loss
    
    # 基金代码列表
    fund_codes_str = """
    013841,007301,012553,009239,002112,018957,017103,007531,014320,015642,
    018123,022243,018113,016550,012414,022452,015311
    """
    
    # 解析基金代码
    fund_codes = parse_fund_codes(fund_codes_str)
    
    print(f"\n解析到 {len(fund_codes)} 个基金代码:")
    print(fund_codes)
    print()
    
    # 创建批量回测器
    batch_backtest = BatchBacktest(num_threads=3)
    
    # 执行批量回测
    try:
        all_results, summary = batch_backtest.run_batch_backtest(
            fund_codes=fund_codes,
            num_periods=20,  # 每个基金回测20次
            period_days=60,  # 每次回测60天
            strategy_name=strategy_name,  # 使用指定策略
            output_dir="backtest_results"
        )
    except KeyboardInterrupt:
        print("\n程序已被用户中断")
        return
    
    print("\n" + "=" * 80)
    print("批量回测完成！")
    print("结果已保存到 backtest_results 目录")
    print("=" * 80)
    
    # 自动生成分析报告
    if all_results is not None and summary is not None:
        print("\n" + "=" * 80)
        print("正在生成分析报告...")
        print("=" * 80)
        
        try:
            # 创建报告生成器
            report_generator = ReportGenerator(all_results, summary)
            
            # 生成完整报告
            report_file = report_generator.generate_full_report(output_dir="backtest_results")
            
            print("\n" + "=" * 80)
            print("分析报告生成完成！")
            print(f"报告文件: {report_file}")
            print("=" * 80)
        except Exception as e:
            print(f"\n[错误] 生成分析报告失败: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()

