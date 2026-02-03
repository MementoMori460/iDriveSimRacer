#include "LiquidCrystal_Soft.h"
#include <Arduino.h>
#include <Keyboard.h>
#include <SPI.h>
#include <mcp_can.h>

// -----------------------------------------------------------
// SETTINGS
// -----------------------------------------------------------
#define SDA_PIN 4
#define SCL_PIN 5
#define I2C_ADDR 0x27
const int SPI_CS_PIN = 9;

LiquidCrystal_Soft lcd(I2C_ADDR, SDA_PIN, SCL_PIN);
MCP_CAN CAN0(SPI_CS_PIN);

unsigned long lastKeepAlive = 0;
long lastRotaryValue = -1;

// --- TELEMETRY VARIABLES ---
String gameGear = "-";
String gameSpd = "0";
String lapCur = "-:--.--";
String lapLast = "-:--.--";
String lapBest = "-:--.--";
String lapDelta = "+0.00";
String gameTC = "-";
String gameBias = "-";
String gameLap = "-";
String gameABS = "-";
String gameMap = "-";

// RPM & PIT Logic
int gameRPM = 0;
int gameMaxRPM = 8000;
int gamePit = 0;
bool shiftLightState = false;
unsigned long lastFlashTime = 0;

// --- STATE MANAGEMENT ---
int currentControlMode = 2; // Default TC

// Race Mode State
bool inRaceScreenMode = true; // DEFAULT: Start in Drive Mode
int raceScreenPage = 0;

// Message Overlay Timer
unsigned long messageTimer = 0;
unsigned long animationTimer = 0;

// Joystick Button Timing
unsigned long joyPressTime = 0;
unsigned long lastMenuCycle = 0; // GLOBAL DEBOUNCE
bool joyHeld = false;
bool joyPressed = false;

// Button Hold Timing (For Ignition)
unsigned long btnPressTime = 0;

// Stick Gear Latches
bool gearUpLatched = false;
bool gearDownLatched = false;

// Update LCD
void updateLCD() {
  if (millis() < messageTimer)
    return;

  lcd.clear();

  // 1. SETTINGS MODE (MFD)
  if (!inRaceScreenMode) {
    lcd.setCursor(0, 0);

    if (currentControlMode == 0)
      lcd.print("FFB GAIN");
    else if (currentControlMode == 1)
      lcd.print("ABS LEVEL");
    else if (currentControlMode == 2)
      lcd.print("TC LEVEL");
    else if (currentControlMode == 3)
      lcd.print("BRAKE BIAS");
    else if (currentControlMode == 4)
      lcd.print("ENGINE MAP");

    lcd.setCursor(0, 1);
    lcd.print("T:");
    lcd.print(gameTC);
    lcd.print(" ");
    lcd.print("A:");
    lcd.print(gameABS);
    lcd.print(" ");
    lcd.print("M:");
    lcd.print(gameMap);
    lcd.print(" ");
    lcd.print("B:");
    lcd.print(gameBias);
  }

  // 2. DRIVE MODE (GEAR/INFO)
  else {
    // PIT LIMITER OVERRIDE
    if (gamePit == 1) {
      lcd.setCursor(0, 0);
      lcd.print("!!! PIT LIMIT !!!");
      lcd.setCursor(0, 1);
      lcd.print("SPD: ");
      lcd.print(gameSpd);
      return; // Pit modundayken baska sey yazma
    }

    if (raceScreenPage == 0) { // MAIN
      lcd.setCursor(0, 0);
      lcd.print("SPD: ");
      lcd.print(gameSpd);
      lcd.print(" kmh");
      lcd.setCursor(0, 1);
      lcd.print("GEAR: ");
      lcd.print(gameGear);
      lcd.print("  LAP:");
      lcd.print(gameLap);
    } else if (raceScreenPage == 1) { // CURRENT
      lcd.setCursor(0, 0);
      lcd.print("CURRENT LAP:");
      lcd.setCursor(0, 1);
      lcd.print(lapCur);
    } else if (raceScreenPage == 2) { // LAST
      lcd.setCursor(0, 0);
      lcd.print("LAST LAP:");
      lcd.setCursor(0, 1);
      lcd.print(lapLast);
    } else if (raceScreenPage == 3) { // BEST
      lcd.setCursor(0, 0);
      lcd.print("BEST LAP:");
      lcd.setCursor(0, 1);
      lcd.print(lapBest);
    } else if (raceScreenPage == 4) { // DELTA
      lcd.setCursor(0, 0);
      lcd.print("DELTA BEST:");
      lcd.setCursor(0, 1);
      lcd.print(lapDelta);
    }
  }
}

