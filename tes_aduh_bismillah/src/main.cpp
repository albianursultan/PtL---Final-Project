#include <Wire.h>
#include <Arduino.h>

#define TCAADDR 0x70 // Alamat I2C default multiplexer

// Fungsi untuk berpindah port pada TCA9548A
void tcaselect(uint8_t i) {
  if (i > 7) return;
  Wire.beginTransmission(TCAADDR);
  Wire.write(1 << i);
  Wire.endTransmission();  
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  
  // Beri jeda sejenak agar Serial Monitor siap
  delay(1000); 
  Serial.println("\nMemulai TCA9548A I2C Scanner...");

  // Looping untuk mengecek port 0 sampai 7
  for (uint8_t t = 0; t < 8; t++) {
    tcaselect(t);
    Serial.print("Mengecek TCA Port #"); Serial.println(t);

    bool foundAny = false;
    
    // Looping untuk mengecek semua kemungkinan alamat I2C (1 sampai 127)
    for (uint8_t addr = 1; addr <= 127; addr++) {
      if (addr == TCAADDR) continue; // Abaikan alamat multiplexer itu sendiri
      
      Wire.beginTransmission(addr);
      byte error = Wire.endTransmission();

      if (error == 0) {
        Serial.print("  -> Ditemukan perangkat I2C di alamat 0x");
        if (addr < 16) Serial.print("0");
        Serial.println(addr, HEX);
        foundAny = true;
      }
    }
    
    if (!foundAny) {
      Serial.println("  -> Kosong");
    }
  }
  
  Serial.println("\nScan selesai.");
}

void loop() {
  // Biarkan kosong, scan hanya dilakukan sekali saat booting
}