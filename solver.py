import numpy as np
from typing import List, Optional
import matplotlib.pyplot as plt
import config

class NonogramSolver:
    def __init__(self, row_hints: List[List[int]], col_hints: List[List[int]]):
        self.row_hints = row_hints
        self.col_hints = col_hints
        self.rows = len(row_hints)
        self.cols = len(col_hints)
        self.grid = np.full((self.rows, self.cols), -1)  # -1:未知, 0:空, 1:填

        # 1. 合法性检查
        if not self._is_data_valid():
            raise ValueError("❌ 数据不匹配：行提示总和与列提示总和不一致。")

        # 2. 预计算所有可能的排列 (这里定义了之前缺失的方法)
        print("正在计算排列可能性...")
        self.row_perms = [self._get_permutations(self.cols, h) for h in row_hints]
        self.col_perms = [self._get_permutations(self.rows, h) for h in col_hints]

    def _is_data_valid(self) -> bool:
        """检查行总数和列总数是否相等"""
        sum_rows = sum(sum(h) for h in self.row_hints)
        sum_cols = sum(sum(h) for h in self.col_hints)
        return sum_rows == sum_cols

    def _get_permutations(self, length: int, blocks: List[int]) -> List[np.ndarray]:
        """核心方法：生成一行所有符合提示的 0/1 排列"""
        if not blocks or blocks == [0]:
            return [np.zeros(length, dtype=int)]

        memo = {}

        def generate(block_idx, rem_len):
            key = (block_idx, rem_len)
            if key in memo: return memo[key]

            # 如果所有块都放完了，剩下全补0
            if block_idx == len(blocks):
                return [np.zeros(rem_len, dtype=int)]

            res = []
            block = blocks[block_idx]
            # 计算后面剩下的块至少需要的空间
            min_needed_later = sum(blocks[block_idx+1:]) + (len(blocks) - block_idx - 1)
            
            # 尝试在每一个可能的起点放置当前块
            for start in range(rem_len - min_needed_later - block + 1):
                # 构造当前的前缀: start个0 + block个1
                prefix = np.zeros(start + block, dtype=int)
                prefix[start:] = 1
                
                # 如果不是最后一块，后面必须跟至少一个0
                if block_idx < len(blocks) - 1:
                    prefix = np.append(prefix, 0)
                    for suffix in generate(block_idx + 1, rem_len - len(prefix)):
                        res.append(np.concatenate([prefix, suffix]))
                else:
                    # 最后一块，直接递归处理剩余长度
                    for suffix in generate(block_idx + 1, rem_len - len(prefix)):
                        res.append(np.concatenate([prefix, suffix]))
            
            memo[key] = res
            return res

        return generate(0, length)

    def solve(self) -> np.ndarray:
        """求解主循环"""
        changed = True
        iteration = 0
        while changed:
            changed = False
            # 检查行
            for r in range(self.rows):
                changed |= self._reduce_perms(r, is_row=True)
            # 检查列
            for c in range(self.cols):
                changed |= self._reduce_perms(c, is_row=False)
            
            iteration += 1
            if np.all(self.grid != -1): break
            if iteration > 100: break # 防止死循环

        # 如果推不动了，尝试简单的回溯 (此处逻辑可根据需要扩展)
        return self.grid

    def _reduce_perms(self, idx: int, is_row: bool) -> bool:
        """根据当前 grid 状态过滤掉不可能的排列，并寻找必填项"""
        perms = self.row_perms[idx] if is_row else self.col_perms[idx]
        current_line = self.grid[idx, :] if is_row else self.grid[:, idx]

        # 过滤
        new_perms = [p for p in perms if all((current_line[i] == -1 or current_line[i] == p[i]) for i in range(len(p)))]
        
        if not new_perms: return False
        
        if is_row: self.row_perms[idx] = new_perms
        else: self.col_perms[idx] = new_perms

        # 找交集
        changed = False
        stacked = np.array(new_perms)
        common_filled = np.all(stacked == 1, axis=0)
        common_empty = np.all(stacked == 0, axis=0)

        for i in range(len(current_line)):
            if current_line[i] == -1:
                if common_filled[i]:
                    current_line[i] = 1
                    changed = True
                elif common_empty[i]:
                    current_line[i] = 0
                    changed = True
        return changed

    def visualize_solution(self, save_path: str = "solution_vis.png"):
        """可视化"""
        plt.figure(figsize=(6, 6))
        # 将 -1 显示为灰色 (0.5)，0显示为白色，1显示为黑色
        display_grid = self.grid.copy().astype(float)
        display_grid[display_grid == -1] = 0.5
        
        plt.imshow(display_grid, cmap='gray_r', interpolation='nearest')
        plt.grid(which='major', color='black', linestyle='-', linewidth=1)
        # 设置刻度在格子上
        plt.xticks(np.arange(-.5, self.cols, 1), [])
        plt.yticks(np.arange(-.5, self.rows, 1), [])
        plt.title("Nonogram Solver Result")
        plt.savefig(save_path)
        plt.close()