// SimHub Parser
void parseSerial() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');
    input.trim();

    int idx;
    if ((idx = input.indexOf("G:")) != -1)
      gameGear = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("S:")) != -1)
      gameSpd = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("C:")) != -1)
      lapCur = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("L:")) != -1)
      lapLast = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("BS:")) != -1)
      lapBest = input.substring(idx + 3, input.indexOf('|', idx));
    if ((idx = input.indexOf("D:")) != -1)
      lapDelta = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("T:")) != -1)
      gameTC = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("F:")) != -1)
      gameBias = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("M:")) != -1)
      gameMap = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("A:")) != -1)
      gameABS = input.substring(idx + 2, input.indexOf('|', idx));
    if ((idx = input.indexOf("LP:")) != -1)
      gameLap = input.substring(idx + 3, input.indexOf('|', idx));

    // PREMIUM FEATURES PARSING
    if ((idx = input.indexOf("R:")) != -1)
      gameRPM = input.substring(idx + 2, input.indexOf('|', idx)).toInt();
    if ((idx = input.indexOf("MR:")) != -1)
      gameMaxRPM = input.substring(idx + 3, input.indexOf('|', idx)).toInt();
    if ((idx = input.indexOf("P:")) != -1)
      gamePit = input.substring(idx + 2).toInt();

    // Refresh Logic
    if (inRaceScreenMode) {
      static unsigned long lastRefresh = 0;
      if (millis() - lastRefresh > 200) {
        updateLCD();
        lastRefresh = millis();
      }
    }
  }
}

void setup() {
  Serial.begin(115200);
  lcd.begin(16, 2);
  lcd.backlight(); // JUMPER TAKILI OLMALI
  lcd.print("iDrive Pro");
  lcd.setCursor(0, 1);
  lcd.print("Hold Stick 0.6s");

  delay(2000);
  Keyboard.begin();

  if (CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_16MHZ) == CAN_OK)
    ;
  else
    CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_8MHZ);

  CAN0.setMode(MCP_NORMAL);

  byte wake[] = {0xFD, 0x00};
  CAN0.sendMsgBuf(0x202, 0, 2, wake);

  updateLCD();
}

long unsigned int rxId;
unsigned char len = 0;
unsigned char rxBuf[8];

void showMessage(const char *line1, const char *line2) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(line1);
  lcd.setCursor(0, 1);
  lcd.print(line2);
  messageTimer = millis() + 600;
}

void showAnimation(bool right) {
  if (!inRaceScreenMode && messageTimer == 0) {
    lcd.setCursor(14, 0);
    if (right)
      lcd.print(">>");
    else
      lcd.print("<<");
  }
}

void pressKey(char key, bool shift = false, bool ctrl = false) {
  if (ctrl)
    Keyboard.press(KEY_LEFT_CTRL);
  if (shift)
    Keyboard.press(KEY_LEFT_SHIFT);
  Keyboard.press(key);
  delay(50);
  Keyboard.releaseAll();
}
void pressSpecial(uint8_t key) {
  Keyboard.press(key);
  delay(50);
  Keyboard.releaseAll();
}

