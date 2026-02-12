import sys
import os
import json
from pathlib import Path

from adb_controller import ADBController
from image_processor import NonogramImageProcessor
from solver import NonogramSolver
import config

class NonogramBot:
    """数织游戏自动求解机器人 - 主逻辑控制类"""
    
    def __init__(self):
        # 1. 初始化 ADB 控制器（会自动处理线连或无线连接）
        try:
            self.adb = ADBController()
        except Exception as e:
            print(f"❌ ADB 初始化失败: {e}")
            sys.exit(1)
            
        self.processor = NonogramImageProcessor()
        self.temp_hint_file = "temp_hints.json"

    def _load_manual_hints(self):
        """尝试加载人工修正后的提示数据"""
        if os.path.exists(self.temp_hint_file):
            with open(self.temp_hint_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("row_hints"), data.get("col_hints")
        return None, None

    def _save_for_manual_fix(self, row_hints, col_hints):
        """保存识别结果供人工修正"""
        data = {
            "row_hints": row_hints,
            "col_hints": col_hints,
            "description": "请对照游戏截图修正数字，确保行总和等于列总和后保存重新运行"
        }
        with open(self.temp_hint_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"\n[!] 提示：数据校验未通过，识别结果已导出至: {self.temp_hint_file}")
        print("请手动修正该文件后，再次运行本程序。")

    def run(self):
        """运行主循环"""
        try:
            print("=" * 50)
            print("🚀 数织自动助手启动")
            print("=" * 50)

            # 1. 获取最新截图
            print("\n[1/4] 正在获取游戏画面...")
            screenshot = self.adb.get_screenshot()
            if screenshot is None:
                raise RuntimeError("获取截图失败，请检查 ADB 连接或手机权限")

            # 2. 图像分析
            print("\n[2/4] 分析游戏布局与数字...")
            image_data = self.processor.process_image(screenshot)
            
            # 优先检查是否存在人工修正文件
            fixed_rows, fixed_cols = self._load_manual_hints()
            if fixed_rows:
                print("✓ 发现本地修正数据，跳过识别结果")
                row_hints, col_hints = fixed_rows, fixed_cols
            else:
                row_hints, col_hints = image_data['row_hints'], image_data['col_hints']

            # 3. 求解谜题 (带逻辑校验)
            print("\n[3/4] 正在计算数学解...")
            try:
                solver = NonogramSolver(row_hints, col_hints)
                solution = solver.solve()
                
                # 可视化结果（调试用）
                solver.visualize_solution("current_solution.png")
                print("✓ 求解成功！生成的解已保存至 current_solution.png")
                
                # 求解成功，如果有临时文件则清理
                if os.path.exists(self.temp_hint_file):
                    os.remove(self.temp_hint_file)

            except ValueError as ve:
                # 捕获 Solver 抛出的“数据不匹配”错误
                print(f"\n❌ 算法校验失败: {ve}")
                if not fixed_rows: # 如果是第一次识别出错，保存文件供修正
                    self._save_for_manual_fix(row_hints, col_hints)
                return

            # 4. 执行模拟填充
            print("\n[4/4] 正在将结果填入手机...")
            self._execute_filling(solution, image_data['cell_positions'])

            print("\n" + "=" * 50)
            print("✨ 任务完成！")
            print("=" * 50)

        except KeyboardInterrupt:
            print("\n👋 用户手动停止")
        except Exception as e:
            print(f"\n❌ 运行异常: {e}")
            if config.DEBUG_MODE:
                import traceback
                traceback.print_exc()

    def _execute_filling(self, solution, cell_positions):
        """将矩阵解转化为点击流"""
        rows, cols = solution.shape
        total_steps = np.sum(solution == 1)
        current_step = 0

        for r in range(rows):
            for c in range(cols):
                if solution[r][c] == 1:
                    x, y = cell_positions[r][c]
                    self.adb.tap(x, y)
                    current_step += 1
                    if current_step % 10 == 0:
                        print(f"进度: {current_step}/{total_steps}")
        print(f"✓ 已填充 {current_step} 个坐标点")

def main():
    bot = NonogramBot()
    bot.run()

if __name__ == '__main__':
    main()