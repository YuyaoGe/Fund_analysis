"""
批量生成多个基金的K线图
支持列表形式输入基金代码
使用多线程并发处理
"""
from fund_visualization import FundVisualizer
import os
from datetime import datetime
import threading
from queue import Queue
import time

class BatchChartGenerator:
    """批量K线图生成器（支持多线程）"""
    
    def __init__(self, num_threads=3):
        """
        初始化
        
        参数:
            num_threads: 并发线程数（默认3个，避免请求过快）
        """
        self.num_threads = num_threads
        self.success_count = 0
        self.fail_count = 0
        self.failed_funds = []
        self.lock = threading.Lock()  # 用于线程安全的计数器更新
        self.stop_flag = threading.Event()  # 停止标志，用于快速中断线程
    
    def _worker(self, task_queue, output_dir, prefer_daily, show_volume, total_count):
        """
        工作线程函数
        
        参数:
            task_queue: 任务队列
            output_dir: 输出目录
            prefer_daily: 是否优先使用日线数据
            show_volume: 是否显示成交量
            total_count: 总任务数
        """
        # 每个线程创建自己的可视化器实例
        visualizer = FundVisualizer()
        
        while not self.stop_flag.is_set():  # 检查停止标志
            try:
                # 从队列获取任务（非阻塞）
                fund_code = task_queue.get(timeout=1)
                
                # 再次检查停止标志
                if self.stop_flag.is_set():
                    task_queue.task_done()
                    break
                
                # 计算当前进度
                with self.lock:
                    current = self.success_count + self.fail_count + 1
                
                print(f"\n[{current}/{total_count}] 正在处理基金 {fund_code}...")
                print("-" * 80)
                
                try:
                    # 获取基金名称
                    import xalpha as xa
                    try:
                        fund = xa.fundinfo(fund_code)
                        fund_name = getattr(fund, 'name', fund_code)
                        print(f"基金名称: {fund_name}")
                    except:
                        fund_name = fund_code
                    
                    # 清理文件名中的非法字符
                    safe_name = fund_name.replace('/', '_').replace('\\', '_').replace(':', '_')
                    safe_name = safe_name.replace('*', '_').replace('?', '_').replace('"', '_')
                    safe_name = safe_name.replace('<', '_').replace('>', '_').replace('|', '_')
                    
                    # 生成保存路径
                    filename = f"{fund_code}_{safe_name}.png"
                    save_path = os.path.join(output_dir, filename)
                    
                    # 绘制K线图
                    visualizer.plot_kline(
                        fund_code=fund_code,
                        save_path=save_path,
                        prefer_daily=prefer_daily,
                        show_volume=show_volume
                    )
                    
                    with self.lock:
                        self.success_count += 1
                    print(f"[成功] {fund_code} ({fund_name}) K线图已生成")
                    
                except Exception as e:
                    with self.lock:
                        self.fail_count += 1
                        self.failed_funds.append(fund_code)
                    print(f"[失败] {fund_code} 生成失败: {e}")
                
                # 标记任务完成
                task_queue.task_done()
                
            except:
                # 队列为空，退出线程
                break
    
    def generate_charts(self, fund_codes, output_dir="charts", 
                       prefer_daily=False, show_volume=False):
        """
        批量生成K线图（多线程版本）
        
        参数:
            fund_codes: 基金代码列表
            output_dir: 输出目录
            prefer_daily: 是否优先使用日线数据
            show_volume: 是否显示成交量
        
        返回:
            Dict: 生成结果统计
        """
        # 去重
        fund_codes = list(set(fund_codes))
        total_count = len(fund_codes)
        
        print("=" * 80)
        print(f"批量生成K线图（多线程模式）")
        print(f"基金数量: {total_count}")
        print(f"并发线程数: {self.num_threads}")
        print(f"输出目录: {output_dir}")
        print("=" * 80)
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建任务队列
        task_queue = Queue()
        for fund_code in fund_codes:
            task_queue.put(fund_code)
        
        # 创建并启动工作线程（设置为守护线程）
        threads = []
        for i in range(self.num_threads):
            thread = threading.Thread(
                target=self._worker,
                args=(task_queue, output_dir, prefer_daily, show_volume, total_count),
                daemon=True  # 设置为守护线程，主进程退出时自动终止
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
            
            # 设置停止标志
            self.stop_flag.set()
            
            # 清空队列，避免线程阻塞
            while not task_queue.empty():
                try:
                    task_queue.get_nowait()
                    task_queue.task_done()
                except:
                    break
            
            # 等待所有线程结束（最多等待3秒）
            print("等待线程终止...")
            for thread in threads:
                thread.join(timeout=1)
            
            print("所有线程已停止")
            
            return {
                'total': total_count,
                'success': self.success_count,
                'fail': self.fail_count,
                'failed_funds': self.failed_funds,
                'interrupted': True
            }
        
        # 打印统计信息
        print("\n" + "=" * 80)
        print("批量生成完成！")
        print("=" * 80)
        print(f"总数: {total_count}")
        print(f"成功: {self.success_count}")
        print(f"失败: {self.fail_count}")
        
        if self.failed_funds:
            print(f"\n失败的基金代码:")
            for code in self.failed_funds:
                print(f"  - {code}")
        
        return {
            'total': total_count,
            'success': self.success_count,
            'fail': self.fail_count,
            'failed_funds': self.failed_funds
        }


def parse_fund_codes(codes_str):
    """
    解析基金代码字符串
    
    参数:
        codes_str: 基金代码字符串，用。或,分隔
    
    返回:
        List: 基金代码列表
    """
    # 替换中文句号为逗号
    codes_str = codes_str.replace('。', ',').replace('，', ',')
    
    # 分割并清理
    codes = [code.strip() for code in codes_str.split(',') if code.strip()]
    
    return codes


def main():
    """主函数"""
    # 基金代码列表（用户提供）
    fund_codes_str = """
    013841。007301。012553。009239。002112。018957。017103。007531。014320。015642。
    018123。022243。018113。013841。016550。012414。022452。015311
    """
    
    # 解析基金代码
    fund_codes = parse_fund_codes(fund_codes_str)
    
    print(f"解析到 {len(fund_codes)} 个基金代码:")
    print(fund_codes)
    print()
    
    # 创建批量生成器（3个并发线程）
    generator = BatchChartGenerator(num_threads=3)
    
    # 批量生成K线图
    # prefer_daily=False: 使用净值数据（数据更完整，包含成立以来的所有数据）
    # show_volume=False: 净值数据没有成交量
    try:
        result = generator.generate_charts(
            fund_codes=fund_codes,
            output_dir="charts",
            prefer_daily=False,  # 使用净值数据
            show_volume=False    # 不显示成交量
        )
    except KeyboardInterrupt:
        print("\n程序已被用户中断")
        return
    
    print("\n" + "=" * 80)
    print("所有K线图已保存到 charts 目录")
    print("=" * 80)


if __name__ == "__main__":
    main()

