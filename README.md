# 基金分析与策略回测系统

一个完整的基金数据分析、可视化和策略回测系统，基于xalpha库实现。

## 功能特性

### 1. 基金K线图可视化
- 自动获取基金历史数据（净值/日线数据）
- 生成专业的K线图表
- 支持中文显示
- 批量生成多个基金的K线图
- 多线程并发处理

### 2. 交易策略回测
支持多种可切换的交易策略：

#### 可用策略
1. **基础跌买涨卖（basic）**
   - 买入：跌0.5%/1%/2% → 加仓100/500/1000元
   - 卖出：涨超成本5%/10% → 减仓1/3/1/2

2. **激进跌买（aggressive）**
   - 买入：跌0.3%/0.8%/1.5%/3% → 加仓100/500/1000/2000元
   - 卖出：涨超成本3%/6%/10% → 减仓1/4/1/3/1/2

3. **保守跌买（conservative）**
   - 买入：跌1%/2%/3% → 加仓200/600/1200元
   - 卖出：涨超成本8%/15% → 减仓1/3/1/2

4. **金字塔加仓（pyramid）**
   - 买入：每跌0.5% → 加仓300元
   - 卖出：涨超成本4%/8%/12% → 减仓20%/30%/50%

5. **动态止损（stop_loss）**
   - 买入：跌0.5%/1%/2% → 加仓100/500/1000元
   - 卖出：涨超成本5%/10% → 减仓1/3/1/2
   - 止损：跌破成本5% → 清仓

#### 回测功能
- 随机抽取多个起始时间点
- 每个时间点回测指定天数
- 计算浮动收益和已实现收益
- 统计收益率、胜率等指标
- 支持策略切换和对比

### 3. 分析报告生成
自动生成包含以下内容的完整分析报告：
- 基本统计分析
- 收益率分析（分布、分位数、区间分布）
- 风险分析（下行风险、夏普比率、风险收益比）
- 基金排名（收益率、胜率、风险收益比）
- 策略有效性分析
- 交易行为分析
- 结论与优化建议
- 可视化图表（分布图、对比图、散点图等）

## 文件说明

### 核心模块
- `fund_visualization.py` - 基金K线图可视化工具
- `strategy_backtest.py` - 单个基金策略回测模块
- `batch_backtest.py` - 批量基金回测主程序
- `report_generator.py` - 分析报告生成器

### 批量处理
- `batch_generate_charts.py` - 批量生成K线图

### 输出目录
- `charts/` - K线图保存目录
- `backtest_results/` - 回测结果和分析报告目录

## 使用方法

### 1. 安装依赖
```bash
pip install xalpha pandas numpy matplotlib mplfinance
```

### 2. 批量生成K线图
```bash
python batch_generate_charts.py
```

**特性**：
- 使用多线程并发处理（3个线程）
- 图片命名使用基金中文名称
- 图片比例：24:6（宽:高）
- 分辨率：1400 DPI
- 支持Ctrl+C中断，子进程自动终止

**修改基金列表**：
编辑`batch_generate_charts.py`的`main()`函数中的基金代码列表。

### 3. 批量策略回测
```bash
python batch_backtest.py
```

**选择策略**：
编辑`batch_backtest.py`的`main()`函数，修改`strategy_name`：
```python
strategy_name = 'basic'  # 可选: basic/aggressive/conservative/pyramid/stop_loss
```

**流程**：
1. 对每个基金进行指定次数的随机回测
2. 每次回测指定天数
3. 使用选定的策略执行交易
4. 自动生成详细结果CSV和汇总CSV
5. **自动生成分析报告**（文本报告 + 可视化图表）

**输出文件**：
- `backtest_results/详细回测结果_<策略>_<时间戳>.csv` - 所有回测的详细数据
- `backtest_results/回测汇总_<策略>_<时间戳>.csv` - 按基金汇总的统计数据
- `backtest_results/分析报告_<时间戳>.txt` - 完整的文本分析报告
- `backtest_results/分析图表_<时间戳>/` - 可视化图表目录

**修改参数**：
编辑`batch_backtest.py`的`main()`函数：
```python
all_results, summary = batch_backtest.run_batch_backtest(
    fund_codes=fund_codes,
    num_periods=20,      # 修改回测次数
    period_days=60,      # 修改回测天数
    strategy_name='basic',  # 修改策略
    output_dir="backtest_results"
)
```

### 4. 策略对比测试
```bash
python compare_strategies.py
```

**功能**：
- 同时运行多个策略
- 自动生成策略对比报告
- 找出最佳策略

**输出文件**：
- `strategy_comparison/策略对比_<时间戳>.csv` - 策略对比数据表格
- `strategy_comparison/策略对比报告_<时间戳>.txt` - 策略对比分析报告
- 每个策略的详细回测结果

### 5. 查看可用策略
```bash
python strategies.py
```

显示所有可用策略及其说明。

