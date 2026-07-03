import heapq
import json

# ==========================================
# 1. SETUP PETA & NODE (Skala 1 kotak = 0.5m)
# ==========================================
from layout import grid, width, height
daftar_node = {
    "A1": (2, 20), "A2": (2, 17), "A3": (2, 13), "A4": (2, 10),
    "B1": (7, 20), "B2": (7, 17), "B3": (7, 13), "B4": (7, 10),
    "C1": (12, 20), "C2": (12, 17), "C3": (12, 13), "C4": (12, 10),
    "Stage": (2, 2), "Base": (9, 3)
}

reservation_table = {}

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# ==========================================
# 2. FUNGSI COOPERATIVE A*
# ==========================================
def cooperative_a_star(start, goal, start_time, agv_id):
    open_set = []
    heapq.heappush(open_set, (0, start[0], start[1], start_time))
    came_from = {}
    g_score = {(start[0], start[1], start_time): 0}
    
    while open_set:
        _, curr_x, curr_y, curr_t = heapq.heappop(open_set)
        
        if (curr_x, curr_y) == goal:
            path = []
            curr = (curr_x, curr_y, curr_t)
            while curr in came_from:
                path.append((curr[0], curr[1]))
                curr = came_from[curr]
            path.append((start[0], start[1]))
            path.reverse()
            
            t_booking = start_time
            for p in path:
                reservation_table[(p[0], p[1], t_booking)] = agv_id
                t_booking += 1
            return path

        neighbors = [(curr_x, curr_y-1), (curr_x, curr_y+1), 
                     (curr_x-1, curr_y), (curr_x+1, curr_y), (curr_x, curr_y)]
        next_t = curr_t + 1
        
        for nx, ny in neighbors:
            if 0 <= nx < width and 0 <= ny < height and grid[ny][nx] != 1:
                if (nx, ny, next_t) not in reservation_table:
                    temp_g = g_score[(curr_x, curr_y, curr_t)] + 1
                    if (nx, ny, next_t) not in g_score or temp_g < g_score[(nx, ny, next_t)]:
                        g_score[(nx, ny, next_t)] = temp_g
                        f_score = temp_g + heuristic((nx, ny), goal)
                        heapq.heappush(open_set, (f_score, nx, ny, next_t))
                        came_from[(nx, ny, next_t)] = (curr_x, curr_y, curr_t)
    return None

# ==========================================
# 3. VISUALISATOR PETA (ASCII ART)
# ==========================================
def cetak_peta(rute_total, rute_node_str):
    print(f"\n[ VISUALISASI RUTE: {' -> '.join(rute_node_str)} ]")
    # Ubah rute jadi set biar gampang dicek
    set_rute = set(rute_total)
    
    for y in range(height - 1, -1, -1): # Print dari Y atas ke bawah
        baris = ""
        for x in range(width):
            if (x, y) in set_rute:
                baris += " 🟢 " # Jalur Agent
            elif grid[y][x] == 1:
                baris += " ██ " # Tembok/Rak
            else:
                baris += " .. " # Jalan Kosong
        print(baris)
    print("Keterangan: ██ = Tembok/Rak, .. = Jalan Bebas, 🟢 = Jalur Rute\n")

# ==========================================
# 4. DISPATCHER & PERFORMANCE CALCULATOR
# ==========================================
print("=== SISTEM NAVIGASI GUDANG WNS 1 ===")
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
        waktu_tunggu_total = 0
        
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
                
                # JEDA 10 DETIK (Kecuali di titik finish terakhir)
                if i < len(rute_node) - 2:
                    for delay in range(10):
                        rute_total_agv.append(titik_goal) # Ulangi koordinat (Ngerem)
                        waktu_tempuh_sementara += 1
                        # Booking tabel biar ga ditabrak agent lain pas lagi diem nunggu
                        reservation_table[(titik_goal[0], titik_goal[1], waktu_tempuh_sementara)] = agv_id
                    waktu_tunggu_total += 10
            else:
                print(f"❌ Terblokir di etape {rute_node[i]} ke {rute_node[i+1]}!")
                rute_sukses = False
                break
                
        if rute_sukses:
            # 1. TAMPILKAN VISUAL PETA
            cetak_peta(rute_total_agv, rute_node)
            
            # 2. HITUNG PERFORMANCE METRICS
            total_langkah_maju = len(set(rute_total_agv)) - 1 # Nggak ngitung koordinat diam
            jarak_tempuh = total_langkah_maju * 0.5
            waktu_perjalanan_murni = total_langkah_maju * 1
            waktu_misi_total = waktu_perjalanan_murni + waktu_tunggu_total
            
            print("========================================")
            print("📊 LAPORAN PERFORMA AGENT")
            print("========================================")
            print(f"Agent ID        : {agv_id}")
            print(f"Total Jarak     : {jarak_tempuh} Meter")
            print(f"Waktu Bergerak  : {waktu_perjalanan_murni} Detik")
            print(f"Waktu Tunggu    : {waktu_tunggu_total} Detik (Pick/Put)")
            print(f"Total Durasi    : {waktu_misi_total} Detik")
            print("========================================\n")
            
            # 3. BUAT PAYLOAD JSON BUAT DIKIRIM KE AGV
            payload_mqtt = {
                "id": agv_id,
                "total_jarak_m": jarak_tempuh,
                "rute": rute_total_agv
            }
            
            print("📦 PAYLOAD MQTT (Siap dikirim ke Edge):")
            print(json.dumps(payload_mqtt, indent=2))
            print("\n" + "="*40 + "\n")
            
            waktu_server_sekarang = waktu_tempuh_sementara
            
    except Exception as e:
        print(f"Ada error: {e}")