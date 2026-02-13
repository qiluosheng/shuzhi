#重新帮我优化这个程序使用PaddleOCR 3.0以上的版本
import cv2
import numpy as np
import os
import re
import logging
from PIL import Image
from typing import List, Dict
from paddleocr import PaddleOCR

os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'
os.environ['GLOG_minloglevel'] = '3'

class NonogramImageProcessor:
    def __init__(self):
        try:
            self.ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
        except Exception:
            self.ocr = PaddleOCR(lang='en')
        # logging.getLogger("ppocr").setLevel(logging.WARNING)

    def process_image(self, image: Image.Image) -> Dict:
        img_rgb = image.convert('RGB')
        img_bgr = cv2.cvtColor(np.array(img_rgb), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        # 1. 动态检测网格区域及规模
        print("动态检测网格区域及规模")
        grid_info = self._detect_grid_hough(gray)
        grid_size = grid_info['size']
        print(f"检测到网格规模: {grid_size}x{grid_size}")
        
        # 2. 识别提示数字
        hints = self._extract_hints_with_ocr(gray, grid_info)
        
        return {
            'grid_size': grid_info['size'],
            'cell_positions': grid_info['cell_positions'],
            'row_hints': hints['row_hints'],
            'col_hints': hints['col_hints'],
            'rect': grid_info['rect'],
            'cell_size': grid_info['cell_size']
        }

    def _detect_grid_hough(self, gray: np.ndarray) -> Dict:
        """使用霍夫变换精准定位网格线并计算规模"""
        # 预处理：边缘检测
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # 锁定大方框（棋盘主体）
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        max_area = 0
        grid_rect = None
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if 0.8 < w/h < 1.2 and w > gray.shape[1] * 0.5:
                if w*h > max_area:
                    max_area = w*h
                    grid_rect = (x, y, w, h)
        
        # 保底定位
        if not grid_rect:
            h, w = gray.shape
            grid_rect = (int(w*0.09), int(h*0.39), int(w*0.82), int(w*0.82))
            
        gx, gy, gw, gh = grid_rect
        roi_edges = edges[gy:gy+gh, gx:gx+gw]
        
        # 霍夫直线检测：检测水平线
        # param1: 距离分辨率, param2: 角度分辨率, param3: 阈值
        lines = cv2.HoughLinesP(roi_edges, 1, np.pi/180, threshold=int(gw/3), 
                                minLineLength=int(gw/2), maxLineGap=10)
        
        horizontal_y = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                if abs(y1 - y2) < 5: # 水平线
                    horizontal_y.append(y1)
        
        # 聚类并计算间距
        horizontal_y.sort()
        if len(horizontal_y) > 2:
            # 过滤掉靠得太近的重复线条
            unique_y = [horizontal_y[0]]
            for i in range(1, len(horizontal_y)):
                if horizontal_y[i] - unique_y[-1] > 10:
                    unique_y.append(horizontal_y[i])
            
            # 计算平均间距
            gaps = np.diff(unique_y)
            avg_gap = np.median(gaps)
            # 规模 = 区域总高度 / 平均间距
            estimated_size = round(gh / avg_gap)
        else:
            estimated_size = 10 # 彻底失败时的保底
            
        # 强制修正到数织标准尺寸: 5, 10, 15, 20
        size = 10
        for s in [5, 10, 15, 20]:
            if abs(estimated_size - s) <= 2:
                size = s
                break

        cs = gw / size
        cell_positions = [[(int(gx+(j+0.5)*cs), int(gy+(i+0.5)*cs)) 
                          for j in range(size)] for i in range(size)]
        
        return {
            'size': size,
            'rect': grid_rect,
            'cell_size': int(cs),
            'cell_positions': cell_positions
        }

    def _extract_hints_with_ocr(self, gray: np.ndarray, grid_info: Dict) -> Dict:
        """区域切割识别"""
        gx, gy, gw, gh = grid_info['rect']
        size = grid_info['size']
        cs = grid_info['cell_size']
        
        row_hints = []
        col_hints = []

        # 行识别 (左侧)
        for i in range(size):
            y_s, y_e = gy + int(i*gh/size), gy + int((i+1)*gh/size)
            strip = gray[y_s:y_e, max(0, gx-int(cs*2.8)):gx]
            row_hints.append(self._ocr_strip(strip, size))

        # 列识别 (上方)
        for j in range(size):
            x_s, x_e = gx + int(j*gw/size), gx + int((j+1)*gw/size)
            strip = gray[max(0, gy-int(cs*3.8)):gy, x_s:x_e]
            strip = cv2.rotate(strip, cv2.ROTATE_90_CLOCKWISE)
            col_hints.append(self._ocr_strip(strip, size))

        return {'row_hints': row_hints, 'col_hints': col_hints}

    def _ocr_strip(self, strip: np.ndarray, grid_size: int) -> List[int]:
        """增强识别"""
        print("增强识别")
        _, bin_img = cv2.threshold(strip, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        pad = 10
        bin_img = cv2.copyMakeBorder(bin_img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=255)
        img_input = cv2.cvtColor(bin_img, cv2.COLOR_GRAY2RGB)
        res = self.ocr.ocr(img_input)
        # try:
        #     res = self.ocr(img_input, cls=False)
        # except:
        #     return [0]

        found = []
        if res and res[0]:
            # 必须按坐标排序，防止 OCR 乱序返回
            res[0].sort(key=lambda x: x[0][0][0])
            for line in res[0]:
                text = line[1][0] # OCR 识别出的原始文本
                confidence = line[1][1] # 识别置信度
                
                # --- 核心调试打印 ---
                print(f"  [OCR Raw] 文本: '{text}' | 置信度: {confidence:.2f}")
                nums = re.findall(r'\d+', text)
                for n in nums:
                    val = int(n)
                    if val > grid_size and val != 10: # 处理粘连，排除 10
                        found.extend([int(d) for d in n])
                    else:
                        found.append(val)
        # --- 最终识别结果打印 ---
        print(f"  [Result] 识别到的数字列表: {found if found else [0]}")
        return found if found else [0]