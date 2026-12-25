// Rusty's ESP32: sends one JSON line per message over USB. Format: see README.md.
#include <Arduino.h>

static const char FIRMWARE[] = "0.1.0";
static const uint32_t HEARTBEAT_MS = 10000;

static uint32_t lastHeartbeat = 0;

void setup() {
  Serial.begin(115200);
  // The boot loader prints plain text first. Start on a line of our own.
  Serial.printf("\n{\"type\":\"start\",\"firmware\":\"%s\"}\n", FIRMWARE);
  lastHeartbeat = millis();
}

void loop() {
  const uint32_t now = millis();
  if (now - lastHeartbeat >= HEARTBEAT_MS) {
    lastHeartbeat += HEARTBEAT_MS;
    Serial.printf("{\"type\":\"heartbeat\",\"uptime_ms\":%lu}\n", (unsigned long)now);
  }
}
