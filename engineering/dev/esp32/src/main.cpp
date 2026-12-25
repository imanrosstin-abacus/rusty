// Rusty's ESP32: reads the sensors and sends one JSON line per message over USB.
// Line format: README.md. Wiring: design/wiring/phase-1-sense.md.
#include <Arduino.h>
#include <DHT.h>
#include <math.h>

static const char FIRMWARE[] = "0.3.0";

static const uint8_t DHT_PIN = 4;
static const uint8_t LIGHT_PIN = 34;
static const uint8_t TILT_PIN = 14;
static const uint8_t MOTION_PIN = 35;

static const uint32_t REPORT_MS = 10000;        // heartbeat and every reading
static const uint32_t LIGHT_MS = 500;           // how often the light is checked for a change
static const int LIGHT_CHANGE = 400;            // of 4095. Smaller changes wait for the next report
static const uint32_t FIRST_REPORT_MS = 2000;   // the DHT11 needs a moment after power-on
static const uint32_t DHT_RETRY_MS = 2000;      // the DHT11 can't be read more often
static const uint8_t DHT_TRIES = 3;
static const uint32_t MOTION_WARM_UP_MS = 60000;
static const uint32_t BOUNCE_MS = 50;           // a change must last this long to count

static DHT dht(DHT_PIN, DHT11);

// A pin that is high or low, without the flicker of a bouncing contact.
struct Input {
  const uint8_t pin;
  bool state;
  bool candidate;
  uint32_t candidateSince;

  void begin() {
    pinMode(pin, INPUT);
    state = candidate = digitalRead(pin);
    candidateSince = millis();
  }

  // True once, when the state has really changed.
  bool changed(uint32_t now) {
    const bool level = digitalRead(pin);
    if (level != candidate) {
      candidate = level;
      candidateSince = now;
    }
    if (candidate == state || now - candidateSince < BOUNCE_MS) return false;
    state = candidate;
    return true;
  }
};

static Input tilt{TILT_PIN, false, false, 0};
static Input motion{MOTION_PIN, false, false, 0};
static bool motionReady = false;

static uint32_t lastHeartbeat = 0;
static uint32_t lastReport = 0;
static uint32_t lastLightCheck = 0;
static int lastLight = 0;  // the last one that was sent
static uint8_t dhtTriesLeft = 0;
static uint32_t lastDhtTry = 0;

static void sendReading(const char *sensor, int value, const char *unit) {
  Serial.printf("{\"type\":\"reading\",\"sensor\":\"%s\",\"value\":%d,\"unit\":\"%s\"}\n", sensor, value, unit);
}

static void sendFailure(const char *sensor, const char *unit, const char *error) {
  Serial.printf("{\"type\":\"reading\",\"sensor\":\"%s\",\"value\":null,\"unit\":\"%s\",\"error\":\"%s\"}\n", sensor, unit, error);
}

static void sendMotion() {
  if (motionReady) {
    sendReading("motion", motion.state, "bool");
  } else {
    sendFailure("motion", "bool", "warming up");
  }
}

static int readLight() {
  int sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(LIGHT_PIN);
  return sum / 16;
}

static void sendLight(int light) {
  lastLight = light;
  sendReading("light", light, "raw");
}

// One try. A failed one is repeated by loop(), so the other sensors never wait for it.
static void tryDht(uint32_t now) {
  lastDhtTry = now;
  dhtTriesLeft--;
  const bool ok = dht.read(true);
  const float temperature = ok ? dht.readTemperature() : NAN;
  const float humidity = ok ? dht.readHumidity() : NAN;
  if (!isnan(temperature) && !isnan(humidity)) {
    dhtTriesLeft = 0;
    sendReading("temperature", lroundf(temperature), "C");
    sendReading("humidity", lroundf(humidity), "%");
  } else if (dhtTriesLeft == 0) {
    sendFailure("temperature", "C", "no answer");
    sendFailure("humidity", "%", "no answer");
  }
}

void setup() {
  Serial.begin(115200);
  // The boot loader prints plain text first. Start on a line of our own.
  Serial.printf("\n{\"type\":\"start\",\"firmware\":\"%s\"}\n", FIRMWARE);
  dht.begin();
  tilt.begin();
  motion.begin();
  lastHeartbeat = millis();
  lastReport = lastHeartbeat - REPORT_MS + FIRST_REPORT_MS;
}

void loop() {
  const uint32_t now = millis();

  if (now - lastHeartbeat >= REPORT_MS) {
    lastHeartbeat += REPORT_MS;
    Serial.printf("{\"type\":\"heartbeat\",\"uptime_ms\":%lu}\n", (unsigned long)now);
  }

  if (tilt.changed(now)) sendReading("tilt", tilt.state, "bool");

  const bool motionChanged = motion.changed(now);
  if (!motionReady && now >= MOTION_WARM_UP_MS) {
    motionReady = true;
    sendMotion();
  } else if (motionReady && motionChanged) {
    sendMotion();
  }

  if (now - lastLightCheck >= LIGHT_MS) {
    lastLightCheck = now;
    const int light = readLight();
    if (abs(light - lastLight) >= LIGHT_CHANGE) sendLight(light);
  }

  if (now - lastReport >= REPORT_MS) {
    lastReport += REPORT_MS;
    sendLight(readLight());
    sendReading("tilt", tilt.state, "bool");
    sendMotion();
    dhtTriesLeft = DHT_TRIES;
    tryDht(now);
  } else if (dhtTriesLeft > 0 && now - lastDhtTry >= DHT_RETRY_MS) {
    tryDht(now);
  }
}
