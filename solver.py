"""数织游戏求解算法"""
from typing import List, Tuple, Optional
import numpy as np
import config


class NonogramSolver:
    """数织游戏求解器"""
    
    def __init__(self, row_hints: List[List[int]], col_hints: List[List[int]]):
        self.row_hints = row_hints
        self.col_hints = col_hints
        self.size = len(row_hints)
        self.grid = np.full((self.size, self.size), -1)  # -1:未知, 0:空, 1:填充
    
    def solve(self) -> np.ndarray:
        """求解数织谜题"""
        if config.DEBUG_MODE:
            print(f"开始求解 {self.size}x{self.size} 数织谜题...")
        
        max_iterations = 100
        iteration = 0
        
        while iteration < max_iterations:
            changed = False
            
            # 处理每一行
            for i in range(self.size):
                if self._solve_line(self.grid[i], self.row_hints[i]):
                    changed = True
            
            # 处理每一列
            for j in range(self.size):
                col = self.grid[:, j]
                if self._solve_line(col, self.col_hints[j]):
                    changed = True
                    self.grid[:, j] = col
            
            iteration += 1
            
            # 检查是否完成
            if not changed:
                break
            
            if np.all(self.grid != -1):
                break
        
        # 如果还有未确定的格子，使用回溯法
        if np.any(self.grid == -1):
            if config.DEBUG_MODE:
                print("使用回溯法完成求解...")
            self._backtrack()
        
        if config.DEBUG_MODE:
            print(f"✓ 求解完成，迭代次数: {iteration}")
            self._print_grid()
        
        return self.grid
    
    def _solve_line(self, line: np.ndarray, hint: List[int]) -> bool:
        """求解单行/列"""
        possibilities = self._generate_possibilities(len(line), hint)
        
        # 过滤与当前状态不符的可能性
        valid_possibilities = []
        for poss in possibilities:
            if self._is_compatible(line, poss):
                valid_possibilities.append(poss)
        
        if not valid_possibilities:
            return False
        
        # 找出所有可能性中确定的格子
        changed = False
        for i in range(len(line)):
            if line[i] == -1:
                values = [poss[i] for poss in valid_possibilities]
                if all(v == values[0] for v in values):
                    line[i] = values[0]
                    changed = True
        
        return changed
    
    def _generate_possibilities(self, length: int, hint: List[int]) -> List[List[int]]:
        """生成某行/列的所有可能解"""
        if not hint or hint == [0]:
            return [[0] * length]
        
        possibilities = []
        
        def backtrack(pos: int, hint_idx: int, current: List[int]):
            if hint_idx == len(hint):
                possibilities.append(current + [0] * (length - pos))
                return
            
            block_size = hint[hint_idx]
            remaining_blocks = len(hint) - hint_idx - 1
            min_space_needed = sum(hint[hint_idx + 1:]) + remaining_blocks
            
            for start in range(pos, length - block_size - min_space_needed + 1):
                new_current = current + [0] * (start - pos) + [1] * block_size
                if hint_idx < len(hint) - 1:
                    new_current.append(0)
                    backtrack(start + block_size + 1, hint_idx + 1, new_current)
                else:
                    backtrack(start + block_size, hint_idx + 1, new_current)
        
        backtrack(0, 0, [])
        return possibilities
    
    def _is_compatible(self, line: np.ndarray, possibility: List[int]) -> bool:
        """检查可能性是否与当前行状态兼容"""
        for i in range(len(line)):
            if line[i] != -1 and line[i] != possibility[i]:
                return False
        return True
    
    def _backtrack(self) -> bool:
        """回溯法填充剩余格子"""
        # 找到第一个未确定的格子
        for i in range(self.size):
            for j in range(self.size):
                if self.grid[i][j] == -1:
                    for value in [0, 1]:
                        self.grid[i][j] = value
                        if self._is_valid() and self._backtrack():
                            return True
                        self.grid[i][j] = -1
                    return False
        return True
    
    def _is_valid(self) -> bool:
        """检查当前网格状态是否有效"""
        # 检查行
        for i in range(self.size):
            if not self._check_line(self.grid[i], self.row_hints[i]):
                return False
        
        # 检查列
        for j in range(self.size):
            if not self._check_line(self.grid[:, j], self.col_hints[j]):
                return False
        
        return True
    
    def _check_line(self, line: np.ndarray, hint: List[int]) -> bool:
        """检查行/列是否符合提示"""
        if -1 in line:
            return True  # 还有未确定的格子，暂时认为有效
        
        blocks = []
        current_block = 0
        
        for cell in line:
            if cell == 1:
                current_block += 1
            elif current_block > 0:
                blocks.append(current_block)
                current_block = 0
        
        if current_block > 0:
            blocks.append(current_block)
        
        return blocks == hint or (not blocks and hint == [0])
    
    def _print_grid(self):
        """打印网格（调试用）"""
        print("\n当前网格状态:")
        for row in self.grid:
            print(' '.join(['■' if cell == 1 else '□' if cell == 0 else '?' for cell in row]))
        print()