### 6. 添加自定义策略
编辑`strategies.py`文件，按照以下模板添加新策略：

```python
class StrategyX_YourStrategy(TradingStrategy):
    """你的策略描述"""
    
    def __init__(self):
        super().__init__(
            name="策略名称",
            description="策略简要描述"
        )
        # 定义策略参数
        self.buy_thresholds = [(-1.0, 500)]
        self.sell_thresholds = [(5, 0.3)]
    
    def execute(self, position, current_price, prev_price, date, **kwargs):
        """执行策略逻辑"""
        pct_change = ((current_price - prev_price) / prev_price) * 100
        
        # 买入逻辑
        for threshold, amount in self.buy_thresholds:
            if pct_change <= threshold:
                return {'action': 'buy', 'amount': amount}
        
        # 卖出逻辑
        if position.shares > 0 and position.avg_cost > 0:
            profit_pct = ((current_price - position.avg_cost) / position.avg_cost) * 100
            for threshold, ratio in self.sell_thresholds:
                if profit_pct >= threshold:
                    return {'action': 'sell', 'ratio': ratio}
        
        return {'action': 'hold'}

# 注册策略
STRATEGY_REGISTRY['your_key'] = StrategyX_YourStrategy()
```

### 7. 单个基金回测（测试用）
```bash
python strategy_backtest.py
```

## 回测策略说明

### 持仓成本计算
采用**加权平均成本法**：
```
平均成本 = 总投入金额 / 总持有份额
```

### 收益计算
- **浮动盈亏** = 当前持仓市值 - 当前持仓成本
- **已实现收益** = 卖出金额 - 卖出成本
- **总收益** = 浮动盈亏 + 已实现收益
- **收益率** = 总收益 / 总投入 × 100%

### 策略逻辑
1. **每日检查涨跌幅**
   - 计算当日相对前一日的涨跌幅

2. **触发加仓**
   - 根据跌幅大小决定加仓金额
   - 买入份额 = 加仓金额 / 当日净值
   - 更新平均成本

3. **触发减仓**
   - 计算当前价格相对平均成本的涨幅
   - 按比例卖出持仓
   - 记录已实现收益

4. **最终结算**
   - 计算剩余持仓市值
   - 汇总已实现收益和浮动盈亏

## 分析报告内容

### 文本报告
1. **基本统计分析**
   - 回测基金数量、总投入、总收益

2. **收益率分析**
   - 平均值、中位数、最大/最小值
   - 分位数分布
   - 收益率区间分布
   - 整体胜率

3. **风险分析**
   - 收益率标准差
   - 下行风险
   - 夏普比率
   - 风险收益比

4. **基金排名**
   - 收益率TOP 10
   - 胜率TOP 10
   - 风险收益比TOP 10

5. **策略有效性**
   - 交易频率分析
   - 收益构成分析
   - 按交易次数分组的收益率

6. **结论与建议**
   - 策略整体评价
   - 最佳基金推荐
   - 风险提示
   - 优化建议

### 可视化图表
1. `01_收益率分布.png` - 收益率直方图和箱线图
2. `02_基金收益率对比.png` - 各基金收益率水平柱状图
3. `03_胜率vs收益率.png` - 胜率和收益率散点图
4. `04_交易行为分析.png` - 买入/卖出次数分布及关系图

## 注意事项

### 数据来源
- 使用xalpha库从公开渠道获取基金数据
- 数据更新至最近交易日
- 部分基金可能无法获取完整数据

### 回测局限性
1. **历史数据回测不代表未来收益**
2. 未考虑：
   - 交易手续费
   - 申购赎回费用
   - 滑点影响
   - 市场流动性
3. 实际操作中可能无法完全按净值成交

### 性能优化
- 多线程数量可根据CPU核心数调整
- 回测次数和天数可根据需要调整
- 大量基金回测时建议分批执行

## 策略优化建议

### 可调整参数
1. **加仓阈值和金额**
   ```python
   if pct_change <= -2.0:
       position.buy(current_price, 1000, date)
   ```

2. **减仓阈值和比例**
   ```python
   if profit_pct >= 10:
       position.sell(current_price, 0.5, date)
   ```

3. **回测时间参数**
   - `num_periods`: 回测次数（建议20-100次）
   - `period_days`: 回测天数（建议30-90天）

### 进阶优化方向
- 加入止损机制
- 动态调整加仓金额
- 结合技术指标（如MACD、RSI）
- 根据市场波动率调整策略参数

## 技术栈

- **Python 3.x**
- **xalpha** - 基金数据获取
- **pandas** - 数据处理
- **numpy** - 数值计算
- **matplotlib** - 图表绘制
- **mplfinance** - 金融K线图

## 许可证

本项目仅供学习和研究使用。

## 免责声明

本工具提供的分析和回测结果仅供参考，不构成任何投资建议。
投资有风险，入市需谨慎。历史回测结果不代表未来实际收益。
使用本工具进行投资决策的风险由使用者自行承担。
