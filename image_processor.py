"""图像识别处理模块"""
import cv2
import numpy as np
from PIL import Image
from typing import Tuple, List, Dict
import config


class NonogramImageProcessor:
    """数织游戏图像处理器"""
    
    def __init__(self):
        self.grid_size = None
        self.cell_size = None
        self.grid_origin = None
    
    def process_image(self, image: Image.Image) -> Dict:
        """处理图像，提取所有必要信息"""
        # 转换为OpenCV格式
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # 检测网格
        grid_info = self._detect_grid(gray, img_array)
        
        # 提取数字提示
        hints = self._extract_hints(gray, grid_info)
        
        result = {
            'grid_size': grid_info['size'],
            'cell_positions': grid_info['cell_positions'],
            'row_hints': hints['row_hints'],
            'col_hints': hints['col_hints'],
            'grid_origin': grid_info['origin'],
            'cell_size': grid_info['cell_size']
        }
        
        if config.DEBUG_MODE:
            print(f"✓ 网格大小: {result['grid_size']}x{result['grid_size']}")
            print(f"✓ 格子大小: {result['cell_size']}px")
            print(f"✓ 网格起点: {result['grid_origin']}")
        
        return result
    
    def _detect_grid(self, gray: np.ndarray, color_img: np.ndarray) -> Dict:
        """检测游戏网格"""
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 检测直线
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 
                               threshold=100, 
                               minLineLength=100, 
                               maxLineGap=10)
        
        if lines is None:
            raise ValueError("未检测到网格线")
        
        # 分离水平和垂直线
        h_lines = []
        v_lines = []
        
        for line in lines:
            x1, y1, x2, y2 = line[0]
            if abs(y2 - y1) < 10:  # 水平线
                h_lines.append((y1 + y2) // 2)
            elif abs(x2 - x1) < 10:  # 垂直线
                v_lines.append((x1 + x2) // 2)
        
        # 去重并排序
        h_lines = sorted(list(set(h_lines)))
        v_lines = sorted(list(set(v_lines)))
        
        # 过滤相近的线
        h_lines = self._filter_close_lines(h_lines)
        v_lines = self._filter_close_lines(v_lines)
        
        # 确定网格大小
        grid_size = min(len(h_lines) - 1, len(v_lines) - 1)
        
        if grid_size < config.MIN_GRID_SIZE or grid_size > config.MAX_GRID_SIZE:
            # 如果检测失败，尝试使用固定10x10
            grid_size = 10
            print(f"⚠ 网格检测异常，使用默认大小: {grid_size}x{grid_size}")
        
        # 计算格子位置
        cell_size = (h_lines[1] - h_lines[0] + v_lines[1] - v_lines[0]) // 2
        origin = (v_lines[0], h_lines[0])
        
        cell_positions = []
        for i in range(grid_size):
            row = []
            for j in range(grid_size):
                center_x = v_lines[j] + cell_size // 2
                center_y = h_lines[i] + cell_size // 2
                row.append((center_x, center_y))
            cell_positions.append(row)
        
        return {
            'size': grid_size,
            'cell_positions': cell_positions,
            'origin': origin,
            'cell_size': cell_size,
            'h_lines': h_lines[:grid_size+1],
            'v_lines': v_lines[:grid_size+1]
        }
    
    def _filter_close_lines(self, lines: List[int], threshold: int = 20) -> List[int]:
        """过滤距离过近的线"""
        if not lines:
            return []
        
        filtered = [lines[0]]
        for line in lines[1:]:
            if line - filtered[-1] > threshold:
                filtered.append(line)
        
        return filtered
    
    def _extract_hints(self, gray: np.ndarray, grid_info: Dict) -> Dict:
        """提取数字提示（简化版本，从图像特征推断）"""
        # 由于OCR可能不稳定，这里提供一个基于图像的简化实现
        # 实际使用时，建议手动输入或使用更可靠的OCR
        
        grid_size = grid_info['size']
        
        # 这里返回示例数据，实际应该从图像中识别
        # 用户需要根据实际情况调整或手动输入
        row_hints = [[5] for _ in range(grid_size)]  # 占位符
        col_hints = [[5] for _ in range(grid_size)]  # 占位符
        
        print("⚠ 提示：当前使用占位符数字，请在solver.py中手动设置正确的提示数字")
        
        return {
            'row_hints': row_hints,
            'col_hints': col_hints
        }