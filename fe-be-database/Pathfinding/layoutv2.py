import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import heapq
import math

# ==========================================
# 1. SETUP TITIK KOORDINAT ASLI LU (METER)
# ==========================================
# Nggak ada lagi kotak-kotak. Ini murni koordinat rill di lapangan.
nodes = {
    # Rak A
    "A1": (1, 10), "A2": (1, 8.5), "A3": (1, 6.5), "A4": (1, 5),
    # Rak B
    "B1": (3.5, 10), "B2": (3.5, 8.5), "B3": (3.5, 6.5), "B4": (3.5, 5),
    # Rak C
    "C1": (6, 10), "C2": (6, 8.5), "C3": (6, 6.5), "C4": (6, 5),
    
    # Titik Persimpangan (Crossing) Biar AGV bisa belok
    "X1_A": (1, 7.5), "X1_B": (3.5, 7.5), "X1_C": (6, 7.5), # Crossing 1 (Y=7.5)
    "X2_A": (1, 2), "X2_B": (3.5, 2),                       # Crossing 2 (Y=2)
    "X3_B": (3.5, 1.5), "X3_C": (6, 1.5),                   # Crossing 3 (Y=1.5)
    
    # Titik Spesial
    "Base": (4.5, 1.5),
    "Stage": (1, 1)
}

# ==========================================
# 2. SETUP GARIS LINTASAN / JALUR LAKBAN
# ==========================================
# AGV CUMA BISA LEWAT KALAU ADA PASANGAN GARIS DI SINI
jalur_lakban = [
    # Lorong Rak A (Vertikal)
    ("A1", "A2"), ("A2", "X1_A"), ("X1_A", "A3"), ("A3", "A4"), ("A4", "X2_A"), ("X2_A", "Stage"),
    # Lorong Rak B (Vertikal)
    ("B1", "B2"), ("B2", "X1_B"), ("X1_B", "B3"), ("B3", "B4"), ("B4", "X2_B"), ("X2_B", "X3_B"),
    # Lorong Rak C (Vertikal)
    ("C1", "C2"), ("C2", "X1_C"), ("X1_C", "C3"), ("C3", "C4"), ("C4", "X3_C"),
    
    # Jalan Potong / Crossing (Horizontal)
    ("X1_A", "X1_B"), ("X1_B", "X1_C"), # Crossing 1
    ("X2_A", "X2_B"),                   # Crossing 2
    ("X3_B", "Base"), ("Base", "X3_C")  # Crossing 3 (Lewat Base)
]

# Bangun "Jaringan Rel" dari jalur di atas
graph = {node: [] for node in nodes}
for u, v in jalur_lakban:
    graph[u].append(v)
    graph[v].append(u)

# ==========================================
# 3. OTAK COOPERATIVE A* UNTUK GRAPH (NODE-BASED)
# ==========================================
reservation_table = {}
kecepatan_agv = 0.5 # m/s

def get_distance(n1, n2):
    x1, y1 = nodes[n1]; x2, y2 = nodes[n2]
    return math.hypot(x1 - x2, y1 - y2)

def cooperative_a_star_graph(start, goal, start_time, agv_id):
    open_set = []
    heapq.heappush(open_set, (0, start, start_time))
    came_from = {}
    g_score = {(start, start_time): 0}
    
    while open_set:
        _, curr_node, curr_t = heapq.heappop(open_set)
        
        if curr_node == goal:
            path = []
            curr = (curr_node, curr_t)
            while curr in came_from:
                path.append(curr[0])
                curr = came_from[curr]
            path.append(start)
            path.reverse()
            
            # Booking Node dan Waktu tempuh
            t_booking = start_time
            for i in range(len(path)-1):
                n_awal = path[i]
                n_tujuan = path[i+1]
                waktu_tempuh = math.ceil(get_distance(n_awal, n_tujuan) / kecepatan_agv)
                t_booking += waktu_tempuh
                # Booking titik tujuan di detik kedatangan
                reservation_table[(n_tujuan, t_booking)] = agv_id
            return path, t_booking # Return path dan waktu finish

        # Cek Node Tetangga (HANYA YANG TERSAMBUNG GARIS LINTASAN)
        tetangga_tersedia = graph[curr_node] + [curr_node] # + [curr_node] untuk opsi Nunggu/Diam
        
        for neighbor in tetangga_tersedia:
            if neighbor == curr_node:
                travel_time = 1 # Kalau diam, nambah 1 detik
            else:
                travel_time = math.ceil(get_distance(curr_node, neighbor) / kecepatan_agv)
                
            next_t = curr_t + travel_time
            
            # Cek Tabrakan di Titik Tujuan
            if (neighbor, next_t) not in reservation_table:
                temp_g = g_score[(curr_node, curr_t)] + travel_time
                if (neighbor, next_t) not in g_score or temp_g < g_score[(neighbor, next_t)]:
                    g_score[(neighbor, next_t)] = temp_g
                    f_score = temp_g + get_distance(neighbor, goal)
                    heapq.heappush(open_set, (f_score, neighbor, next_t))
                    came_from[(neighbor, next_t)] = (curr_node, curr_t)
    return None, start_time

