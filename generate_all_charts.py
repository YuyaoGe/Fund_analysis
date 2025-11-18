"""
生成所有三种K线图
"""
from fund_visualization import FundVisualizer

def main():
    visualizer = FundVisualizer()
    fund_code = "501018"
    
    print("正在生成所有K线图...")
    print("=" * 60)
    
    # 1. 生成净值K线图（使用净值数据）
    print("\n[1/3] 生成净值K线图...")
    try:
        visualizer.plot_kline(
            fund_code=fund_code,
            save_path="charts/501018_netvalue_kline.png",
            prefer_daily=False,  # 使用净值数据
            show_volume=False
        )
    except Exception as e:
        print(f"生成失败: {e}")
    
    # 2. 生成日线K线图（使用日线数据，显示成交量）
    print("\n[2/3] 生成日线K线图...")
    try:
        visualizer.plot_kline(
            fund_code=fund_code,
            save_path="charts/501018_daily_kline.png",
            prefer_daily=True,  # 使用日线数据
            show_volume=True
        )
    except Exception as e:
        print(f"生成失败: {e}")
    
    # 3. 生成默认K线图（优先使用日线数据）
    print("\n[3/3] 生成默认K线图...")
    try:
        visualizer.plot_kline(
            fund_code=fund_code,
            save_path="charts/501018_kline.png",
            prefer_daily=True,
            show_volume=True
        )
    except Exception as e:
        print(f"生成失败: {e}")
    
    print("\n" + "=" * 60)
    print("完成！")
    print("生成的文件:")
    print("  - charts/501018_netvalue_kline.png (净值数据)")
    print("  - charts/501018_daily_kline.png (日线数据)")
    print("  - charts/501018_kline.png (默认)")

if __name__ == "__main__":
    main()

