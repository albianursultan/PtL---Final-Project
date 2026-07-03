import heapq
import numpy as np
import json

# ==========================================
# 1. SETUP PETA GUDANG LAB LU (Skala 0.5m)
# ==========================================
width = 15  
height = 23 

# Bikin lantai kosong (semua 0) pakai NumPy
grid_map = np.zeros((height, width))

# ---------------------------------------------------------
# 👇 MASUKIN KODINGAN OBSTACLE LU DARI FILE SEBELUMNYA DI SINI 👇
# Contoh: 
# grid_map[8, 2:11] = 1  # Tembok horizontal
# grid_map[10:19, 5] = 1 # Tembok vertikal
# ---------------------------------------------------------

# ==========================================
# 2. SETUP NODE WNS 1 & TABEL RESERVASI
# ==========================================
daftar_node = {
    "A1": (2, 20), "A2": (2, 17), "A3": (2, 13), "A4": (2, 10),
    "B1": (7, 20), "B2": (7, 17), "B3": (7, 13), "B4": (7, 10),
    "C1": (12, 20), "C2": (12, 17), "C3": (12, 13), "C4": (12, 10),
    "Stage": (2, 2), 
    "Base": (9, 3)
}

reservation_table = {}

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# ==========================================
# 3. OTAK COOPERATIVE A*
# ==========================================
def cooperative_a_star(start, goal, start_time, agv_id):
    open_set = []
    heapq.heappush(open_set, (0, start[0], start[1], start_time))
    came_from = {}
    g_score = {(start[0], start[1], start_time): 0}
    
    while open_set:
        _, curr_x, curr_y, curr_t = heapq.heappop(open_set)
        
        # Kalau nyampe tujuan
        if (curr_x, curr_y) == goal:
            path = []
            curr = (curr_x, curr_y, curr_t)
            while curr in came_from:
                path.append((curr[0], curr[1]))
                curr = came_from[curr]
            path.append((start[0], start[1]))
            path.reverse()
            
            # Booking tabel waktu
            t_booking = start_time
            for p in path:
                reservation_table[(p[0], p[1], t_booking)] = agv_id
                t_booking += 1
            return path

        # Cek tetangga (Atas, Bawah, Kiri, Kanan, Diam)
        neighbors = [(curr_x, curr_y-1), (curr_x, curr_y+1), 
                     (curr_x-1, curr_y), (curr_x+1, curr_y), (curr_x, curr_y)]
        next_t = curr_t + 1
        
        for nx, ny in neighbors:
            # Pastiin nggak keluar batas dan nabrak obstacle (grid_map == 0 itu jalan)
            if 0 <= nx < width and 0 <= ny < height and grid_map[ny, nx] == 0:
                # Pastiin nggak nabrak AGV lain di detik tersebut
                if (nx, ny, next_t) not in reservation_table:
                    temp_g = g_score[(curr_x, curr_y, curr_t)] + 1
                    if (nx, ny, next_t) not in g_score or temp_g < g_score[(nx, ny, next_t)]:
                        g_score[(nx, ny, next_t)] = temp_g
                        f_score = temp_g + heuristic((nx, ny), goal)
                        heapq.heappush(open_set, (f_score, nx, ny, next_t))
                        came_from[(nx, ny, next_t)] = (curr_x, curr_y, curr_t)
    return None

# ==========================================
# 4. DISPATCHER SYSTEM (MULTI-NODE)
# ==========================================
print("=== SISTEM NAVIGASI GUDANG WNS 1 AKTIF ===")
print("Layout lab sudah dimuat ke dalam memori.")
print("Contoh Perintah: AGV-1, Base, A1, B3, Stage")
print("Ketik 'exit' untuk keluar.\n")

waktu_server_sekarang = 0 

while True:
    perintah = input(f"[Server Time: {waktu_server_sekarang}s] > ")
    if perintah.lower() == 'exit': break
        
    try:
        data = [item.strip() for item in perintah.split(',')]
        if len(data) < 3: continue
            
        agv_id = data[0]
        rute_node = data[1:]
        
        rute_total_agv = []
        waktu_tempuh_sementara = waktu_server_sekarang
        rute_sukses = True
        
        for i in range(len(rute_node) - 1):
            titik_start = daftar_node[rute_node[i]]
            titik_goal = daftar_node[rute_node[i+1]]
            
            rute_etape = cooperative_a_star(
                start=titik_start, goal=titik_goal, 
                start_time=waktu_tempuh_sementara, agv_id=agv_id
            )
            
            if rute_etape:
                if i > 0: 
                    rute_total_agv.extend(rute_etape[1:])
                else:
                    rute_total_agv.extend(rute_etape)
                    
                waktu_tempuh_sementara += len(rute_etape) - 1
                
                # Jeda 10 Detik di setiap node perantara
                if i < len(rute_node) - 2:
                    for _ in range(10):
                        rute_total_agv.append(titik_goal)
                        waktu_tempuh_sementara += 1
                        reservation_table[(titik_goal[0], titik_goal[1], waktu_tempuh_sementara)] = agv_id
            else:
                print(f"❌ Terblokir di etape {rute_node[i]} ke {rute_node[i+1]}!")
                rute_sukses = False
                break
                
        if rute_sukses:
            print(f"✅ Rute Ditemukan! Total perjalanan: {waktu_tempuh_sementara - waktu_server_sekarang} detik.")
            
            # Print Payload JSON untuk dikirim ke AGV
            payload_mqtt = {
                "id": agv_id,
                "rute": rute_total_agv
            }
            print("📦 Payload MQTT:")
            print(json.dumps(payload_mqtt))
            print("-" * 40)
            
            waktu_server_sekarang = waktu_tempuh_sementara
            
    except Exception as e:
        print(f"Ada error: {e}")