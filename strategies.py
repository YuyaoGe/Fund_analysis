"""
交易策略库
定义各种不同的交易策略，每个策略都是一个独立的函数
"""
from typing import Dict, Callable
import pandas as pd


class TradingStrategy:
    """交易策略基类"""
    
    def __init__(self, name: str, description: str):
        """
        初始化策略
        
        参数:
            name: 策略名称
            description: 策略描述
        """
        self.name = name
        self.description = description
    
    def execute(self, position, current_price: float, prev_price: float, 
                date: str, **kwargs) -> Dict:
        """
        执行策略（子类需要实现）
        
        参数:
            position: 持仓对象
            current_price: 当前价格
            prev_price: 前一日价格
            date: 当前日期
            **kwargs: 其他参数
        
        返回:
            Dict: 交易动作 {'action': 'buy'/'sell'/'hold', 'amount': 金额, 'ratio': 比例}
        """
        raise NotImplementedError("子类必须实现execute方法")


# ==================== 策略1: 基础跌买涨卖策略 ====================

class Strategy1_BasicDipBuying(TradingStrategy):
    """
    策略1: 基础跌买涨卖策略
    
    买入规则:
    - 跌超过0.5%: 加仓100元
    - 跌超过1%: 加仓500元
    - 跌超过2%: 加仓1000元
    
    卖出规则:
    - 涨超过持仓成本5%: 减仓1/3
    - 涨超过持仓成本10%: 减仓1/2
    """
    
    def __init__(self):
        super().__init__(
            name="基础跌买涨卖",
            description="根据跌幅阶梯式加仓，根据盈利比例分批止盈"
        )
        # 策略参数
        self.buy_thresholds = [
            (-2.0, 1000),   # 跌超2%，买1000元
            (-1.0, 500),    # 跌超1%，买500元
            (-0.5, 100),    # 跌超0.5%，买100元
        ]
        self.sell_thresholds = [
            (10, 0.5),      # 涨超10%，卖一半
            (5, 1/3),       # 涨超5%，卖1/3
        ]
    
    def execute(self, position, current_price: float, prev_price: float, 
                date: str, **kwargs) -> Dict:
        """执行策略"""
        # 计算涨跌幅
        pct_change = ((current_price - prev_price) / prev_price) * 100
        
        # 检查买入条件
        for threshold, amount in self.buy_thresholds:
            if pct_change <= threshold:
                return {'action': 'buy', 'amount': amount}
        
        # 检查卖出条件
        if position.shares > 0 and position.avg_cost > 0:
            profit_pct = ((current_price - position.avg_cost) / position.avg_cost) * 100
            
            for threshold, ratio in self.sell_thresholds:
                if profit_pct >= threshold:
                    return {'action': 'sell', 'ratio': ratio}
        
        return {'action': 'hold'}


# ==================== 策略2: 激进跌买策略 ====================

class Strategy2_AggressiveDipBuying(TradingStrategy):
    """
    策略2: 激进跌买策略
    
    买入规则（更激进）:
    - 跌超过0.3%: 加仓100元
    - 跌超过0.8%: 加仓500元
    - 跌超过1.5%: 加仓1000元
    - 跌超过3%: 加仓2000元
    
    卖出规则（更快止盈）:
    - 涨超过持仓成本3%: 减仓1/4
    - 涨超过持仓成本6%: 减仓1/3
    - 涨超过持仓成本10%: 减仓1/2
    """
    
    def __init__(self):
        super().__init__(
            name="激进跌买",
            description="更低的买入门槛，更快的止盈速度"
        )
        self.buy_thresholds = [
            (-3.0, 2000),
            (-1.5, 1000),
            (-0.8, 500),
            (-0.3, 100),
        ]
        self.sell_thresholds = [
            (10, 0.5),
            (6, 1/3),
            (3, 0.25),
        ]
    
    def execute(self, position, current_price: float, prev_price: float, 
                date: str, **kwargs) -> Dict:
        pct_change = ((current_price - prev_price) / prev_price) * 100
        
        for threshold, amount in self.buy_thresholds:
            if pct_change <= threshold:
                return {'action': 'buy', 'amount': amount}
        
        if position.shares > 0 and position.avg_cost > 0:
            profit_pct = ((current_price - position.avg_cost) / position.avg_cost) * 100
            
            for threshold, ratio in self.sell_thresholds:
                if profit_pct >= threshold:
                    return {'action': 'sell', 'ratio': ratio}
        
        return {'action': 'hold'}


# ==================== 策略3: 保守跌买策略 ====================

class Strategy3_ConservativeDipBuying(TradingStrategy):
    """
    策略3: 保守跌买策略
    
    买入规则（更保守）:
    - 跌超过1%: 加仓200元
    - 跌超过2%: 加仓600元
    - 跌超过3%: 加仓1200元
    
    卖出规则（更高止盈）:
    - 涨超过持仓成本8%: 减仓1/3
    - 涨超过持仓成本15%: 减仓1/2
    """
    
    def __init__(self):
        super().__init__(
            name="保守跌买",
            description="更高的买入门槛，更高的止盈目标"
        )
        self.buy_thresholds = [
            (-3.0, 1200),
            (-2.0, 600),
            (-1.0, 200),
        ]
        self.sell_thresholds = [
            (15, 0.5),
            (8, 1/3),
        ]
    
    def execute(self, position, current_price: float, prev_price: float, 
                date: str, **kwargs) -> Dict:
        pct_change = ((current_price - prev_price) / prev_price) * 100
        
        for threshold, amount in self.buy_thresholds:
            if pct_change <= threshold:
                return {'action': 'buy', 'amount': amount}
        
        if position.shares > 0 and position.avg_cost > 0:
            profit_pct = ((current_price - position.avg_cost) / position.avg_cost) * 100
            
            for threshold, ratio in self.sell_thresholds:
                if profit_pct >= threshold:
                    return {'action': 'sell', 'ratio': ratio}
        
        return {'action': 'hold'}


