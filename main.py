import sys
import os
import json
import time
from pathlib import Path
import numpy as np

from adb_controller import ADBController
from image_processor import NonogramImageProcessor
from solver import NonogramSolver
import config

class NonogramBot:
    """数织游戏自动求解机器人 - 增强版"""
    
    def __init__(self):
        try:
            self.adb = ADBController()
        except Exception as e:
            print(f"❌ ADB 初始化失败: {e}")
            sys.exit(1)
            
        self.processor = NonogramImageProcessor()
        self.temp_hint_file = "temp_hints.json"
        self.raw_screenshot_path = "debug_screenshot.png"

    def _load_manual_hints(self):
        """尝试加载人工修正后的提示数据"""
        if os.path.exists(self.temp_hint_file):
            with open(self.temp_hint_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 额外检查：如果加载的数据全是0，则视为无效，强制重新触发流程
                rows = data.get("row_hints", [])
                cols = data.get("col_hints", [])
                if self._is_all_zeros(rows) and self._is_all_zeros(cols):
                    return None, None
                return rows, cols
        return None, None

    def _is_all_zeros(self, hints: list) -> bool:
        """检查提示列表是否全部为 [0] 或空"""
        if not hints: return True
        return all(h == [0] or not h for h in hints)

    def _save_for_manual_fix(self, row_hints, col_hints):
        """保存识别结果供人工修正，排除全零结果"""
        # 核心逻辑：如果识别出的行和列全是0，说明 ROI 切割或 OCR 彻底失败
        if self._is_all_zeros(row_hints) and self._is_all_zeros(col_hints):
            print("\n⚠️ 警报：识图结果全部为0，请检查 image_processor 的网格检测逻辑！")
            print(f"请对照 {self.raw_screenshot_path} 检查游戏是否已经加载完成。")
            return

        data = {
            "row_hints": row_hints,
            "col_hints": col_hints,
            "description": "请对照 debug_screenshot.jpg 修正数字，确保行总和等于列总和"
        }
        with open(self.temp_hint_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"\n[!] 识别完成，已导出待修正数据至: {self.temp_hint_file}")
        print(f"请参考原始截图: {self.raw_screenshot_path}")

    def run(self):
        try:
            print("=" * 50)
            print("🚀 数织自动助手 (离线人工辅助版) 运行中")
            print("=" * 50)

            # 1. 获取并保存原始截图
            print("\n[1/4] 获取最新游戏画面...")
            screenshot = self.adb.get_screenshot()
            if screenshot is None:
                raise RuntimeError("获取截图失败")
            
            # 实时保存截图，方便对比
            screenshot.save(self.raw_screenshot_path)
            print(f"✓ 原始截图已保存至: {self.raw_screenshot_path}")

            # 2. 图像分析
            print("\n[2/4] 分析游戏布局...")
            image_data = self.processor.process_image(screenshot)
            
            # 加载本地修正数据
            fixed_rows, fixed_cols = self._load_manual_hints()
            
            if fixed_rows:
                print("✓ 使用本地 temp_hints.json 中的修正数据")
                row_hints, col_hints = fixed_rows, fixed_cols
            else:
                row_hints, col_hints = image_data['row_hints'], image_data['col_hints']


            print(row_hints)

            # 3. 求解谜题
            print("\n[3/4] 计算逻辑解...")
            try:
                # 这一步会触发 Solver 内的 sum_rows == sum_cols 校验
                solver = NonogramSolver(row_hints, col_hints)
                solution = solver.solve()
                
                solver.visualize_solution("current_solution.png")
                print("✓ 求解成功！预览图: current_solution.png")
                
                # 成功后清理临时文件
                if os.path.exists(self.temp_hint_file):
                    os.remove(self.temp_hint_file)

            except ValueError as ve:
                print(f"\n❌ 数据逻辑不通过: {ve}")
                # 只有在没有手动修正文件时，才保存识别出的初始 hints
                if not fixed_rows:
                    self._save_for_manual_fix(row_hints, col_hints)
                return

            # 4. 自动填充
            print("\n[4/4] 自动填充中...")
            self._execute_filling(solution, image_data['cell_positions'])

            print("\n" + "=" * 50)
            print("✨ 当前关卡处理完毕！")
            print("=" * 50)

        except Exception as e:
            print(f"\n❌ 发生异常: {e}")
            if config.DEBUG_MODE:
                import traceback
                traceback.print_exc()

    def _execute_filling(self, solution, cell_positions):
        """执行 ADB 点击流程"""
        rows, cols = solution.shape
        fill_coords = [(r, c) for r in range(rows) for c in range(cols) if solution[r][c] == 1]
        
        for i, (r, c) in enumerate(fill_coords):
            x, y = cell_positions[r][c]
            self.adb.tap(x, y)
            if (i + 1) % 10 == 0:
                print(f"进度: {i+1}/{len(fill_coords)}")

def main():
    bot = NonogramBot()
    bot.run()

if __name__ == '__main__':
    main()