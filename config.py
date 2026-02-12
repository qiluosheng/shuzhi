# ADB配置
ADB_DEVICE_ID = None  # None表示自动检测，或指定设备ID

# 图像识别配置
OCR_LANG = 'en'  # 数字识别语言
GRID_COLOR_THRESHOLD = 200  # 网格线检测阈值
MIN_GRID_SIZE = 5  # 最小网格大小
MAX_GRID_SIZE = 20  # 最大网格大小

# 点击配置
TAP_DELAY = 0.05  # 点击间隔（秒）
SCREENSHOT_DELAY = 0.5  # 截图延迟（秒）

# 调试配置
DEBUG_MODE = True  # 是否显示调试信息
SAVE_DEBUG_IMAGES = True  # 是否保存调试图片

# WiFi调试配置
DEVICE_IP = '192.168.50.213'  # 修改为你的设备IP
DEVICE_PORT = 33911          # ADB端口

# 其他配置
TAP_DELAY = 0.1