# ==================== 策略4: 金字塔加仓策略 ====================

class Strategy4_PyramidBuying(TradingStrategy):
    """
    策略4: 金字塔加仓策略
    
    买入规则（固定金额，频繁小额买入）:
    - 每次下跌0.5%: 加仓300元
    
    卖出规则（分批止盈）:
    - 涨超过持仓成本4%: 减仓20%
    - 涨超过持仓成本8%: 减仓30%
    - 涨超过持仓成本12%: 减仓50%
    """
    
    def __init__(self):
        super().__init__(
            name="金字塔加仓",
            description="频繁小额加仓，分批止盈"
        )
        self.buy_threshold = -0.5
        self.buy_amount = 300
        self.sell_thresholds = [
            (12, 0.5),
            (8, 0.3),
            (4, 0.2),
        ]
    
    def execute(self, position, current_price: float, prev_price: float, 
                date: str, **kwargs) -> Dict:
        pct_change = ((current_price - prev_price) / prev_price) * 100
        
        # 每次跌0.5%就买入固定金额
        if pct_change <= self.buy_threshold:
            return {'action': 'buy', 'amount': self.buy_amount}
        
        if position.shares > 0 and position.avg_cost > 0:
            profit_pct = ((current_price - position.avg_cost) / position.avg_cost) * 100
            
            for threshold, ratio in self.sell_thresholds:
                if profit_pct >= threshold:
                    return {'action': 'sell', 'ratio': ratio}
        
        return {'action': 'hold'}


# ==================== 策略5: 动态止损策略 ====================

class Strategy5_DynamicStopLoss(TradingStrategy):
    """
    策略5: 动态止损策略
    
    买入规则:
    - 跌超过0.5%: 加仓100元
    - 跌超过1%: 加仓500元
    - 跌超过2%: 加仓1000元
    
    卖出规则（增加止损）:
    - 跌破持仓成本5%: 止损清仓
    - 涨超过持仓成本5%: 减仓1/3
    - 涨超过持仓成本10%: 减仓1/2
    """
    
    def __init__(self):
        super().__init__(
            name="动态止损",
            description="在基础策略上增加止损机制"
        )
        self.buy_thresholds = [
            (-2.0, 1000),
            (-1.0, 500),
            (-0.5, 100),
        ]
        self.sell_thresholds = [
            (10, 0.5),
            (5, 1/3),
        ]
        self.stop_loss_threshold = -5  # 止损线
    
    def execute(self, position, current_price: float, prev_price: float, 
                date: str, **kwargs) -> Dict:
        pct_change = ((current_price - prev_price) / prev_price) * 100
        
        # 检查止损条件
        if position.shares > 0 and position.avg_cost > 0:
            profit_pct = ((current_price - position.avg_cost) / position.avg_cost) * 100
            
            # 止损：跌破成本5%，清仓
            if profit_pct <= self.stop_loss_threshold:
                return {'action': 'sell', 'ratio': 1.0}
            
            # 止盈
            for threshold, ratio in self.sell_thresholds:
                if profit_pct >= threshold:
                    return {'action': 'sell', 'ratio': ratio}
        
        # 加仓
        for threshold, amount in self.buy_thresholds:
            if pct_change <= threshold:
                return {'action': 'buy', 'amount': amount}
        
        return {'action': 'hold'}


# ==================== 策略注册表 ====================

STRATEGY_REGISTRY: Dict[str, TradingStrategy] = {
    'basic': Strategy1_BasicDipBuying(),
    'aggressive': Strategy2_AggressiveDipBuying(),
    'conservative': Strategy3_ConservativeDipBuying(),
    'pyramid': Strategy4_PyramidBuying(),
    'stop_loss': Strategy5_DynamicStopLoss(),
}


def get_strategy(strategy_name: str) -> TradingStrategy:
    """
    根据策略名称获取策略对象
    
    参数:
        strategy_name: 策略名称
    
    返回:
        TradingStrategy: 策略对象
    """
    if strategy_name not in STRATEGY_REGISTRY:
        available = ', '.join(STRATEGY_REGISTRY.keys())
        raise ValueError(f"未知策略: {strategy_name}. 可用策略: {available}")
    
    return STRATEGY_REGISTRY[strategy_name]


def list_strategies() -> Dict[str, str]:
    """
    列出所有可用策略
    
    返回:
        Dict: {策略key: 策略描述}
    """
    return {
        key: f"{strategy.name} - {strategy.description}"
        for key, strategy in STRATEGY_REGISTRY.items()
    }


def print_strategies():
    """打印所有可用策略"""
    print("\n" + "=" * 80)
    print("可用交易策略")
    print("=" * 80)
    
    for key, description in list_strategies().items():
        print(f"\n策略代码: {key}")
        print(f"  {description}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    # 测试：列出所有策略
    print_strategies()

