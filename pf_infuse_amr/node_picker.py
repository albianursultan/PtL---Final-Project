"""
node_picker.py
--------------
Klik posisi tiap node di peta robot (.pgm), tool ini otomatis
mengubah pixel -> koordinat dunia nyata (meter) pakai data .yaml,
lalu mencetak RACK_GOALS siap pakai untuk script partner.

Cara pakai:
  1. taruh file ini di folder yang sama dengan .pgm dan .yaml
  2. pip install matplotlib pyyaml   (kalau belum ada)
  3. python node_picker.py
  4. Jendela peta muncul. Klik posisi tiap node sesuai urutan
     yang diminta di terminal/judul gambar.
  5. Setelah semua node diklik, RACK_GOALS tercetak di terminal.

Catatan: Yaw (arah hadap robot) di-set 0.0 dulu — atur manual
nanti sesuai arah robot menghadap rak.
"""
import yaml
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

# ==== GANTI kalau nama file beda ====
MAP_YAML = "warehouse_final_v1_edited.yaml"
MAP_PGM  = "warehouse_final_v1_edited.pgm"

# Urutan node yang akan diklik (12 node + Base + Stage)
NODE_ORDER = [
    "Base", "Stage",
    "A1", "A2", "A3", "A4",
    "B1", "B2", "B3", "B4",
    "C1", "C2", "C3", "C4",
]

# ---- baca parameter peta dari yaml ----
with open(MAP_YAML) as f:
    meta = yaml.safe_load(f)
res = meta["resolution"]
ox, oy = meta["origin"][0], meta["origin"][1]

img = mpimg.imread(MAP_PGM)
H = img.shape[0]   # tinggi gambar (pixel)

def pixel_to_world(px, py):
    real_x = ox + (px * res)
    real_y = oy + ((H - py) * res)   # Y dibalik
    return round(real_x, 3), round(real_y, 3)

results = {}
idx = 0

fig, ax = plt.subplots(figsize=(9, 9))
ax.imshow(img, cmap="gray")
ax.set_title(f"KLIK posisi node: {NODE_ORDER[0]}", fontsize=14, color="red")

def on_click(event):
    global idx
    if event.xdata is None or event.ydata is None:
        return
    name = NODE_ORDER[idx]
    wx, wy = pixel_to_world(event.xdata, event.ydata)
    results[name] = (wx, wy, 0.0)
    ax.plot(event.xdata, event.ydata, "r+", markersize=12, markeredgewidth=2)
    ax.annotate(name, (event.xdata, event.ydata), color="red",
                fontweight="bold", fontsize=9)
    print(f"  {name:6s} -> pixel({event.xdata:.0f}, {event.ydata:.0f})  =  ({wx}, {wy}) m")
    idx += 1

    if idx < len(NODE_ORDER):
        ax.set_title(f"KLIK posisi node: {NODE_ORDER[idx]}", color="red")
    else:
        ax.set_title("SELESAI! Lihat RACK_GOALS di terminal.", color="green")
        print("\n# ===== COPY MULAI DARI SINI =====")
        print("RACK_GOALS = {")
        for n, (x, y, yaw) in results.items():
            print(f"    '{n}': ({x}, {y}, {yaw}),")
        print("}")
        print("# ===== COPY SAMPAI SINI =====")
    fig.canvas.draw()

fig.canvas.mpl_connect("button_press_event", on_click)
print("Klik tiap node di peta sesuai urutan judul gambar...\n")
plt.show()