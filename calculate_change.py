"""
计算指定日期的涨跌幅
"""
import xalpha as xa
import pandas as pd
from datetime import datetime

def calculate_daily_change(fund_code, target_date):
    """
    计算指定日期相比前一天的涨跌幅
    
    参数:
        fund_code: 基金代码
        target_date: 目标日期 (格式: 'YYYY-MM-DD')
    """
    print(f"正在获取基金 {fund_code} 的数据...")
    print("=" * 60)
    
    # 获取基金数据
    fund = xa.fundinfo(fund_code)
    data = fund.price
    
    # 转换日期格式
    data['date'] = pd.to_datetime(data['date'])
    data = data.sort_values('date')
    
    # 查找目标日期
    target_date_dt = pd.to_datetime(target_date)
    
    # 找到目标日期的数据
    target_row = data[data['date'] == target_date_dt]
    
    if len(target_row) == 0:
        print(f"错误: 未找到日期 {target_date} 的数据")
        print(f"可用的最近日期:")
        recent_dates = data.tail(10)
        for idx, row in recent_dates.iterrows():
            print(f"  {row['date'].strftime('%Y-%m-%d')}: 净值 {row['netvalue']:.4f}")
        return None
    
    # 获取目标日期的索引
    target_idx = data[data['date'] == target_date_dt].index[0]
    
    # 找到前一个交易日
    if target_idx > 0:
        prev_idx = target_idx - 1
        prev_row = data.loc[prev_idx]
        target_row = data.loc[target_idx]
        
        prev_date = prev_row['date']
        prev_netvalue = prev_row['netvalue']
        target_netvalue = target_row['netvalue']
        
        # 计算涨跌幅
        change = target_netvalue - prev_netvalue
        change_pct = (change / prev_netvalue) * 100
        
        print(f"\n基金代码: {fund_code}")
        print(f"基金名称: {fund.name}")
        print("-" * 60)
        print(f"前一交易日: {prev_date.strftime('%Y-%m-%d')}")
        print(f"  净值: {prev_netvalue:.4f}")
        print(f"\n目标日期: {target_date}")
        print(f"  净值: {target_netvalue:.4f}")
        print("-" * 60)
        print(f"涨跌额: {change:+.4f}")
        print(f"涨跌幅: {change_pct:+.2f}%")
        print("=" * 60)
        
        return {
            'fund_code': fund_code,
            'fund_name': fund.name,
            'prev_date': prev_date.strftime('%Y-%m-%d'),
            'prev_netvalue': prev_netvalue,
            'target_date': target_date,
            'target_netvalue': target_netvalue,
            'change': change,
            'change_pct': change_pct
        }
    else:
        print(f"错误: {target_date} 是第一个交易日，没有前一天的数据")
        return None

def main():
    # 基金代码
    fund_code = "501018"
    
    # 目标日期（注意：数据只到2025-11-17，这里使用2024-11-18）
    target_date = "2025-11-17"
    
    # 计算涨跌幅
    result = calculate_daily_change(fund_code, target_date)

if __name__ == "__main__":
    main()

