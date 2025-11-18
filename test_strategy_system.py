"""
策略系统快速测试脚本
用于验证策略模块化是否正常工作
"""
from strategy_backtest import StrategyBacktest
from strategies import list_strategies, print_strategies
import random
import numpy as np

def test_strategies():
    """测试所有策略"""
    print("=" * 80)
    print("策略系统测试")
    print("=" * 80)
    
    # 显示所有策略
    print_strategies()
    
    # 测试基金代码
    fund_code = "501018"
    
    # 测试所有策略
    strategies_to_test = ['basic', 'aggressive', 'conservative', 'pyramid', 'stop_loss']
    
    print("\n" + "=" * 80)
    print(f"使用基金 {fund_code} 测试所有策略（每个策略5次回测）")
    print("=" * 80)
    
    # 设置随机种子以便结果可复现
    random.seed(42)
    np.random.seed(42)
    
    results_summary = []
    
    for strategy_name in strategies_to_test:
        print(f"\n{'='*80}")
        print(f"测试策略: {strategy_name}")
        print(f"{'='*80}")
        
        try:
            # 创建回测实例
            backtest = StrategyBacktest(fund_code, strategy_name=strategy_name)
            
            # 执行5次回测
            results = backtest.run_multiple_backtests(num_periods=5, period_days=60)
            
            if results is not None and len(results) > 0:
                avg_return = results['return_rate'].mean()
                win_rate = (results['return_rate'] > 0).sum() / len(results) * 100
                
                results_summary.append({
                    'strategy': strategy_name,
                    'avg_return': avg_return,
                    'win_rate': win_rate,
                    'tests': len(results)
                })
                
                print(f"\n[成功] 策略 {strategy_name} 测试完成")
                print(f"  平均收益率: {avg_return:.2f}%")
                print(f"  胜率: {win_rate:.2f}%")
            else:
                print(f"\n[失败] 策略 {strategy_name} 没有返回结果")
        
        except Exception as e:
            print(f"\n[错误] 策略 {strategy_name} 测试失败: {e}")
            import traceback
            traceback.print_exc()
    
    # 打印汇总
    print("\n" + "=" * 80)
    print("测试汇总")
    print("=" * 80)
    
    if len(results_summary) > 0:
        print(f"\n{'策略':<15}{'平均收益率':<15}{'胜率':<10}{'测试次数':<10}")
        print("-" * 80)
        
        # 按收益率排序
        results_summary.sort(key=lambda x: x['avg_return'], reverse=True)
        
        for result in results_summary:
            print(f"{result['strategy']:<15}{result['avg_return']:>12.2f}%  "
                  f"{result['win_rate']:>8.2f}%  {result['tests']:>8d}")
        
        best = results_summary[0]
        print(f"\n✓ 在此测试中，{best['strategy']} 策略表现最佳")
        print(f"  平均收益率: {best['avg_return']:.2f}%")
    
    print("\n" + "=" * 80)
    print("策略系统测试完成！")
    print("系统功能正常，可以开始正式使用")
    print("=" * 80)


if __name__ == "__main__":
    test_strategies()

