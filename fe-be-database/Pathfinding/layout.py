import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

# ==========================================
# 1. SETUP UKURAN GUDANG (Skala 1 kotak = 0.5m)
# ==========================================
# Lebar 7m = 14 kotak (+1 buat margin jadi 15)
# Panjang 11m = 22 kotak (+1 buat margin jadi 23)
width = 15  
height = 23 

# Kita pakai pendekatan "Lantai Kosong". 
# Angka 0 = Jalan Bebas (Putih)
grid = np.zeros((height, width))

# ==========================================
# 2. MASUKKAN OBSTACLE / HALANGAN (Angka 1)
# ==========================================
# Nah, di sini lu bisa bebas masukin koordinat halangan fisik dari PDF lu.
# Misalnya ada tiang gudang, kardus numpuk, atau bodi rak aslinya.

# Contoh: Gua nutup jalur pinggir (tembok gudang)
# for y in range(height):
#     grid[y, 0] = 1        # Tembok kiri
#     grid[y, width-1] = 1  # Tembok kanan

# Contoh: Ada tiang/obstacle di tengah gudang di titik (5, 5) sampai (5, 7)
grid[0:4, 5] = 1
grid[0:23, 0] = 1
grid[0:23, 14] = 1
grid[16:23, 4:6] = 1
grid[16:23, 9:11] = 1
grid[5:15, 9:11] = 1
grid[6:15, 4:6] = 1
grid[0, 6: 14]= 1

# ==========================================
# 3. MASUKKAN TITIK NODE SPESIFIK WNS 1
# ==========================================
# Kita kasih angka beda-beda biar warnanya beda pas di-render

# Base & Stage (Warna Biru & Hijau)
base_pos = (9, 3)
stage_pos = (2, 2)
grid[base_pos[1], base_pos[0]] = 2   # Angka 2 buat Base
grid[stage_pos[1], stage_pos[0]] = 3 # Angka 3 buat Stage

# Titik Rak PTL WNS 1 (Warna Oranye)
daftar_rak = {
    "A1": (2, 20), "A2": (2, 17), "A3": (2, 13), "A4": (2, 10),
    "B1": (7, 20), "B2": (7, 17), "B3": (7, 13), "B4": (7, 10),
    "C1": (12, 20), "C2": (12, 17), "C3": (12, 13), "C4": (12, 10),
}

for nama_rak, (x, y) in daftar_rak.items():
    grid[y, x] = 4 # Angka 4 buat Rak PTL

# ==========================================
# 4. RENDER VISUALISASI KE LAYAR
# ==========================================
if __name__ == '__main__':
    warna_peta = ListedColormap(['white', 'black', '#1f77b4', '#2ca02c', '#ff7f0e'])
    fig, ax = plt.subplots(figsize=(8, 12))
    c = ax.pcolormesh(grid, cmap=warna_peta, edgecolors='lightgray', linewidth=0.5)
    
    ax.set_xticks(np.arange(width) + 0.5, minor=False)
    ax.set_yticks(np.arange(height) + 0.5, minor=False)
    ax.set_xticklabels(np.arange(width))
    ax.set_yticklabels(np.arange(height))

    for nama_rak, (x, y) in daftar_rak.items():
        ax.text(x + 0.5, y + 0.5, nama_rak, color='black', ha='center', va='center', fontsize=9, fontweight='bold')

    ax.text(base_pos[0] + 0.5, base_pos[1] + 0.5, "BASE", color='white', ha='center', va='center', fontsize=9, fontweight='bold')
    ax.text(stage_pos[0] + 0.5, stage_pos[1] + 0.5, "STAGE", color='white', ha='center', va='center', fontsize=9, fontweight='bold')

    plt.title("Layout Gudang WNS 1 (1 Grid = 0.5m)", fontweight='bold', pad=15)
    plt.xlabel("Sumbu X (Lebar)")
    plt.ylabel("Sumbu Y (Panjang)")
    plt.grid(False)
    plt.show()