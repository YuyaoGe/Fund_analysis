"""
基金K线图可视化工具
支持将基金历史数据可视化为K线图
"""
import xalpha as xa
import pandas as pd
import mplfinance as mpf
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from datetime import datetime
import os
import matplotlib
import platform

def setup_chinese_font():
    """
    设置中文字体支持
    自动检测系统中可用的中文字体并配置
    """
    system = platform.system()
    
    # 常见的中文字体列表（按优先级排序）
    chinese_fonts = []
    
    if system == 'Windows':
        # Windows 系统中文字体
        chinese_fonts = [
            'Microsoft YaHei',      # 微软雅黑
            'SimHei',               # 黑体
            'SimSun',               # 宋体
            'KaiTi',                # 楷体
            'FangSong',             # 仿宋
            'Microsoft JhengHei',   # 微软正黑体
        ]
        # Windows 字体路径
        font_paths = [
            'C:/Windows/Fonts/msyh.ttc',      # 微软雅黑
            'C:/Windows/Fonts/simhei.ttf',    # 黑体
            'C:/Windows/Fonts/simsun.ttc',    # 宋体
            'C:/Windows/Fonts/kaiti.ttf',     # 楷体
        ]
    elif system == 'Darwin':  # macOS
        chinese_fonts = [
            'Arial Unicode MS',
            'PingFang SC',
            'Hiragino Sans GB',
            'STHeiti',
            'STSong',
        ]
        font_paths = [
            '/System/Library/Fonts/PingFang.ttc',
            '/System/Library/Fonts/STHeiti Light.ttc',
        ]
    else:  # Linux
        chinese_fonts = [
            'WenQuanYi Micro Hei',
            'WenQuanYi Zen Hei',
            'Noto Sans CJK SC',
            'Source Han Sans CN',
        ]
        font_paths = [
            '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',
            '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
        ]
    
    # 方法1：尝试使用字体名称设置
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    font_found = False
    
    for font_name in chinese_fonts:
        if font_name in available_fonts:
            plt.rcParams['font.sans-serif'] = [font_name] + plt.rcParams['font.sans-serif']
            matplotlib.rcParams['font.sans-serif'] = [font_name] + matplotlib.rcParams['font.sans-serif']
            print(f"[字体] 使用中文字体: {font_name}")
            font_found = True
            break
    
    # 方法2：如果字体名称找不到，尝试使用字体路径
    if not font_found:
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    # 直接使用字体文件路径
                    font_prop = fm.FontProperties(fname=font_path)
                    font_name = font_prop.get_name()
                    
                    # 设置字体
                    plt.rcParams['font.sans-serif'] = [font_name] + plt.rcParams['font.sans-serif']
                    matplotlib.rcParams['font.sans-serif'] = [font_name] + matplotlib.rcParams['font.sans-serif']
                    
                    # 同时设置字体文件路径（某些情况下需要）
                    plt.rcParams['font.family'] = 'sans-serif'
                    matplotlib.rcParams['font.family'] = 'sans-serif'
                    
                    print(f"[字体] 使用字体文件: {font_path} (字体名: {font_name})")
                    font_found = True
                    break
                except Exception as e:
                    print(f"[字体] 尝试字体文件 {font_path} 失败: {e}")
                    continue
    
    # 方法3：如果都找不到，设置通用配置
    if not font_found:
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
        matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
        print("[字体] 使用默认中文字体配置（可能无法显示中文）")
    
    # 设置负号正常显示
    plt.rcParams['axes.unicode_minus'] = False
    matplotlib.rcParams['axes.unicode_minus'] = False
    
    return font_found

# 初始化中文字体
setup_chinese_font()


