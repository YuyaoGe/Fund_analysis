"""
基金交易策略回测系统
支持动态加减仓策略的回测
"""
import xalpha as xa
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from typing import List, Dict, Tuple
from strategies import get_strategy, TradingStrategy


class Position:
    """持仓管理类"""
    
    def __init__(self):
        """初始化持仓"""
        self.shares = 0  # 持有份额
        self.total_cost = 0  # 当前持仓成本（会随卖出减少）
        self.total_invested = 0  # 累计总投入金额（只增不减）
        self.avg_cost = 0  # 平均成本
        self.transactions = []  # 交易记录
        self.realized_profit = 0  # 已实现收益
    
    def buy(self, price: float, amount: float, date: str):
        """
        买入操作
        
        参数:
            price: 买入价格（净值）
            amount: 买入金额
            date: 交易日期
        """
        shares = amount / price  # 计算份额
        self.shares += shares
        self.total_cost += amount
        self.total_invested += amount  # 累计总投入（只增不减）
        
        # 更新平均成本
        if self.shares > 0:
            self.avg_cost = self.total_cost / self.shares
        
        # 记录交易
        self.transactions.append({
            'date': date,
            'type': 'buy',
            'price': price,
            'amount': amount,
            'shares': shares,
            'total_shares': self.shares,
            'avg_cost': self.avg_cost
        })
    
    def sell(self, price: float, ratio: float, date: str):
        """
        卖出操作
        
        参数:
            price: 卖出价格（净值）
            ratio: 卖出比例（0-1之间）
            date: 交易日期
        """
        if self.shares <= 0:
            return
        
        # 计算卖出份额和金额
        sell_shares = self.shares * ratio
        sell_amount = sell_shares * price
        
        # 计算成本
        sell_cost = sell_shares * self.avg_cost
        
        # 计算已实现收益
        profit = sell_amount - sell_cost
        self.realized_profit += profit
        
        # 更新持仓
        self.shares -= sell_shares
        self.total_cost -= sell_cost
        
        # 记录交易
        self.transactions.append({
            'date': date,
            'type': 'sell',
            'price': price,
            'amount': sell_amount,
            'shares': sell_shares,
            'total_shares': self.shares,
            'avg_cost': self.avg_cost,
            'profit': profit
        })
    
    def get_floating_profit(self, current_price: float) -> float:
        """
        计算浮动盈亏
        
        参数:
            current_price: 当前价格
        
        返回:
            float: 浮动盈亏
        """
        if self.shares <= 0:
            return 0
        
        current_value = self.shares * current_price
        current_cost = self.shares * self.avg_cost
        return current_value - current_cost
    
    def get_total_profit(self, current_price: float) -> float:
        """
        计算总收益（已实现 + 浮动）
        
        参数:
            current_price: 当前价格
        
        返回:
            float: 总收益
        """
        return self.realized_profit + self.get_floating_profit(current_price)
    
    def get_total_value(self, current_price: float) -> float:
        """
        计算总资产（持仓市值 + 已实现收益）
        
        参数:
            current_price: 当前价格
        
        返回:
            float: 总资产
        """
        current_value = self.shares * current_price
        return current_value + self.realized_profit
    
    def get_return_rate(self, current_price: float) -> float:
        """
        计算收益率
        
        参数:
            current_price: 当前价格
        
        返回:
            float: 收益率（百分比）
        """
        if self.total_invested <= 0:
            return 0
        
        total_profit = self.get_total_profit(current_price)
        return (total_profit / self.total_invested) * 100


