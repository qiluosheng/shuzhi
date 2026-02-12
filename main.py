"""主程序入口"""
import sys
import time
from pathlib import Path
import numpy as np

from adb_controller import ADBController
from image_processor import NonogramImageProcessor
from solver import NonogramSolver
import config


class NonogramBot:
    """数织游戏自动求解机器人"""
    
    def __init__(self):
        self.adb = ADBController()
        self.processor = NonogramImageProcessor()
    
    def run(self, manual_hints: dict = None):
        """运行自动求解流程"""
        try:
            print("=" * 50)
            print("数织游戏自动求解器")
            print("=" * 50)
            
            # 1. 获取截图
            print("\n[1/4] 获取游戏截图...")
            screenshot = self.adb.get_screenshot()
            
            # 2. 处理图像
            print("\n[2/4] 分析游戏界面...")
            image_data = self.processor.process_image(screenshot)
            
            # 3. 求解谜题
            print("\n[3/4] 求解数织谜题...")
            
            # 如果提供了手动提示，使用手动提示
            if manual_hints:
                row_hints = manual_hints['row_hints']
                col_hints = manual_hints['col_hints']
                print("✓ 使用手动输入的提示数字")
            else:
                row_hints = image_data['row_hints']
                col_hints = image_data['col_hints']
                print("⚠ 使用自动识别的提示数字（可能不准确）")
            
            solver = NonogramSolver(row_hints, col_hints)
            solution = solver.solve()
            
            # 4. 自动填充
            print("\n[4/4] 自动填充答案...")
            self._fill_solution(solution, image_data['cell_positions'])
            
            print("\n" + "=" * 50)
            print("✓ 完成！游戏已自动求解")
            print("=" * 50)
            
        except KeyboardInterrupt:
            print("\n\n用户中断操作")
            sys.exit(0)
        except Exception as e:
            print(f"\n✗ 错误: {e}")
            if config.DEBUG_MODE:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    
    def _fill_solution(self, solution: np.ndarray, cell_positions: list):
        """根据解答自动点击填充"""
        total_cells = np.sum(solution == 1)
        filled_cells = 0
        
        print(f"需要填充 {total_cells} 个格子")
        
        for i in range(len(solution)):
            for j in range(len(solution[i])):
                if solution[i][j] == 1:
                    x, y = cell_positions[i][j]
                    self.adb.tap(x, y)
                    filled_cells += 1
                    
                    if filled_cells % 10 == 0:
                        print(f"进度: {filled_cells}/{total_cells}")
        
        print(f"✓ 已填充 {filled_cells} 个格子")


def main():
    """主函数"""
    # 示例：手动输入提示数字（根据实际游戏调整）
    # 如果不提供，将尝试自动识别（可能不准确）
    
    manual_hints = None  # 设置为None使用自动识别
    
    # 或者手动指定（以10x10为例）：
    # manual_hints = {
    #     'row_hints': [
    #         [2, 2], [1, 1, 1], [3, 3], [1, 1], [5],
    #         [7], [5], [3], [1], [1]
    #     ],
    #     'col_hints': [
    #         [2], [3, 1], [1, 1, 2], [4, 2], [7],
    #         [5], [3], [1], [2], [2]
    #     ]
    # }
    
    bot = NonogramBot()
    bot.run(manual_hints=manual_hints)


if __name__ == '__main__':
    main()