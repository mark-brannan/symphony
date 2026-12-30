// Bench sketch for bench-test.md: prints the dry-bilge probe and pump current,
// and runs the pump on request. Bench only; the boat's firmware is separate.
//
// Serial Monitor at 115200. Send one letter:
//   p  run the pump until the current drops or the time limit
//   a  automatic on/off: check the probe every CHECK_EVERY_S, pump if wet
//   s  stop the pump and turn automatic off

#include <Wire.h>

const int DRIVE = 16, SENSE = 34, PUMP = 19, SDA_PIN = 21, SCL_PIN = 22;

// ---- set these from tests 1 and 2 ----
const float WET_BELOW_V = 1.2;    // probe volts under this count as wet
const float DRY_BELOW_A = 0.0;    // 0 = not measured yet, so the pump will not run
const float SHUNT_OHMS = 0.010;   // sensor's shunt: R010 = 0.010, R100 = 0.100

const uint32_t PRIME_S = 20;        // ignore low current for this long
const uint32_t LOW_HOLD_S = 5;      // low current must last this long
const uint32_t MAX_RUN_S = 60;      // always stop here
const uint32_t CHECK_EVERY_S = 120; // automatic mode

const uint8_t INA = 0x40;

bool pumpOn = false, automatic = false, probeMustDry = false;
uint32_t startedMs = 0, lowSinceMs = 0, lastCheckMs = 0, lastPrintMs = 0;

bool inaWrite(uint8_t reg, uint16_t value) {
  Wire.beginTransmission(INA);
  Wire.write(reg);
  Wire.write(value >> 8);
  Wire.write(value & 0xFF);
  return Wire.endTransmission() == 0;
}

// Amps, or NAN when the sensor does not answer.
float readAmps() {
  Wire.beginTransmission(INA);
  Wire.write(0x01);
  if (Wire.endTransmission() != 0 || Wire.requestFrom(INA, (uint8_t)2) != 2) return NAN;
  uint16_t hi = Wire.read(), lo = Wire.read();
  return (int16_t)((hi << 8) | lo) * 2.5e-6f / SHUNT_OHMS;
}

float readProbeVolts() {
  digitalWrite(DRIVE, HIGH);
  delay(10);
  float v = analogReadMilliVolts(SENSE) / 1000.0f;
  digitalWrite(DRIVE, LOW);
  return v;
}

const char* probeName(float v) {
  return v > 2.9f ? "BROKEN" : v < WET_BELOW_V ? "wet" : "dry";
}

void setPump(bool on, const char* why) {
  digitalWrite(PUMP, on ? HIGH : LOW);
  if (on != pumpOn) Serial.printf("# pump %s: %s\n", on ? "ON" : "off", why);
  pumpOn = on;
}

void startPump(const char* why) {
  if (pumpOn) return;
  if (DRY_BELOW_A <= 0) { Serial.println("# set DRY_BELOW_A from test 1 first"); return; }
  if (isnan(readAmps())) { Serial.println("# no current sensor, pump not started"); return; }
  startedMs = millis();
  lowSinceMs = 0;
  setPump(true, why);
}

void setup() {
  digitalWrite(PUMP, LOW);
  pinMode(PUMP, OUTPUT);
  digitalWrite(DRIVE, LOW);
  pinMode(DRIVE, OUTPUT);
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  inaWrite(0x00, 0x4727);  // continuous, average of 64 samples
  Serial.println("seconds,probe_V,probe,pump_A,pump");
}

void loop() {
  uint32_t now = millis();

  switch (Serial.read()) {
    case 'p': startPump("asked"); break;
    case 's': automatic = false; setPump(false, "asked"); break;
    case 'a':
      automatic = !automatic;
      lastCheckMs = now - CHECK_EVERY_S * 1000;  // first check at once
      Serial.printf("# automatic %s\n", automatic ? "on" : "off");
      break;
  }

  if (pumpOn) {
    float amps = readAmps();
    uint32_t ran = now - startedMs;
    if (isnan(amps)) {
      setPump(false, "current sensor lost");
    } else if (amps < -0.2f) {
      setPump(false, "current negative: swap the sensor's IN+ and IN-");
    } else if (ran >= MAX_RUN_S * 1000) {
      setPump(false, "time limit");
      probeMustDry = true;
    } else if (amps >= DRY_BELOW_A || ran < PRIME_S * 1000) {
      lowSinceMs = 0;
    } else if (lowSinceMs == 0) {
      lowSinceMs = now;
    } else if (now - lowSinceMs >= LOW_HOLD_S * 1000) {
      setPump(false, "current low");
      probeMustDry = true;  // no automatic restart until the probe reads dry
    }
    lastCheckMs = now;  // the wait starts when the pump stops
  } else if (automatic && now - lastCheckMs >= CHECK_EVERY_S * 1000) {
    lastCheckMs = now;
    float v = readProbeVolts();
    if (v >= WET_BELOW_V) probeMustDry = false;
    else if (!probeMustDry) startPump("probe wet");
  }

  if (now - lastPrintMs >= 1000) {
    lastPrintMs = now;
    float v = readProbeVolts();
    Serial.printf("%lu,%.2f,%s,%.2f,%s\n", (unsigned long)(now / 1000), v, probeName(v), readAmps(), pumpOn ? "on" : "off");
  }
  delay(50);
}