void loop() {
  parseSerial();

  // --- PREMIUM FEATURE: SHIFT LIGHT & PIT FLASH ---
  // Jumper takili olsa bile I2C uzerinden backlight kapatip acilabilir.
  // RPM > %96 ise veya PIT MODE ise Flaş yap
  bool shouldFlash = false;

  if (gamePit == 1)
    shouldFlash = true; // Pit Limiter
  else if (gameMaxRPM > 0 && gameRPM > (gameMaxRPM * 0.96))
    shouldFlash = true; // Shift Light

  if (shouldFlash) {
    if (millis() - lastFlashTime > 80) { // Hizli Flas (80ms)
      lastFlashTime = millis();
      shiftLightState = !shiftLightState;
      if (shiftLightState)
        lcd.backlight();
      else
        lcd.noBacklight();
    }
  } else {
    // Flas modu bittiyse isigi sabit ac
    if (!shiftLightState) {
      lcd.backlight();
      shiftLightState = true;
    }
  }
  // ------------------------------------------------

  // Keep Alive
  if (millis() - lastKeepAlive > 1000) {
    lastKeepAlive = millis();
    byte keepAlive[] = {0x63};
    CAN0.sendMsgBuf(0x563, 0, 1, keepAlive);
    byte lightMsg[] = {0xFD, 0x00};
    CAN0.sendMsgBuf(0x202, 0, 2, lightMsg);
  }

  if (messageTimer > 0 && millis() > messageTimer) {
    messageTimer = 0;
    updateLCD();
  }

  // JOYSTICK HOLD CHECK
  if (joyPressed) {
    if (!joyHeld && (millis() - joyPressTime > 600)) {
      joyHeld = true;
      inRaceScreenMode = !inRaceScreenMode; // Toggle Mode
      if (inRaceScreenMode)
        showMessage(">> DRIVE MODE <<", "Stick: GEARS");
      else
        showMessage(">> SETUP MODE <<", "Stick: MFD");
      lcd.noBacklight();
      delay(100);
      lcd.backlight();
    }
  }

  if (CAN0.checkReceive() == CAN_MSGAVAIL) {
    CAN0.readMsgBuf(&rxId, &len, rxBuf);

    if (rxId == 0x5E7 && rxBuf[4] != 0x01) {
      byte resp[] = {0x1D, 0xE1, 0x00, 0xF0, 0xFF, 0x7F, 0xDE, rxBuf[3]};
      CAN0.sendMsgBuf(0x273, 0, 8, resp);
    } else if (rxId == 0x264) {
      long currentRotary = (long)rxBuf[4] * 256 + rxBuf[3];
      if (lastRotaryValue == -1)
        lastRotaryValue = currentRotary;

      if (currentRotary != lastRotaryValue) {
        bool isRight = currentRotary > lastRotaryValue;

        if (inRaceScreenMode) {
          if (isRight) {
            raceScreenPage++;
            if (raceScreenPage > 4)
              raceScreenPage = 0;
          } else {
            raceScreenPage--;
            if (raceScreenPage < 0)
              raceScreenPage = 4;
          }
          updateLCD();
        } else {
          showAnimation(isRight);
          if (currentControlMode == 0) {
            if (isRight)
              pressSpecial(223);
            else
              pressSpecial(222);
          } else if (currentControlMode == 1) {
            if (isRight)
              pressKey('a', true);
            else
              pressKey('a', false, true);
          } else if (currentControlMode == 2) {
            if (isRight)
              pressKey('t', true);
            else
              pressKey('t', false, true);
          } else if (currentControlMode == 3) {
            if (isRight)
              pressKey('b', true);
            else
              pressKey('b', false, true);
          } else if (currentControlMode == 4) {
            if (isRight)
              pressKey('e', true);
            else
              pressKey('e', false, true);
          }
        }
        lastRotaryValue = currentRotary;
      }
    } else if (rxId == 0x267) {
      byte event = rxBuf[3];
      byte type = rxBuf[4];
      byte btn = rxBuf[5];

      if (type == 0xDD) { // JOYSTICK DIRECTIONS
        if (inRaceScreenMode) {
          if (event == 0x11) {
            if (!gearUpLatched) {
              pressKey(' ');
              showMessage("GEAR +", "^ ^ ^");
              gearUpLatched = true;
            }
          } else if (event == 0x41) {
            if (!gearDownLatched) {
              pressSpecial(KEY_LEFT_ALT);
              showMessage("GEAR -", "v v v");
              gearDownLatched = true;
            }
          } else if (event == 0x81) {
            Keyboard.press('h');
            showMessage("HANDBRAKE", "HOLDING...");
          } else if (event == 0x21) {
            Keyboard.press('c');
            showMessage("CLUTCH", "HOLDING...");
          } else if (event == 0x00) {
            gearUpLatched = false;
            gearDownLatched = false;
            Keyboard.release('h');
            Keyboard.release('c');
          }
        } else {
          if (event == 0x11)
            pressSpecial(KEY_UP_ARROW);
          else if (event == 0x21)
            pressSpecial(KEY_RIGHT_ARROW);
          else if (event == 0x41)
            pressSpecial(KEY_DOWN_ARROW);
          else if (event == 0x81)
            pressSpecial(KEY_LEFT_ARROW);
        }
      } else if (type == 0xDE && btn == 0x01) { // JOYSTICK CLICK
        if (event == 0x01) {
          joyPressTime = millis();
          joyPressed = true;
          joyHeld = false;
        } else if (event == 0x00) {
          bool wasPressed = joyPressed;
          joyPressed = false;
          if (wasPressed && !joyHeld) {
            if (inRaceScreenMode) {
              pressKey('h', false, false);
              showMessage("HORN", "BEEP BEEP");
            } else {
              if (millis() - lastMenuCycle > 500) {
                lastMenuCycle = millis();
                currentControlMode++;
                if (currentControlMode > 4)
                  currentControlMode = 0;
                updateLCD();
              }
            }
          }
        }
      } else if (type == 0xC0) {
        if (event == 0x01) {
          btnPressTime = millis(); // Mark button press time

          if (btn == 0x04) {
            pressKey('l', false, false);
            showMessage("LIGHTS", "TOGGLE");
          } else if (btn == 0x01) {
            inRaceScreenMode = false;
            currentControlMode = 0;
            updateLCD();
          } else if (btn == 0x10) {
            inRaceScreenMode = false;
            currentControlMode = 1;
            updateLCD();
          } else if (btn == 0x40) {
            inRaceScreenMode = false;
            currentControlMode = 2;
            updateLCD();
          } else if (btn == 0x08) {
            inRaceScreenMode = false;
            currentControlMode = 3;
            updateLCD();
          }

          // NAV BUTTON (IGNITION HOLD FEATURE)
          else if (btn == 0x20) {
            // We will check release via timer, but for now just Setup Mode
            // Switch for short press Actual Ignition Logic usually needs
            // 'Hold', implementing simple switch for now
            inRaceScreenMode = false;
            currentControlMode = 4;
            updateLCD();
            // IGNITION SHORTCUT (Shift + I)
            // pressKey('i', true, false);
            // showMessage("IGNITION", "START");
          }

          else if (btn == 0x02) {
            pressSpecial(KEY_ESC);
            showMessage("PAUSE", "");
          }
        }
      }
    }
  }
}