import matplotlib.pyplot as plt
from matplotlib.lines import Line2D # Penting buat Legend Custom

def gambar_layout_dengan_garis_y():
    # ==========================================
    # 🔧 BAGIAN PENGATURAN
    # ==========================================
    
    # 1. ATUR JARAK BARIS (Y)
    # Rak ada di Y=2, 4, 6
    posisi_y_baris = {'C': 2, 'B': 4, 'A': 6}
    
    # 2. ATUR POSISI RAK (X)
    posisi_x_kolom = [2, 3, 5, 6, 8, 9]

    # 3. ATUR TEMBOK
    walls = [
        (1, 10, 7),  # Tembok Utama di Y=8
    ]

    # 4. 🔥 GARIS YANG MAU DITEBALKAN (Y) 🔥
    # Ini akan menggambar garis di lorong (sela-sela rak)
    garis_tebal_y = [1, 3, 5]
    garis_tebal_x = [4,7]

    # ==========================================
    # 🚀 BAGIAN LOGIKA GAMBAR
    # ==========================================
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    nodes = {}
    rack_x = []
    rack_y = []
    
    sorted_rows = sorted(posisi_y_baris.items(), key=lambda item: item[1])
    
    # --- Generate Koordinat Rak ---
    for row_name, y in sorted_rows:
        col_idx = 1
        for x in posisi_x_kolom:
            label = f"{row_name}-{col_idx:02d}"
            nodes[label] = (x, y)
            rack_x.append(x)
            rack_y.append(y)
            col_idx += 1

    max_y = max(posisi_y_baris.values()) + 2
    max_x = max(posisi_x_kolom)
    min_x = min(posisi_x_kolom)
    batas_kanan = max_x + 2 
    
    # --- 1. GAMBAR GARIS JALUR (GRID GUIDE) ---
    # Grid Vertikal (Tipis)
    for x in posisi_x_kolom:
        plt.plot([x, x], [0, 6], color="#797979", linestyle='dashed', linewidth=1.5, zorder=1)
    
    # Grid Horizontal (Tipis)
    for row_name, y in sorted_rows:
        plt.plot([min_x, max_x], [y, y], color="#797979", linestyle='dashed', linewidth=1.5, zorder=1)
        
    #grid tiap anu
    # Grid Vertikal (Setiap 1 meter dari 0 sampai batas kanan)
    for x in range(0, batas_kanan + 1): # <-- Meloping SEMUA angka dari 0, 1, 2, 3... sampai 11
        plt.plot([x, x], [0, max_y], color="#807E7E", linestyle=':', linewidth=0.4, zorder=0)

    # Grid Horizontal (Setiap 1 meter dari 0 sampai atas)
    for y in range(0, max_y + 1): # <-- Meloping SEMUA angka dari 0, 1, 2, 3... sampai 8
        plt.plot([0, batas_kanan], [y, y], color="#807E7E", linestyle=':', linewidth=0.4, zorder=0)

    # 🔥 Alternative Line🔥
    for y_tebal in garis_tebal_y:
        # Menggambar dari X=0 sampai Ujung Kanan (max_x + 2)
        plt.plot([2, 9], [y_tebal, y_tebal], color='red', linewidth=1.2, linestyle=':', alpha=0.6, zorder=1)
        
    for x_tebal in garis_tebal_x:
        plt.plot([x_tebal,x_tebal], [1,6], color='red',linewidth=1.2, linestyle=":", alpha=0.6, zorder=1)

    # --- 2. GAMBAR TEMBOK (WALLS) ---
    for x_start, x_end, y_pos in walls:
        plt.plot([x_start, x_end], [y_pos, y_pos], color='black', linewidth=8, solid_capstyle='butt', zorder=2)
        mid_x = (x_start + x_end) / 2
        ax.text(mid_x, y_pos + 0.3, "OBSTACLE / WALL", fontsize=12, ha='center', color='red', fontweight='bold')

    # --- 3. JALUR UTAMA & RAK ---
    # Garis lantai dasar (Y=0)
    plt.plot([0, max_x + 2], [0, 0], color='black', linewidth=3, linestyle='-',zorder=2)
    
    # Titik Rak
    ax.scatter(rack_x, rack_y, c='#1f77b4', s=240, zorder=3, edgecolors='white', linewidth=1.5)

    # --- 4. LABEL RAK ---
    for label, (x, y) in nodes.items():
        ax.text(x, y + 0.3, label, fontsize=12, ha='center', fontweight='bold', color='#333333')

    # --- 5. BASE & STAGE ---
    base_x, base_y = 0, 0
    stage_x, stage_y = max_x + 2, 0
    
    ax.scatter([base_x], [base_y], c='red', marker='s', s=220, label='BASE', zorder=4)
    ax.scatter([stage_x], [stage_y], c='green', marker='s', s=220, label='STAGE', zorder=4)
    ax.text(base_x, base_y + 0.4, "BASE", color='red', ha='center', fontweight='bold', fontsize = 12)
    ax.text(stage_x, stage_y + 0.4, "STAGE", color='green', ha='center', fontweight='bold',fontsize = 12)

    # --- FINISHING ---
    ax.set_title("Warehouse Layout", fontsize=16, pad=20)
    ax.set_xlabel("X (Meter)", fontsize=12)
    ax.set_ylabel("Y (Meter)", fontsize=12)
    ax.set_aspect('equal')
    
    # Biar sumbu X nya rapih menampilkan semua angka
    ax.set_xticks(range(0, max_x + 3))
    ax.set_yticks(range(0, max_y + 1)) # Biar sumbu Y juga lengkap
    
    # --- LEGEND CUSTOM ---
    legend_elements = [
        Line2D([0], [0], color='black', lw=4, label='Wall/Obstacle'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#1f77b4', markersize=10, label='Rack Node'),
        Line2D([0], [0], color='red', lw=2, label='Alternative Line',linestyle=':'), # Legend Baru
        Line2D([0], [0], color='#5E5E5E', lw=2, linestyle='dashed', label='Default Line'),
        Line2D([0], [0], marker='s', color='w', markerfacecolor='red', markersize=10, label='BASE'),
        Line2D([0], [0], marker='s', color='w', markerfacecolor='green', markersize=10, label='STAGE'),
    ]
    
    ax.legend(handles=legend_elements, loc='lower center',bbox_to_anchor=(0.5, 0.05), shadow=True, fancybox=True, ncol=3,framealpha=0.9, fontsize=12   )

    # Simpan dan Tampilkan
    plt.tight_layout()
    plt.savefig("layout-rev.png", dpi=400, bbox_inches='tight')
    print("✅ Gambar berhasil disimpan: Layout-rev.png") 
    plt.show()

if __name__ == "__main__":
    gambar_layout_dengan_garis_y()