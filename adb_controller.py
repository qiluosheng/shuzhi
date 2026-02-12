import subprocess
import io
from PIL import Image
import time
from typing import Optional, Tuple
import config


class ADBController:
    """ADB控制器，用于与Android设备交互"""
    
    def __init__(self, device_id: Optional[str] = None):
        self.device_id = device_id or config.ADB_DEVICE_ID
        self._check_adb_connection()
    
    def _check_adb_connection(self):
        """检查ADB连接"""
        try:
            result = subprocess.run(['adb', 'devices'], 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=5)
            if 'device' not in result.stdout:
                raise ConnectionError("未检测到Android设备，请确保已连接并开启USB调试")
            print("✓ ADB连接成功")
        except FileNotFoundError:
            raise FileNotFoundError("未找到ADB命令，请安装Android SDK Platform Tools")
        except subprocess.TimeoutExpired:
            raise TimeoutError("ADB命令超时")
    
    def get_screenshot(self) -> Image.Image:
        """获取手机截图"""
        try:
            cmd = ['adb']
            if self.device_id:
                cmd.extend(['-s', self.device_id])
            cmd.extend(['exec-out', 'screencap', '-p'])
            
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            if result.returncode != 0:
                raise RuntimeError(f"截图失败: {result.stderr.decode()}")
            
            image = Image.open(io.BytesIO(result.stdout))
            print(f"✓ 截图成功: {image.size}")
            return image
        except Exception as e:
            raise RuntimeError(f"获取截图失败: {e}")
    
    def tap(self, x: int, y: int):
        """点击指定坐标"""
        cmd = ['adb']
        if self.device_id:
            cmd.extend(['-s', self.device_id])
        cmd.extend(['shell', 'input', 'tap', str(int(x)), str(int(y))])
        
        subprocess.run(cmd, timeout=5)
        time.sleep(config.TAP_DELAY)
    
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: int = 100):
        """滑动操作"""
        cmd = ['adb']
        if self.device_id:
            cmd.extend(['-s', self.device_id])
        cmd.extend(['shell', 'input', 'swipe', 
                   str(int(x1)), str(int(y1)), 
                   str(int(x2)), str(int(y2)), 
                   str(duration)])
        
        subprocess.run(cmd, timeout=5)