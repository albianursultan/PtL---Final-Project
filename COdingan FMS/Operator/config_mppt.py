# ==========================================
# FILE: config_mqtt.py
# FUNGSI: Menyimpan settingan komunikasi MQTT
# ==========================================

# Ganti IP ini dengan IP PC lu nanti pas udah konek ke WiFi lab/router
# Untuk ngetes di laptop sendiri, biarin "127.0.0.1" (localhost)
BROKER_ADDRESS = "127.0.0.1"
PORT = 1883

# --- TOPIK UNTUK AGV ---
# PC ngirim rute ke AGV
TOPIC_AMR_CMD_ROUTE = "warehouse/agv/1/cmd_route"

# AGV lapor posisi (telemetri) saat jalan ke PC
TOPIC_AMR_TELEMETRY = "warehouse/agv/1/telemetry"

# AGV lapor status (misal: ARRIVED / udah sampai) ke PC
TOPIC_AMR_STATUS = "warehouse/agv/1/status"

# --- TOPIK UNTUK PTL (ESP32) ---
# PC ngirim perintah nyalain lampu ke rak tertentu
# Nanti cara panggilnya: TOPIC_PTL_BASE + "C-02/light"
TOPIC_PTL_BASE = "warehouse/ptl/"