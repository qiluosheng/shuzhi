import subprocess
import io
import time
from PIL import Image
from typing import Optional
import config

class ADBController:
    def __init__(self, device_ip: Optional[str] = None, device_port: Optional[int] = None):
        # 初始化基础参数
        self.ip = device_ip or getattr(config, 'DEVICE_IP', None)
        self.port = device_port or getattr(config, 'DEVICE_PORT', 5555)
        self.target_wifi_addr = f"{self.ip}:{self.port}"
        self.device_id = None
        
        # 1. 首先检查环境
        self._check_adb_installed()
        # 2. 尝试寻找或建立连接
        self._initialize_connection()

    def _check_adb_installed(self):
        """检查系统是否安装了 ADB"""
        try:
            # 执行 adb version 检查环境
            result = subprocess.run(['adb', 'version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✓ ADB 环境检查通过")
            else:
                raise RuntimeError("ADB 命令返回异常")
        except (FileNotFoundError, subprocess.SubprocessError):
            raise FileNotFoundError("❌ 未找到 ADB 工具，请确保它在系统环境变量 PATH 中。")

    def _get_online_devices(self) -> list:
        """获取当前状态为 'device' 的所有序列号"""
        try:
            res = subprocess.run(['adb', 'devices'], capture_output=True, text=True, timeout=5)
            lines = res.stdout.strip().split('\n')[1:]
            return [line.split('\t')[0] for line in lines if '\tdevice' in line]
        except Exception:
            return []

    def _initialize_connection(self):
        """自动寻找可用设备：优先当前在线设备，其次尝试无线连接"""
        online_devices = self._get_online_devices()
        
        if online_devices:
            # 逻辑：如果指定了 WiFi 地址且它已在线，优先使用它；否则使用列表中第一个
            if self.target_wifi_addr in online_devices:
                self.device_id = self.target_wifi_addr
                print(f"✓ 已识别无线连接: {self.device_id}")
            else:
                self.device_id = online_devices[0]
                print(f"✓ 已识别在线设备 (有线/模拟器): {self.device_id}")
            return

        # 如果没有设备在线，尝试根据 config 连接
        if self.ip:
            if self._connect_wifi():
                self.device_id = self.target_wifi_addr
            else:
                print(f"❌ 尝试连接 {self.target_wifi_addr} 失败")
        
        if not self.device_id:
            raise ConnectionError("❌ 无法连接到任何 Android 设备，请检查线缆或无线调试开关。")

    def _connect_wifi(self):
        """执行 adb connect"""
        print(f"正在尝试无线连接至 {self.target_wifi_addr}...")
        try:
            res = subprocess.run(['adb', 'connect', self.target_wifi_addr], capture_output=True, text=True, timeout=10)
            return 'connected' in res.stdout.lower()
        except Exception:
            return False

    def _run_cmd(self, args: list, is_binary: bool = False):
        """统一执行 adb 命令"""
        if not self.device_id:
            raise RuntimeError("无有效设备连接，无法执行命令")

        full_cmd = ['adb', '-s', self.device_id] + args
        result = subprocess.run(
            full_cmd, 
            capture_output=True, 
            text=not is_binary,
            encoding=None if is_binary else 'utf-8',
            errors='ignore'
        )
        return result

    def get_screenshot(self) -> Optional[Image.Image]:
        """使用 exec-out 模式获取截图，避开 Windows 换行符损坏问题"""
        try:
            # 1. 使用 exec-out 直接输出原始二进制流
            # 注意：exec-out screencap -p 是获取二进制图片数据的最稳妥方式
            cmd = ['adb']
            if self.device_id:
                cmd.extend(['-s', self.device_id])
            cmd.extend(['exec-out', 'screencap', '-p'])

            # 2. 强制使用二进制模式读取，绝不处理文本
            import os
            creation_flags = 0x08000000 if os.name == 'nt' else 0
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=False,  # 核心：必须为 False
                creationflags=creation_flags,
                timeout=15
            )

            if result.returncode != 0 or not result.stdout:
                print(f"❌ 截图失败: {result.stderr.decode(errors='ignore')}")
                return None

            # 3. 检查 PNG 文件头 (PNG 开头应该是 \x89PNG)
            # 如果这一步报错，说明数据流被篡改了
            raw_data = result.stdout
            if not raw_data.startswith(b'\x89PNG'):
                # 最后的兜底尝试：如果发现数据中包含 \r\n，尝试过滤
                # 但在 exec-out 模式下通常不需要这一步
                raw_data = raw_data.replace(b'\r\n', b'\n')

            return Image.open(io.BytesIO(raw_data))

        except Exception as e:
            print(f"❌ 获取截图异常: {e}")
            return None

    def tap(self, x: int, y: int):
        """模拟点击"""
        self._run_cmd(['shell', 'input', 'tap', str(int(x)), str(int(y))])
        time.sleep(getattr(config, 'TAP_DELAY', 0.5))

    def disconnect(self):
        """如果是无线连接，断开它"""
        if self.device_id and ':' in self.device_id:
            subprocess.run(['adb', 'disconnect', self.device_id], capture_output=True)
            print(f"已断开无线连接: {self.device_id}")

    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, exc_tb): pass