class StrategyBacktest:
    """策略回测类"""
    
    def __init__(self, fund_code: str, strategy_name: str = 'basic'):
        """
        初始化回测
        
        参数:
            fund_code: 基金代码
            strategy_name: 策略名称（basic/aggressive/conservative/pyramid/stop_loss）
        """
        self.fund_code = fund_code
        self.fund_data = None
        self.fund_name = fund_code
        self.strategy = get_strategy(strategy_name)
        self.strategy_name = strategy_name
        print(f"[策略] 使用策略: {self.strategy.name} - {self.strategy.description}")
    
    def load_data(self):
        """加载基金数据"""
        try:
            fund = xa.fundinfo(self.fund_code)
            self.fund_data = fund.price
            self.fund_name = getattr(fund, 'name', self.fund_code)
            
            # 确保数据有日期索引
            if 'date' in self.fund_data.columns:
                self.fund_data['date'] = pd.to_datetime(self.fund_data['date'])
                self.fund_data.set_index('date', inplace=True)
            
            # 确保索引是datetime类型
            if not isinstance(self.fund_data.index, pd.DatetimeIndex):
                self.fund_data.index = pd.to_datetime(self.fund_data.index)
            
            # 排序
            self.fund_data = self.fund_data.sort_index()
            
            print(f"[成功] 加载基金 {self.fund_code} ({self.fund_name}) 数据")
            print(f"[信息] 数据范围: {self.fund_data.index.min()} 到 {self.fund_data.index.max()}")
            print(f"[信息] 数据条数: {len(self.fund_data)}")
            
            return True
        except Exception as e:
            print(f"[失败] 加载基金 {self.fund_code} 数据失败: {e}")
            return False
    
    def select_random_periods(self, num_periods: int = 20, period_days: int = 60) -> List[Tuple[datetime, datetime]]:
        """
        随机选择回测时间段
        
        参数:
            num_periods: 时间段数量
            period_days: 每个时间段的天数
        
        返回:
            List[Tuple]: 时间段列表 [(start_date, end_date), ...]
        """
        if self.fund_data is None:
            raise ValueError("请先加载数据")
        
        periods = []
        
        # 获取数据的起止日期
        data_start = self.fund_data.index.min()
        data_end = self.fund_data.index.max()
        
        # 计算可用的起始日期范围
        # 确保起始日期之后至少有period_days天的数据
        latest_start = data_end - timedelta(days=period_days + 30)  # 留一些余量
        
        if data_start >= latest_start:
            print(f"[警告] 数据长度不足，无法生成{num_periods}个时间段")
            # 只生成一个时间段
            end_date = min(data_start + timedelta(days=period_days), data_end)
            return [(data_start, end_date)]
        
        # 随机选择起始日期
        attempts = 0
        max_attempts = num_periods * 10
        
        while len(periods) < num_periods and attempts < max_attempts:
            attempts += 1
            
            # 随机选择起始日期
            days_range = (latest_start - data_start).days
            if days_range <= 0:
                break
            
            random_days = random.randint(0, days_range)
            start_date = data_start + timedelta(days=random_days)
            
            # 计算结束日期
            end_date = start_date + timedelta(days=period_days)
            
            # 确保结束日期不超过数据范围
            if end_date > data_end:
                end_date = data_end
            
            # 检查该时间段是否有足够的数据（至少20个交易日）
            period_data = self.fund_data[start_date:end_date]
            if len(period_data) >= 20:
                periods.append((start_date, end_date))
        
        print(f"[信息] 成功生成 {len(periods)} 个随机时间段")
        return periods
    
    def run_single_backtest(self, start_date: datetime, end_date: datetime) -> Dict:
        """
        执行单次回测（使用策略对象）
        
        参数:
            start_date: 开始日期
            end_date: 结束日期
        
        返回:
            Dict: 回测结果
        """
        # 获取时间段内的数据
        period_data = self.fund_data[start_date:end_date].copy()
        
        if len(period_data) < 2:
            return None
        
        # 初始化持仓
        position = Position()
        
        # 计算每日涨跌幅
        period_data['pct_change'] = period_data['netvalue'].pct_change() * 100
        
        # 遍历每一天
        prev_price = None
        
        for date, row in period_data.iterrows():
            current_price = row['netvalue']
            pct_change = row['pct_change']
            
            if pd.isna(pct_change) or prev_price is None:
                prev_price = current_price
                continue
            
            # 使用策略对象执行交易决策
            decision = self.strategy.execute(
                position=position,
                current_price=current_price,
                prev_price=prev_price,
                date=date.strftime('%Y-%m-%d')
            )
            
            # 根据决策执行交易
            if decision['action'] == 'buy':
                position.buy(current_price, decision['amount'], date.strftime('%Y-%m-%d'))
            elif decision['action'] == 'sell':
                position.sell(current_price, decision['ratio'], date.strftime('%Y-%m-%d'))
            
            prev_price = current_price
        
        # 计算最终结果
        final_price = period_data['netvalue'].iloc[-1]
        total_invested = position.total_invested  # 使用累计总投入，而不是当前持仓成本
        floating_profit = position.get_floating_profit(final_price)
        realized_profit = position.realized_profit
        total_profit = realized_profit + floating_profit
        
        if total_invested > 0:
            return_rate = (total_profit / total_invested) * 100
        else:
            return_rate = 0
        
        final_value = position.get_total_value(final_price)
        
        return {
            'strategy_name': self.strategy_name,
            'strategy_display': self.strategy.name,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'trading_days': len(period_data),
            'total_invested': total_invested,
            'realized_profit': realized_profit,
            'floating_profit': floating_profit,
            'total_profit': total_profit,
            'final_value': final_value,
            'return_rate': return_rate,
            'buy_count': len([t for t in position.transactions if t['type'] == 'buy']),
            'sell_count': len([t for t in position.transactions if t['type'] == 'sell']),
            'final_shares': position.shares,
            'avg_cost': position.avg_cost,
            'final_price': final_price
        }
    
    def run_multiple_backtests(self, num_periods: int = 20, period_days: int = 60) -> pd.DataFrame:
        """
        执行多次回测
        
        参数:
            num_periods: 回测次数
            period_days: 每次回测的天数
        
        返回:
            DataFrame: 回测结果汇总
        """
        print(f"\n{'='*80}")
        print(f"开始回测基金: {self.fund_code} ({self.fund_name})")
        print(f"回测次数: {num_periods}")
        print(f"每次天数: {period_days}")
        print(f"{'='*80}\n")
        
        # 加载数据
        if self.fund_data is None:
            if not self.load_data():
                return None
        
        # 选择随机时间段
        periods = self.select_random_periods(num_periods, period_days)
        
        # 执行回测
        results = []
        for i, (start_date, end_date) in enumerate(periods, 1):
            print(f"\n[{i}/{len(periods)}] 回测时间段: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")
            
            result = self.run_single_backtest(start_date, end_date)
            
            if result:
                results.append(result)
                print(f"  投入: {result['total_invested']:.2f} 元")
                print(f"  最终价值: {result['final_value']:.2f} 元")
                print(f"  总收益: {result['total_profit']:.2f} 元")
                print(f"  收益率: {result['return_rate']:.2f}%")
                print(f"  买入次数: {result['buy_count']}  卖出次数: {result['sell_count']}")
        
        # 转换为DataFrame
        results_df = pd.DataFrame(results)
        
        # 打印统计信息
        if len(results_df) > 0:
            print(f"\n{'='*80}")
            print(f"回测统计汇总")
            print(f"{'='*80}")
            print(f"有效回测次数: {len(results_df)}")
            print(f"平均投入: {results_df['total_invested'].mean():.2f} 元")
            print(f"平均收益率: {results_df['return_rate'].mean():.2f}%")
            print(f"最高收益率: {results_df['return_rate'].max():.2f}%")
            print(f"最低收益率: {results_df['return_rate'].min():.2f}%")
            print(f"收益率标准差: {results_df['return_rate'].std():.2f}%")
            print(f"胜率: {(results_df['return_rate'] > 0).sum() / len(results_df) * 100:.2f}%")
            print(f"平均买入次数: {results_df['buy_count'].mean():.2f}")
            print(f"平均卖出次数: {results_df['sell_count'].mean():.2f}")
        
        return results_df


