import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. BACA DATA LAMA (Cloud-Spreadsheet)
df_lama = pd.read_excel('Data lama.xlsx', skiprows=1)
df_lama = df_lama.dropna(axis=1, how='all')
df_lama.columns = ['Percobaan', 'Downlink_s', 'Uplink_s']
df_lama['Uplink_ms'] = df_lama['Uplink_s'] * 1000
df_lama['Downlink_ms'] = df_lama['Downlink_s'] * 1000
df_lama['Sistem'] = 'Lama (Cloud-Spreadsheet)'

# 2. BACA DATA BARU (MQTT + MySQL)
df_baru = pd.read_excel('Data-baruu.xlsx', skiprows=2)
df_baru = df_baru.dropna(axis=1, how='all')

# Paksa ubah nama kolom agar seragam (Menggunakan huruf besar U dan D)
df_baru.columns = ['Percobaan', 'Downlink_ms', 'Uplink_ms']

# Buat dataframe plot untuk data baru
df_baru_plot = pd.DataFrame({
    'Percobaan': df_baru['Percobaan'],
    'Uplink_ms': df_baru['Uplink_ms'],     # <-- Sudah disesuaikan menggunakan 'U' kapital
    'Downlink_ms': df_baru['Downlink_ms'], # <-- Sudah disesuaikan menggunakan 'D' kapital
    'Sistem': 'Baru (MQTT + MySQL)'
})

# 3. GABUNGKAN KEDUA DATA UNTUK GRAPHING
df_combined = pd.concat([
    df_lama[['Percobaan', 'Uplink_ms', 'Downlink_ms', 'Sistem']],
    df_baru_plot[['Percobaan', 'Uplink_ms', 'Downlink_ms', 'Sistem']]
])

# 4. PLOT 1: RATA-RATA LATENSI (BAR CHART)
plt.figure(figsize=(10, 6))
avg_data = df_combined.groupby('Sistem')[['Uplink_ms', 'Downlink_ms']].mean().reset_index()
avg_melted = avg_data.melt(id_vars='Sistem', var_name='Type', value_name='Avg_Latency_ms')

sns.barplot(data=avg_melted, x='Type', y='Avg_Latency_ms', hue='Sistem', palette=['#E74C3C', '#2ECC71'])
plt.title('Perbandingan Rata-rata Latensi: Lama (Cloud) vs Baru (MQTT)')
plt.ylabel('Rata-rata Latensi (ms)')
plt.xlabel('Tipe Latensi')
plt.savefig('grafik_rata_rata_latensi.png') 
plt.close()

# 5. PLOT 2: TREN PERCOBAAN (LINE CHART)
plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
sns.lineplot(data=df_combined, x='Percobaan', y='Uplink_ms', hue='Sistem', marker='o', palette=['#E74C3C', '#2ECC71'])
plt.title('Uplink Duration (ms)')
plt.yscale('log') 

plt.subplot(1, 2, 2)
sns.lineplot(data=df_combined, x='Percobaan', y='Downlink_ms', hue='Sistem', marker='o', palette=['#E74C3C', '#2ECC71'])
plt.title('Downlink Duration (ms)')
plt.yscale('log')

plt.tight_layout()
plt.savefig('grafik_tren_latensi.png') 
plt.close()

print("Grafik sukses dibuat dan disimpan di folder!")