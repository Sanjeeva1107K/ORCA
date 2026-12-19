/*
 * ORCA Edge Node Firmware (ESP32-S3 + MPU6050 + GNSS + SX1262 LoRa)
 */
#include <Wire.h>
#include <SPI.h>

const float IMPACT_G_THRESHOLD = 4.5;
const float ROLLOVER_DEG_THRESHOLD = 65.0;
const int CANCEL_BUTTON_PIN = 4;
const int BUZZER_PIN = 5;

struct DistressPacket {
  char header[5];
  char vehicleId[12];
  double latitude;
  double longitude;
  uint8_t severity;
  uint16_t landmarkId;
};

void setup() {
  Serial.begin(115200);
  Wire.begin();
  pinMode(CANCEL_BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  Serial.println("[ORCA] Edge Telemetry Node Initialized.");
}

bool checkDriverCancelled(unsigned long windowMs) {
  unsigned long start = millis();
  while (millis() - start < windowMs) {
    digitalWrite(BUZZER_PIN, (millis() / 250) % 2);
    if (digitalRead(CANCEL_BUTTON_PIN) == LOW) {
      digitalWrite(BUZZER_PIN, LOW);
      return true;
    }
    delay(20);
  }
  digitalWrite(BUZZER_PIN, LOW);
  return false;
}

void transmitLoRaPacket(const DistressPacket &pkt) {
  Serial.printf("[LORA-865MHz] ID=%s GPS=%.6f,%.6f SEV=%d LMK=%u\n",
                pkt.vehicleId, pkt.latitude, pkt.longitude, pkt.severity, pkt.landmarkId);
}

void loop() {
  delay(100);
}