# ==========================================
# 4. VISUALISATOR LAYOUT BLUEPRINT MURNI
# ==========================================
def gambar_layout_graph(rute_node_str=None):
    fig, ax = plt.subplots(figsize=(8, 10))
    
    # Gambar Garis Lintasan (Lakban)
    for u, v in jalur_lakban:
        x_vals = [nodes[u][0], nodes[v][0]]
        y_vals = [nodes[u][1], nodes[v][1]]
        ax.plot(x_vals, y_vals, color="#797979", linewidth=2.5, linestyle='dashed', zorder=1)

    # Gambar Jalur Merah Kalau Ada Rute
    if rute_node_str:
        print(f"\n✅ RUTE DITEMUKAN: {' -> '.join(rute_node_str)}")
        rx, ry = [], []
        for n in rute_node_str:
            rx.append(nodes[n][0])
            ry.append(nodes[n][1])
        ax.plot(rx, ry, color="#ff1900", linewidth=5, solid_capstyle='round', zorder=2)

    # Gambar Titik/Node
    for name, (x, y) in nodes.items():
        if name.startswith("X"): # Sembunyiin label persimpangan biar rapi
            ax.scatter(x, y, c='gray', s=50, zorder=3)
        elif name == "Base":
            ax.scatter(x, y, c='red', marker='s', s=200, zorder=4)
            ax.text(x, y-0.4, "BASE", ha='center', fontweight='bold', color='red')
        elif name == "Stage":
            ax.scatter(x, y, c='green', marker='s', s=200, zorder=4)
            ax.text(x, y-0.4, "STAGE", ha='center', fontweight='bold', color='green')
        else:
            ax.scatter(x, y, c='#1f77b4', s=150, edgecolors='white', zorder=4)
            ax.text(x, y+0.3, name, ha='center', fontweight='bold', fontsize=9)

    ax.set_title("Topological Layout WNS 1 (Magnetic Tape)", fontweight='bold', pad=15)
    ax.set_aspect('equal')
    ax.set_xlabel("Sumbu X (Meter)")
    ax.set_ylabel("Sumbu Y (Meter)")
    
    custom_lines = [
        Line2D([0], [0], color="#797979", lw=2, linestyle='dashed', label='Jalur Lakban (Valid)'),
        Line2D([0], [0], color="#ff1900", lw=5, label='Pathfinding AGV'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#1f77b4', markersize=10, label='Rak PTL')
    ]
    ax.legend(handles=custom_lines, loc='lower center', bbox_to_anchor=(0.5, -0.15), ncol=3)
    
    plt.tight_layout()
    plt.show()

# ==========================================
# 5. TESTING DISPATCHER (Main)
# ==========================================
if __name__ == '__main__':
    # Test jalurnya dulu tanpa rute
    print("Memuat Layout Gudang...")
    # gambar_layout_graph() # Hapus tanda pagar buat liat layout kosongnya
    
    # Test Jalanin AGV
    rute, waktu_selesai = cooperative_a_star_graph(start="Base", goal="A1", start_time=0, agv_id="AGV-1")
    
    if rute:
        gambar_layout_graph(rute_node_str=rute)
    else:
        print("Jalur buntu!")