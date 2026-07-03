import paho.mqtt.client as mqtt
import requests
import json

# === KONFIGURASI ===
MQTT_BROKER = "192.168.0.100"
MQTT_PORT = 1883
MQTT_TOPIC = "TA_PTL_bee/Gateway/lapor" # Harus sama kayak di ESP32
    
# URL Web App Google Sheets 
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbxJJyMgkshGjkkgrJ31Q2SHnWtnTuIpbe4OGG5uBNfZ6dlTPLgvxsNvSaSUntpkhNh8/exec"
# ===================

def on_connect(client, userdata, flags, rc):
    print(f"✅ Gateway Terhubung ke MQTT Broker (Kode: {rc})")
    client.subscribe(MQTT_TOPIC)
    print(f"🎧 Standby nungguin laporan dari ESP32 di topic: {MQTT_TOPIC}\n")

def on_message(client, userdata, msg):
   
        payload_str = msg.payload.decode('utf-8')
        data = json.loads(payload_str)
        print(f"📦 Data Diterima: {data}")
        
    
        payload_params = {
            "action": "append",
            "rack_id": data.get("rack_id", ""),
            "order_type": data.get("order_type", ""),
            "item_name": data.get("item_name", ""), # Spasi di sini bakal aman
            "req_qty": data.get("req_qty", 0),
            "d_tunggu": data.get("d_tunggu", 0),
            "d_ambil": data.get("d_ambil", 0),
            "d_konfirm": data.get("d_konfirm", 0),
            "d_total": data.get("d_total", 0)
        }
        
        print("Sending to google sheets...")
        
        # 3. Nembak ke Google dengan format params yang udah disterilkan
        response = requests.get(WEB_APP_URL, params=payload_params)
        
        # 4. Cek balasan dari Google
        if response.status_code == 200:
            print(f"✅ SUKSES! Balasan Server: {response.text}")
        else:
            print(f"❌ Gagal nembus Google. Status Code: {response.status_code}")

# Setup MQTT Client
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message

print("⏳ Menyiapkan Gateway PTL...")
client.connect(MQTT_BROKER, MQTT_PORT, 60)

#jargon daskom
client.loop_forever()


