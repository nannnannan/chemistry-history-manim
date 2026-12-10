# -*- coding: utf-8 -*-
"""plan_utils.py — 幕边界自动排布（动态规划）。

把各幕时长分配到歌曲时间轴上：切点只能取自该曲的小节线（强拍），
目标是让各幕的提速倍率尽可能一致（最小化与平均倍率的平方偏差）。
"""

from __future__ import annotations


def auto_boundaries(durations: list, downbeats: list, song_len: float, start: float = 0.0) -> list:
    """返回长度 = len(durations) + 1 的边界列表（首为 start，末为 song_len）。"""
    total = sum(durations)
    f_avg = total / (song_len - start)
    points = [start] + sorted(b for b in downbeats if start < b < song_len) + [song_len]
    m = len(points)
    n = len(durations)
    inf = float("inf")
    best = [[inf] * m for _ in range(n)]
    prev = [[-1] * m for _ in range(n)]
    for q in range(1, m):
        span = points[q] - points[0]
        if span > 0:
            best[0][q] = (durations[0] / span - f_avg) ** 2
    for i in range(1, n):
        for q in range(i + 1, m):
            for p in range(i, q):
                if best[i - 1][p] == inf:
                    continue
                span = points[q] - points[p]
                if span <= 0:
                    continue
                cost = best[i - 1][p] + (durations[i] / span - f_avg) ** 2
                if cost < best[i][q]:
                    best[i][q] = cost
                    prev[i][q] = p
    q = m - 1
    idx = [q]
    for i in range(n - 1, 0, -1):
        q = prev[i][q]
        idx.append(q)
    idx.append(0)  # 首幕之前的边界就是起点（prev[0] 未设置）
    idx.reverse()
    return [points[i] for i in idx]


if __name__ == "__main__":
    d = [30.13, 27.73, 22.0, 22.0, 22.0, 31.27, 19.0, 35.33]
    db = [2.66 + 2.6667 * i for i in range(82)]
    b = auto_boundaries(d, db, 221.33, 0.0)
    print("边界:", [round(x, 2) for x in b])
    print("倍率:", [round(dd / (b[i + 1] - b[i]), 3) for i, dd in enumerate(d)])
    print("平均:", round(sum(d) / 221.33, 3))
