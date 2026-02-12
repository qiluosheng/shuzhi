# test_adb.py
from adb_controller import ADBController
import os

def run_test():
    print("=== ADB 控制器功能测试 ===")
    
    try:
        # 使用上下文管理器，运行完自动断开
        with ADBController() as adb:
            # 1. 测试截图
            print("测试 1: 正在获取截图...")
            img = adb.get_screenshot()
            
            if img:
                save_path = "debug_screenshot.png"
                img.save(save_path)
                print(f"✓ 截图成功！尺寸: {img.size}，已保存至: {os.path.abspath(save_path)}")
            else:
                print("❌ 截图失败")

            # 2. 测试点击 (点击屏幕中心)
            if img:
                mid_x, mid_y = img.size[0] // 2, img.size[1] // 2
                print(f"测试 2: 模拟点击屏幕中心 ({mid_x}, {mid_y})...")
                adb.tap(mid_x, mid_y)
                print("✓ 点击指令发送完毕")

    except Exception as e:
        print(f"测试过程中出现异常: {e}")

if __name__ == "__main__":
    run_test()