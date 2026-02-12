<create path="nonogram_solver/README.md">
# 数织游戏自动求解器

自动识别并求解Android手机上的数织（Nonogram）游戏。

## 功能特性

- ✓ 自动识别游戏网格大小（支持5x5到20x20）
- ✓ 智能求解数织谜题
- ✓ 通过ADB自动填充答案
- ✓ 支持手动输入提示数字
- ✓ 调试模式显示详细信息

## 环境要求

- Python 3.8+
- Android设备（开启USB调试）
- ADB工具（Android SDK Platform Tools）

## 安装步骤

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 安装ADB工具：
   - Windows: 下载Android SDK Platform Tools
   - Mac: `brew install android-platform-tools`
   - Linux: `sudo apt install adb`

3. 连接Android设备：
   - 开启开发者选项和USB调试
   - 用USB连接电脑
   - 运行 `adb devices` 确认连接

## 使用方法

### 基础使用

```bash
python main.py
```

### 手动指定提示数字

编辑 `main.py`，设置 `manual_hints` 变量：

```python
manual_hints = {
    'row_hints': [
        [2, 2], [1, 1, 1], [3, 3], ...
    ],
    'col_hints': [
        [2], [3, 1], [1, 1, 2], ...
    ]
}
```

### 配置选项

编辑 `config.py` 调整参数：

- `TAP_DELAY`: 点击间隔时间
- `DEBUG_MODE`: 是否显示调试信息
- `GRID_COLOR_THRESHOLD`: 网格检测阈值

## 工作流程

1. 通过ADB获取手机截图
2. 识别游戏网格和提示数字
3. 使用逻辑推理+回溯算法求解
4. 自动点击填充答案

## 注意事项

- 确保游戏界面完整显示在屏幕上
- 首次使用建议手动输入提示数字
- 如果识别失败，可调整 `config.py` 中的参数
- 点击速度过快可能导致游戏响应不过来

## 故障排除

**ADB连接失败**
- 检查USB调试是否开启
- 运行 `adb devices` 查看设备列表
- 尝试 `adb kill-server` 后重新连接

**网格识别不准确**
- 调整 `GRID_COLOR_THRESHOLD` 参数
- 确保游戏界面清晰无遮挡
- 手动指定网格大小

**求解失败**
- 检查提示数字是否正确
- 确认游戏规则是否为标准数织
- 开启 `DEBUG_MODE` 查看详细日志

## 项目结构

```
nonogram_solver/
├── main.py              # 主程序
├── adb_controller.py    # ADB控制
├── image_processor.py   # 图像识别
├── solver.py           # 求解算法
├── config.py           # 配置文件
├── requirements.txt    # 依赖包
└── README.md          # 说明文档
```
</create>

好的，完整的数织游戏自动求解脚本已经创建完成！

## 快速开始

1. **安装依赖**：
```bash
cd nonogram_solver
pip install -r requirements.txt
```

2. **连接手机**：
   - 开启USB调试
   - 连接电脑，运行 `adb devices` 确认

3. **运行脚本**：
```bash
python main.py
```

## 重要提示

由于OCR识别数字可能不够准确，**强烈建议手动输入提示数字**。编辑 `main.py` 中的 `manual_hints` 变量：

```python
manual_hints = {
    'row_hints': [
        [你的行提示],  # 例如 [2, 2] 表示该行有2个、2个连续方块
        ...
    ],
    'col_hints': [
        [你的列提示],
        ...
    ]
}
```

根据你的截图，这是一个10x10的数织游戏，你需要：
1. 看顶部数字（列提示）
2. 看左侧数字（行提示）
3. 填入 `manual_hints` 中

脚本会自动完成识别网格、求解、点击填充的全部流程。