def main():
    """示例用法"""
    # 设置随机种子以便结果可复现
    random.seed(42)
    np.random.seed(42)
    
    # 选择一个基金进行回测
    fund_code = "501018"
    
    # 创建回测实例
    backtest = StrategyBacktest(fund_code)
    
    # 执行回测
    results = backtest.run_multiple_backtests(num_periods=20, period_days=60)
    
    # 保存结果
    if results is not None and len(results) > 0:
        output_file = f"backtest_results_{fund_code}.csv"
        
        column_mapping = {
            'strategy_name': '策略代码',
            'strategy_display': '策略名称',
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
        results_cn = results.rename(columns=column_mapping)
        
        # 按总收益排序（从高到低）
        results_cn = results_cn.sort_values('总收益(元)', ascending=False)
        
        # 格式化所有数字列，保留两位小数
        numeric_columns = ['累计投入(元)', '已实现收益(元)', '浮动盈亏(元)', '总收益(元)', 
                         '最终价值(元)', '收益率(%)', '最终持仓份额', '平均成本', '最终价格']
        for col in numeric_columns:
            if col in results_cn.columns:
                results_cn[col] = results_cn[col].round(2)
        
        results_cn.to_csv(output_file, index=False, encoding='utf-8-sig', float_format='%.2f')
        print(f"\n[成功] 回测结果已保存到: {output_file}（按总收益排序）")


if __name__ == "__main__":
    main()

