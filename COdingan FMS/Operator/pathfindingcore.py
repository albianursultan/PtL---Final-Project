# ==========================================
# FILE: pathfinding_core.py
# FUNGSI: Algoritma A* untuk pencarian rute
# ==========================================
import numpy as np
import heapq
import pandas as pd

def load_grid_map(filepath):
    """Membaca peta layout gudang dari file CSV (0 = jalan, 1 = halangan)"""
    try:
        grid = pd.read_csv(filepath, header=None).values
        return grid
    except Exception as e:
        print(f"❌ Gagal memuat map {filepath}: {e}")
        return None

def heuristic(a, b):
    """Menghitung jarak Manhattan (karena AGV jalannya kotak-kotak/grid)"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def a_star_search(grid, start, goal):
    """
    Menjalankan algoritma A* dari titik awal ke tujuan.
    Output: List koordinat [(y1,x1), (y2,x2), ...]
    """
    rows, cols = grid.shape
    open_set = []
    heapq.heappush(open_set, (0, start))
    
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}
    
    # Pergerakan: Atas, Bawah, Kiri, Kanan
    neighbors = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    while open_set:
        current = heapq.heappop(open_set)[1]
        
        if current == goal:
            # Rute ketemu, susun balik dari akhir ke awal
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path
            
        for dy, dx in neighbors:
            neighbor = (current[0] + dy, current[1] + dx)
            
            # Cek apakah nabrak tembok atau keluar batas
            if 0 <= neighbor[0] < rows and 0 <= neighbor[1] < cols:
                if grid[neighbor[0]][neighbor[1]] == 1: # 1 = Halangan
                    continue
                    
                tentative_g_score = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor, goal)
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
                    
    return None # Kalau rute buntu