class FundVisualizer:
    """基金可视化工具"""
    
    def __init__(self):
        """初始化"""
        self.fund_data = {}
    
    def get_fund_data(self, fund_code: str, prefer_daily: bool = True):
        """
        获取基金数据，优先获取日线数据（适合K线图）
        
        参数:
            fund_code: 基金代码
            prefer_daily: 是否优先使用日线数据
        
        返回:
            DataFrame: 基金数据
        """
        data = None
        
        # 优先尝试获取日线数据（包含OHLC）
        if prefer_daily:
            for code_format in [f"SH{fund_code}", f"SZ{fund_code}", fund_code]:
                try:
                    daily_data = xa.get_daily(code_format)
                    if daily_data is not None and len(daily_data) > 0:
                        print(f"[成功] 获取基金 {fund_code} 的日线数据（格式: {code_format}）")
                        data = daily_data
                        break
                except:
                    continue
        
        # 如果没有日线数据，使用净值数据
        if data is None:
            try:
                fund = xa.fundinfo(fund_code)
                if hasattr(fund, 'price'):
                    netvalue_data = fund.price
                    print(f"[成功] 获取基金 {fund_code} 的净值数据")
                    data = netvalue_data
            except Exception as e:
                print(f"[失败] 获取基金 {fund_code} 数据失败: {e}")
                raise
        
        return data
    
    def prepare_kline_data(self, data: pd.DataFrame, fund_code: str = ""):
        """
        准备K线图数据
        
        参数:
            data: 原始数据DataFrame
            fund_code: 基金代码（用于显示）
        
        返回:
            DataFrame: 格式化的K线数据（包含Open, High, Low, Close, Volume）
        """
        # 检查数据格式
        if 'open' in data.columns and 'high' in data.columns and 'low' in data.columns and 'close' in data.columns:
            # 已经是日线数据格式
            print(f"[信息] 使用日线数据格式")
            kline_data = data.copy()
            
            # 设置日期索引
            if 'date' in kline_data.columns:
                kline_data['date'] = pd.to_datetime(kline_data['date'])
                kline_data.set_index('date', inplace=True)
            
            # 重命名列为标准格式
            kline_data = kline_data.rename(columns={
                'open': 'Open',
                'high': 'High',
                'low': 'Low',
                'close': 'Close',
                'volume': 'Volume'
            })
            
            # 确保列名正确
            required_cols = ['Open', 'High', 'Low', 'Close']
            if not all(col in kline_data.columns for col in required_cols):
                raise ValueError(f"数据缺少必要的列: {required_cols}")
            
            # 选择需要的列
            kline_data = kline_data[required_cols + (['Volume'] if 'Volume' in kline_data.columns else [])]
            
        elif 'netvalue' in data.columns:
            # 净值数据，需要转换为K线格式
            print(f"[信息] 将净值数据转换为K线格式")
            kline_data = data.copy()
            
            # 设置日期索引
            if 'date' in kline_data.columns:
                kline_data['date'] = pd.to_datetime(kline_data['date'])
                kline_data.set_index('date', inplace=True)
            
            # 使用净值作为收盘价，模拟开盘、最高、最低价
            # 方法：使用前一天的收盘价作为开盘价，净值作为收盘价
            # 最高价和最低价使用净值加上/减去一个小的波动范围
            netvalue = kline_data['netvalue']
            
            # 开盘价 = 前一天的收盘价（净值）
            open_price = netvalue.shift(1).fillna(netvalue)
            
            # 收盘价 = 当前净值
            close_price = netvalue
            
            # 计算日涨跌幅
            pct_change = netvalue.pct_change().fillna(0)
            
            # 最高价和最低价：基于涨跌幅估算
            # 如果上涨，最高价略高于收盘价，最低价略低于开盘价
            # 如果下跌，最高价略高于开盘价，最低价略低于收盘价
            high_price = pd.concat([open_price, close_price], axis=1).max(axis=1) * (1 + abs(pct_change) * 0.3)
            low_price = pd.concat([open_price, close_price], axis=1).min(axis=1) * (1 - abs(pct_change) * 0.3)
            
            # 确保最高价 >= max(开盘,收盘)，最低价 <= min(开盘,收盘)
            high_price = pd.concat([high_price, open_price, close_price], axis=1).max(axis=1)
            low_price = pd.concat([low_price, open_price, close_price], axis=1).min(axis=1)
            
            # 构建K线数据
            kline_data = pd.DataFrame({
                'Open': open_price,
                'High': high_price,
                'Low': low_price,
                'Close': close_price
            })
            
            # 如果有成交量数据，添加进去
            if 'volume' in data.columns:
                kline_data['Volume'] = data['volume']
        
        else:
            raise ValueError("无法识别的数据格式，需要包含 'open/high/low/close' 或 'netvalue' 列")
        
        # 确保数据按日期排序
        kline_data = kline_data.sort_index()
        
        # 移除缺失值
        kline_data = kline_data.dropna()
        
        print(f"[信息] K线数据准备完成，共 {len(kline_data)} 条记录")
        print(f"[信息] 日期范围: {kline_data.index.min()} 到 {kline_data.index.max()}")
        
        return kline_data
    
    def plot_kline(self, fund_code: str, save_path: str = None, 
                   style: str = 'charles', show_volume: bool = True,
                   prefer_daily: bool = True):
        """
        绘制基金K线图
        
        参数:
            fund_code: 基金代码
            save_path: 保存路径（如果为None，则显示图表）
            style: K线图样式（'charles', 'yahoo', 'binance'等）
            show_volume: 是否显示成交量
            prefer_daily: 是否优先使用日线数据
        """
        print(f"\n{'='*60}")
        print(f"开始绘制基金 {fund_code} 的K线图")
        print(f"{'='*60}")
        
        # 获取数据
        data = self.get_fund_data(fund_code, prefer_daily=prefer_daily)
        
        # 准备K线数据
        kline_data = self.prepare_kline_data(data, fund_code)
        
        # 检查是否有成交量数据，如果没有则强制关闭成交量显示
        if show_volume and 'Volume' not in kline_data.columns:
            print(f"[提示] 数据中没有成交量信息，将不显示成交量")
            show_volume = False
        
        # 获取基金名称（如果可能）
        try:
            fund = xa.fundinfo(fund_code)
            fund_name = getattr(fund, 'name', fund_code)
        except:
            fund_name = fund_code
        
        # 设置图表标题
        title = f"基金 {fund_code} ({fund_name}) K线图"
        
        # 配置图表样式
        mc = mpf.make_marketcolors(
            up='red',      # 上涨为红色
            down='green',  # 下跌为绿色
            edge='inherit',
            wick='inherit',
            volume='inherit'
        )
        
        # 获取当前配置的中文字体
        current_font = plt.rcParams.get('font.sans-serif', ['DejaVu Sans'])[0]
        
        s = mpf.make_mpf_style(
            marketcolors=mc,
            gridstyle='-',
            gridcolor='lightgray',
            y_on_right=False
            # 注意：mplfinance 的字体设置通过 matplotlib 的全局配置（已在 setup_chinese_font() 中设置）
        )
        
        # 准备保存路径
        if save_path is None:
            os.makedirs("charts", exist_ok=True)
            save_path = f"charts/{fund_code}_kline.png"
        
        # 绘制K线图
        print(f"\n正在绘制K线图...")
        try:
            # 强制设置中文字体（在绘图前确保字体正确）
            font_prop = None
            if platform.system() == 'Windows':
                font_paths = [
                    'C:/Windows/Fonts/msyh.ttc',      # 微软雅黑
                    'C:/Windows/Fonts/simhei.ttf',    # 黑体
                ]
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        try:
                            # 创建字体属性对象
                            font_prop = fm.FontProperties(fname=font_path)
                            font_name = font_prop.get_name()
                            
                            # 强制设置全局字体
                            plt.rcParams['font.sans-serif'] = [font_name]
                            matplotlib.rcParams['font.sans-serif'] = [font_name]
                            plt.rcParams['font.family'] = 'sans-serif'
                            matplotlib.rcParams['font.family'] = 'sans-serif'
                            
                            # 确保字体被matplotlib识别
                            try:
                                matplotlib.font_manager.fontManager.addfont(font_path)
                            except:
                                pass
                            
                            print(f"[字体] 强制设置字体: {font_name} (来自 {font_path})")
                            break
                        except Exception as e:
                            print(f"[字体] 设置字体文件失败: {e}")
                            continue
            
            # 如果数据量太大，使用line类型避免警告
            plot_type = 'candle'
            if len(kline_data) > 1000:
                print(f"[提示] 数据量较大({len(kline_data)}条)，建议使用line类型以获得更好的显示效果")
                # 仍然使用candle，但设置warn_too_much_data参数
            
            # 设置图片尺寸：24:6 比例（宽度:高度）
            figsize = (24, 6)  # 宽度24英寸，高度6英寸
            
            # 使用 mplfinance 绘图，但需要确保字体在保存时生效
            # 方法：先绘制到临时图形，然后手动保存并设置字体
            fig = mpf.plot(
                kline_data,
                type=plot_type,
                style=s,
                title=title,
                ylabel='价格',
                volume=show_volume,
                returnfig=True,  # 返回图形对象
                figsize=figsize,  # 设置图片尺寸
                show_nontrading=False,
                warn_too_much_data=5000  # 设置警告阈值
            )
            
            # 获取图形和轴对象
            if isinstance(fig, tuple):
                fig_obj, axes = fig
            else:
                fig_obj = fig
                axes = None
            
            # 强制设置图形尺寸为 24:6 比例
            fig_obj.set_size_inches(24, 6)
            
            # 如果成功获取了字体属性，应用到所有文本元素
            if font_prop is not None:
                # 设置标题字体
                if fig_obj._suptitle is not None:
                    fig_obj._suptitle.set_fontproperties(font_prop)
                
                # 设置所有轴的标签和标题字体
                for ax in fig_obj.get_axes():
                    ax.set_xlabel(ax.get_xlabel(), fontproperties=font_prop)
                    ax.set_ylabel(ax.get_ylabel(), fontproperties=font_prop)
                    ax.set_title(ax.get_title(), fontproperties=font_prop)
                    # 设置刻度标签字体
                    for label in ax.get_xticklabels():
                        label.set_fontproperties(font_prop)
                    for label in ax.get_yticklabels():
                        label.set_fontproperties(font_prop)
            
            # 保存图片（150 DPI，24:6比例）
            # 150 DPI × 24×6英寸 = 3600×900像素
            fig_obj.savefig(
                save_path,
                dpi=1400,  
                bbox_inches='tight',  # 使用tight保持完整内容
                facecolor='white',
                edgecolor='none'
            )
            
            # 关闭图形以释放内存
            plt.close(fig_obj)
            
            print(f"[成功] K线图已保存到: {save_path}")
            return save_path
        except Exception as e:
            print(f"[失败] 绘制K线图时出错: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def plot_kline_interactive(self, fund_code: str, prefer_daily: bool = True):
        """
        绘制交互式K线图（在浏览器中显示）
        
        参数:
            fund_code: 基金代码
            prefer_daily: 是否优先使用日线数据
        """
        print(f"\n{'='*60}")
        print(f"开始绘制基金 {fund_code} 的交互式K线图")
        print(f"{'='*60}")
        
        # 获取数据
        data = self.get_fund_data(fund_code, prefer_daily=prefer_daily)
        
        # 准备K线数据
        kline_data = self.prepare_kline_data(data, fund_code)
        
        # 获取基金名称
        try:
            fund = xa.fundinfo(fund_code)
            fund_name = getattr(fund, 'name', fund_code)
        except:
            fund_name = fund_code
        
        # 绘制交互式图表（显示在浏览器中）
        print(f"\n正在绘制交互式K线图...")
        mpf.plot(
            kline_data,
            type='candle',
            style='charles',
            title=f"基金 {fund_code} ({fund_name}) K线图",
            ylabel='价格',
            volume=True,
            show_nontrading=False
        )


def main():
    """示例用法"""
    print("=" * 60)
    print("基金K线图可视化工具")
    print("=" * 60)
    
    # 创建可视化器
    visualizer = FundVisualizer()
    
    # 示例：绘制基金K线图
    fund_code = "501018"  # 可以修改为其他基金代码
    
    print(f"\n【示例】绘制基金 {fund_code} 的K线图")
    print("-" * 60)
    
    try:
        # 方法1：保存为图片文件
        save_path = visualizer.plot_kline(
            fund_code=fund_code,
            style='charles',
            show_volume=True,
            prefer_daily=True
        )
        print(f"\n图表已保存到: {save_path}")
        
        # 方法2：显示交互式图表（取消注释以使用）
        # visualizer.plot_kline_interactive(fund_code)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()

