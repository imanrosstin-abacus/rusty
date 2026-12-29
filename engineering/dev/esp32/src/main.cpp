// Rusty's ESP32: reads the sensors, sends one JSON line per message over USB, and turns the wheels.
// Line format: README.md. Wiring: design/wiring/phase-1-sense.md.
#include <Arduino.h>
#include <DHT.h>
#include <esp_timer.h>
#include <math.h>

#include "command.h"

static const char FIRMWARE[] = "0.4.0";

static const uint8_t DHT_PIN = 4;
static const uint8_t LIGHT_PIN = 34;
static const uint8_t TILT_PIN = 14;
static const uint8_t MOTION_PIN = 35;
static const uint8_t LEFT_SERVO_PIN = 25;
static const uint8_t RIGHT_SERVO_PIN = 26;

static const uint32_t REPORT_MS = 10000;        // heartbeat and every reading
static const uint32_t LIGHT_MS = 500;           // how often the light is checked for a change
static const int LIGHT_CHANGE = 400;            // of 4095. Smaller changes wait for the next report
static const uint32_t FIRST_REPORT_MS = 2000;   // the DHT11 needs a moment after power-on
static const uint32_t DHT_RETRY_MS = 2000;      // the DHT11 can't be read more often
static const uint8_t DHT_TRIES = 3;
static const uint32_t MOTION_WARM_UP_MS = 60000;
static const uint32_t BOUNCE_MS = 50;           // a change must last this long to count

static const uint32_t COMMAND_MS = 200;         // without a new command for this long, the wheels stop
static const uint8_t LEFT_CHANNEL = 0;          // of the ESP32's signal generator
static const uint8_t RIGHT_CHANNEL = 1;
static const uint32_t SERVO_HZ = 50;
static const uint8_t SERVO_BITS = 16;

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

// The wheels

static LineReader fromPi;
static Command driving = {0, 0};
static const char *whyStopped = "start";        // nullptr after a command
static esp_timer_handle_t stopTimer;
static volatile bool commandMissing = false;

static void turn(uint8_t channel, int speed) {
  ledcWrite(channel, (uint32_t)pulseUs(speed) * (1UL << SERVO_BITS) / (1000000UL / SERVO_HZ));
}

static void turnBoth(Command command) {
  turn(LEFT_CHANNEL, command.left);
  turn(RIGHT_CHANNEL, -command.right);  // it is mounted the other way round
}

// The system calls this, not loop(). So the wheels stop even when loop() hangs.
static void stopWithoutCommand(void *) {
  turnBoth({0, 0});
  commandMissing = true;
}

static void sendDriving() {
  if (whyStopped) {
    Serial.printf("{\"type\":\"drive\",\"left\":0,\"right\":0,\"stopped\":\"%s\"}\n", whyStopped);
  } else {
    Serial.printf("{\"type\":\"drive\",\"left\":%d,\"right\":%d}\n", driving.left, driving.right);
  }
}

static void stopBecause(const char *why) {
  turnBoth({0, 0});
  driving = {0, 0};
  if (whyStopped) return;  // it stands already
  whyStopped = why;
  sendDriving();
}

static void beginDriving() {
  const uint8_t pins[] = {LEFT_SERVO_PIN, RIGHT_SERVO_PIN};
  for (uint8_t channel : {LEFT_CHANNEL, RIGHT_CHANNEL}) {
    ledcSetup(channel, SERVO_HZ, SERVO_BITS);
    turn(channel, 0);  // before the pin gets the signal
    ledcAttachPin(pins[channel], channel);
  }
  esp_timer_create_args_t timer = {};
  timer.callback = stopWithoutCommand;
  timer.name = "stop";
  ESP_ERROR_CHECK(esp_timer_create(&timer, &stopTimer));
}

static void follow(Command command) {
  esp_timer_stop(stopTimer);
  commandMissing = false;
  if (esp_timer_start_once(stopTimer, COMMAND_MS * 1000ULL) != ESP_OK) {
    stopBecause("no timer");
    return;
  }
  turnBoth(command);
  const bool isNew = whyStopped || command.left != driving.left || command.right != driving.right;
  driving = command;
  whyStopped = nullptr;
  if (isNew) sendDriving();
}

static void listenToPi() {
  while (Serial.available()) {
    if (!fromPi.add(Serial.read())) continue;
    Command command;
    if (parseCommand(fromPi.line(), command)) {
      follow(command);
    } else {
      esp_timer_stop(stopTimer);
      stopBecause("broken line");
    }
  }
  if (commandMissing) {
    commandMissing = false;
    stopBecause("no command");
  }
}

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
  beginDriving();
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
  listenToPi();
  const uint32_t now = millis();

  if (now - lastHeartbeat >= REPORT_MS) {
    lastHeartbeat += REPORT_MS;
    Serial.printf("{\"type\":\"heartbeat\",\"uptime_ms\":%lu}\n", (unsigned long)now);
    sendDriving();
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
