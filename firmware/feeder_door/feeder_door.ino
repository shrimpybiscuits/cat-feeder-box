// Cat feeder door controller
// ESP32 + RDM6300 (125 kHz RFID) + SG90 servo + reed switch on the flap
//
// Library needed: "ESP32Servo" (Arduino IDE > Library Manager)
//
// WIRING
//   RDM6300 5V  -> ESP32 VIN (5V)
//   RDM6300 GND -> ESP32 GND
//   RDM6300 TX  -> ESP32 GPIO16, THROUGH A VOLTAGE DIVIDER (the reader outputs 5V,
//                  the ESP32 pin wants 3.3V): TX --[1k]--+--[2k]-- GND, GPIO16 at the "+"
//   SG90 red    -> ESP32 VIN (5V)    SG90 brown -> GND    SG90 orange -> GPIO13
//   Reed switch -> between GPIO27 and GND (magnet on flap bottom, switch on sill)
//
// FIRST RUN
//   1. Open Serial Monitor at 115200. Hold a tag to the coil. Copy the number it prints
//      into ALLOWED_TAGS below and upload again.
//   2. Tune LOCK_ANGLE / UNLOCK_ANGLE so the horn crosses the door edge when locked and
//      clears it when unlocked WITHOUT touching the far servo post (about 60 degrees apart).

#include <ESP32Servo.h>

// ---------------- settings ----------------
const uint32_t ALLOWED_TAGS[] = { 0x00000000 };   // replace with your tag number(s)
const int LOCK_ANGLE   = 90;     // horn across the door edge
const int UNLOCK_ANGLE = 30;     // horn rotated clear of the door
const unsigned long UNLOCK_WINDOW_MS = 15000;  // stay unlocked this long waiting for her to push
const unsigned long CLOSE_SETTLE_MS  = 1000;   // flap must read closed this long before locking
const unsigned long SERVO_MOVE_MS    = 500;    // time to let the servo finish, then power it down

const int PIN_RFID_RX = 16;
const int PIN_SERVO   = 13;
const int PIN_REED    = 27;
const bool REED_CLOSED_LEVEL = LOW;  // LOW when magnet is at the switch (normally-open reed to GND)
// -------------------------------------------

enum State { LOCKED, UNLOCKED_WAITING, DOOR_OPEN };
State state = LOCKED;

Servo servo;
bool servoAttached = false;
unsigned long servoMovedAt = 0;
unsigned long unlockedAt = 0;
unsigned long closedSince = 0;   // when the flap last started reading closed (0 = currently open)

// ---------- servo ----------
void moveServo(int angle) {
  if (!servoAttached) { servo.attach(PIN_SERVO, 500, 2400); servoAttached = true; }
  servo.write(angle);
  servoMovedAt = millis();
}
void serviceServo() {   // cut the signal after the move so the servo doesn't buzz
  if (servoAttached && millis() - servoMovedAt > SERVO_MOVE_MS) { servo.detach(); servoAttached = false; }
}

// ---------- door switch ----------
bool doorClosedNow() { return digitalRead(PIN_REED) == REED_CLOSED_LEVEL; }
void serviceDoor() {
  if (doorClosedNow()) { if (closedSince == 0) closedSince = millis(); }
  else closedSince = 0;
}
bool doorSettledClosed() { return closedSince != 0 && millis() - closedSince >= CLOSE_SETTLE_MS; }

// ---------- RDM6300 ----------
// Frame: 0x02, 10 hex chars (2 version + 8 tag), 2 hex chars checksum, 0x03
char frame[12];
int framePos = -1;   // -1 = waiting for start byte

int hexVal(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  return -1;
}

// Returns true and sets tag when a complete, checksum-valid frame has arrived.
bool readTag(uint32_t &tag) {
  while (Serial2.available()) {
    int c = Serial2.read();
    if (c == 0x02) { framePos = 0; continue; }
    if (framePos < 0) continue;
    if (c == 0x03) {
      bool ok = (framePos == 12);
      framePos = -1;
      if (!ok) continue;
      uint8_t bytes[6];
      for (int i = 0; i < 6; i++) {
        int hi = hexVal(frame[2 * i]), lo = hexVal(frame[2 * i + 1]);
        if (hi < 0 || lo < 0) { ok = false; break; }
        bytes[i] = (hi << 4) | lo;
      }
      if (!ok) continue;
      uint8_t sum = bytes[0] ^ bytes[1] ^ bytes[2] ^ bytes[3] ^ bytes[4];
      if (sum != bytes[5]) continue;
      tag = ((uint32_t)bytes[1] << 24) | ((uint32_t)bytes[2] << 16) | ((uint32_t)bytes[3] << 8) | bytes[4];
      return true;
    }
    if (framePos < 12) frame[framePos++] = (char)c; else framePos = -1;
  }
  return false;
}

bool tagAllowed(uint32_t tag) {
  for (unsigned i = 0; i < sizeof(ALLOWED_TAGS) / sizeof(ALLOWED_TAGS[0]); i++)
    if (ALLOWED_TAGS[i] == tag && tag != 0) return true;
  return false;
}

// ---------- state changes ----------
void lockDoor()   { moveServo(LOCK_ANGLE);   state = LOCKED;           Serial.println("LOCKED"); }
void unlockDoor() { moveServo(UNLOCK_ANGLE); state = UNLOCKED_WAITING; unlockedAt = millis(); Serial.println("UNLOCKED"); }

void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, PIN_RFID_RX, -1);
  pinMode(PIN_REED, INPUT_PULLUP);
  delay(200);
  if (doorClosedNow()) {
    lockDoor();
  } else {                      // powered up with the flap open: don't swing the horn into it
    moveServo(UNLOCK_ANGLE);
    state = DOOR_OPEN;
    Serial.println("Start: flap open, waiting for it to close");
  }
}

void loop() {
  serviceServo();
  serviceDoor();

  uint32_t tag;
  bool gotAllowed = false;
  static uint32_t lastPrinted = 0; static unsigned long lastPrintAt = 0;
  if (readTag(tag)) {
    if (tag != lastPrinted || millis() - lastPrintAt > 2000) {   // reader repeats while tag is present
      Serial.printf("Tag: 0x%08lX %s\n", (unsigned long)tag, tagAllowed(tag) ? "(allowed)" : "(not allowed)");
      lastPrinted = tag; lastPrintAt = millis();
    }
    gotAllowed = tagAllowed(tag);
  }

  switch (state) {
    case LOCKED:
      // Rule 1: allowed tag unlocks. (Flap may still swing OUT while locked; that's her leaving.)
      if (gotAllowed && doorClosedNow()) unlockDoor();
      break;

    case UNLOCKED_WAITING:
      if (gotAllowed) unlockedAt = millis();                 // Rule 1: another read restarts the timer
      if (!doorClosedNow()) {                                // Rule 2: flap opened, stop the timer
        state = DOOR_OPEN;
        Serial.println("Flap opened");
      } else if (millis() - unlockedAt >= UNLOCK_WINDOW_MS) {
        lockDoor();                                          // Rule 4: nobody came in; flap is closed, safe to lock
      }
      break;

    case DOOR_OPEN:
      // Rules 3 and 5: lock only once the flap has read closed for a full second
      if (doorSettledClosed()) lockDoor();
      break;
  }
}
