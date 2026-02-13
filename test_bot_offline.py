import os
import sys
import json
import numpy as np
from PIL import Image
from adb_controller import ADBController
from image_processor import NonogramImageProcessor
from solver import NonogramSolver
import config



class HintManager:
    """管理提示数据的本地持久化与人工修正"""
    FILE_PATH = "temp_hints.json"

    @classmethod
    def save_hints(cls, row_hints, col_hints):
        data = {
            "row_hints": row_hints,
            "col_hints": col_hints,
            "status": "pending_fix"  # 标记为待人工核对
        }
        with open(cls.FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        print(f"\n[!] 数据已导出至 {cls.FILE_PATH}")
        print("请手动打开该文件，核对并修改错误的数字，保存后重新运行脚本。")

    @classmethod
    def load_fixed_hints(cls):
        if os.path.exists(cls.FILE_PATH):
            with open(cls.FILE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data["row_hints"], data["col_hints"]
        return None, None

    @classmethod
    def clear(cls):
        if os.path.exists(cls.FILE_PATH):
            os.remove(cls.FILE_PATH)

class MockADB(ADBController):
    def __init__(self):
        self.device_id = "OFFLINE_MODE"
    def get_screenshot(self):
        return Image.open("debug_screenshot.png") # 匹配你上传的文件名
    def tap(self, x, y):
        print(f"   [模拟点击] -> ({x}, {y})")

def run_offline_test():
    print("=" * 60)
    print("      数织自动求解器 - 人机协作模式")
    print("=" * 60)

    adb = MockADB()
    processor = NonogramImageProcessor()
    
    # 1. 尝试加载之前人工修正过的数据
    row_hints, col_hints = HintManager.load_fixed_hints()
    image_data = None

    try:
        if row_hints is None:
            # 如果没有本地缓存，则执行图像识别
            print("\n[1/4] 未发现本地修正文件，执行图像识别...")
            screenshot = adb.get_screenshot()
            image_data = processor.process_image(screenshot)
            row_hints = image_data['row_hints']
            col_hints = image_data['col_hints']
        else:
            print("\n[1/4] 发现本地修正文件，跳过 OCR，直接加载提示数据...")
            # 依然需要识别一次图片来获取格子坐标，但不使用其识别出的数字
            screenshot = adb.get_screenshot()
            image_data = processor.process_image(screenshot)
        
        print(row_hints)

        # 2. 尝试初始化求解器并检查逻辑
        print("[2/4] 验证数据逻辑...")
        solver = NonogramSolver(row_hints, col_hints)
        
        # 如果走到这一步没报错，说明逻辑通过，开始求解
        solution = solver.solve()
        print("✓ 逻辑校验通过！正在生成方案...")

        # 3. 可视化并模拟点击
        solver.visualize_solution("test_result_vis.png")
        
        print("\n[3/4] 模拟点击输出...")
        cell_positions = image_data['cell_positions']
        for r in range(len(solution)):
            for c in range(len(solution[0])):
                if solution[r][c] == 1:
                    x, y = cell_positions[r][c]
                    adb.tap(x, y)

        print("\n[4/4] 游戏完成！清理临时数据...")
        HintManager.clear() # 成功后删除临时文件
        print("=" * 60)

    except ValueError as ve:
        print(f"\n❌ 数据逻辑错误: {ve}")
        # 只有在识别结果出错且 image_data 存在时才保存
        if image_data:
            HintManager.save_hints(row_hints, col_hints)
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ 运行异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_offline_test()