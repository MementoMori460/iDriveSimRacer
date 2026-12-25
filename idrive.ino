#include "LiquidCrystal_Soft.h"
#include "HIDGamepad.h"
#include "HIDMedia.h"
#include <Arduino.h>
#include <EEPROM.h>
#include <Keyboard.h>
#include <SPI.h>
#include <avr/pgmspace.h>
#include <mcp_can.h>
#include <stdlib.h>
#include <string.h>

// -----------------------------------------------------------
// HARDWARE SETTINGS
// -----------------------------------------------------------
#define SDA_PIN 4
#define SCL_PIN 5
#define I2C_ADDR 0x27
const int SPI_CS_PIN = 9;

#define EXT_INPUT_COUNT 6
const uint8_t EXT_PINS[EXT_INPUT_COUNT] = {6, 7, 8, A0, A1, A2};
const unsigned long EXT_DEBOUNCE_MS = 30UL;
#define EXT_USB_KILL_INDEX 2 // Switch 3 (D8): LOW = ON (active), HIGH = OFF (full USB & system shutdown)

LiquidCrystal_Soft lcd(I2C_ADDR, SDA_PIN, SCL_PIN);
MCP_CAN CAN0(SPI_CS_PIN);
HIDGamepad_ Gamepad;
HIDMedia_ Media;

// -----------------------------------------------------------
// ACTION BINDING & EEPROM CONFIGURATION
// -----------------------------------------------------------
#define NUM_SLOTS 36
#define CONFIG_MAGIC 0x49445232UL // "IDR2"
#define CONFIG_VERSION 10
#define NUM_CUSTOM_MSGS 5

enum ActionType : uint8_t {
  ACT_NONE = 0,
  ACT_KEY = 1,
  ACT_GAMEPAD = 2,
  ACT_INTERNAL = 3
};

enum ModifierMask : uint8_t {
  MOD_CTRL = 0x01,
  MOD_SHIFT = 0x02,
  MOD_ALT = 0x04,
  MOD_GUI = 0x08
};

enum BindingFlags : uint8_t {
  FLAG_HOLD = 0x01,
  FLAG_BOTH_EDGES = 0x02
};

enum InternalAction : uint8_t {
  INT_NONE = 0,
  INT_PAGE_NEXT = 1,
  INT_PAGE_PREV = 2,
  INT_MODE_NEXT = 3,
  INT_SELECT_FFB = 4,
  INT_SELECT_ABS = 5,
  INT_SELECT_TC = 6,
  INT_SELECT_BIAS = 7,
  INT_SELECT_MAP = 8,
  INT_CYCLE_MODE = 9,
  INT_SELECT_PITFLASH = 10
};

enum OperatingMode : uint8_t {
  MODE_WINDOWS = 0,
  MODE_SETUP = 1,
  MODE_DRIVE = 2
};

enum SlotIndex : uint8_t {
  SLOT_DRV_UP = 0,
  SLOT_DRV_DOWN = 1,
  SLOT_DRV_LEFT = 2,
  SLOT_DRV_RIGHT = 3,
  SLOT_DRV_CLICK = 4,
  SLOT_DRV_ROT_CW = 5,
  SLOT_DRV_ROT_CCW = 6,
  SLOT_SET_UP = 7,
  SLOT_SET_DOWN = 8,
  SLOT_SET_LEFT = 9,
  SLOT_SET_RIGHT = 10,
  SLOT_SET_CLICK = 11,
  SLOT_SET_FFB_INC = 12,
  SLOT_SET_FFB_DEC = 13,
  SLOT_SET_ABS_INC = 14,
  SLOT_SET_ABS_DEC = 15,
  SLOT_SET_TC_INC = 16,
  SLOT_SET_TC_DEC = 17,
  SLOT_SET_BIAS_INC = 18,
  SLOT_SET_BIAS_DEC = 19,
  SLOT_SET_MAP_INC = 20,
  SLOT_SET_MAP_DEC = 21,
  SLOT_BTN_MENU = 22,
  SLOT_BTN_MEDIA = 23,
  SLOT_BTN_TEL = 24,
  SLOT_BTN_RADIO = 25,
  SLOT_BTN_NAV_SHORT = 26,
  SLOT_BTN_NAV_LONG = 27,
  SLOT_BTN_OPTION = 28,
  SLOT_BTN_BACK = 29,
  SLOT_EXT_SW1 = 30,  // D6
  SLOT_EXT_SW2 = 31,  // D7
  SLOT_EXT_SW3 = 32,  // D8
  SLOT_EXT_BTN1 = 33, // A0
  SLOT_EXT_BTN2 = 34, // A1
  SLOT_EXT_BTN3 = 35  // A2
};

struct ActionBinding {
  uint8_t type;
  uint8_t modifiers;
  uint8_t code;
  uint8_t flags;
  char label[10];
};

struct ConfigHeader {
  uint32_t magic;
  uint8_t version;
  uint8_t count;
  uint16_t checksum;
};

struct ExtraSettings {
  uint16_t pitFlashMs; // 0 = off (solid light), 40..1000 = half-period ms
  uint8_t idleSleep;   // 1 = turn off LCD backlight when SimHub is disconnected
  uint8_t idleMedia;   // 1 = Volume/Media control when SimHub is disconnected
  uint8_t usbSleep;    // 1 = turn off iDrive & LCD lights when USB host is inactive
};

enum CustomMsgId : uint8_t {
  MSG_BOOT = 0,
  MSG_HELLO = 1,
  MSG_BYE = 2,
  MSG_READY = 3,
  MSG_WAIT = 4
};

struct CustomMsg {
  char l1[17];
  char l2[17];
};

const CustomMsg DEFAULT_MSGS[NUM_CUSTOM_MSGS] PROGMEM = {
    {"iDrive Pro V2", "OPTION: Mode"},       // 0: Boot
    {"SIMHUB CONNECTED", "READY TO RACE"},   // 1: SimHub Connect ($HELLO)
    {"SIMHUB CLOSED", "SEE YOU SOON"},       // 2: SimHub Disconnect ($BYE)
    {" READY TO RACE  ", ""},                // 3: Ready To Race (GR=0)
    {" WAITING SIMHUB ", ""}                 // 4: Waiting SimHub
};

const ActionBinding DEFAULT_BINDINGS[NUM_SLOTS] PROGMEM = {
    {ACT_KEY, 0, ' ', 0, "GEAR +"},                   // 0: Drive Stick Up
    {ACT_KEY, 0, KEY_LEFT_ALT, 0, "GEAR -"},          // 1: Drive Stick Down
    {ACT_KEY, 0, 'h', FLAG_HOLD, "HANDBRAKE"},        // 2: Drive Stick Left
    {ACT_KEY, 0, 'c', FLAG_HOLD, "CLUTCH"},           // 3: Drive Stick Right
    {ACT_KEY, 0, 'k', 0, "HORN"},                     // 4: Drive Stick Click
    {ACT_INTERNAL, 0, INT_PAGE_NEXT, 0, ""},          // 5: Drive Rotary CW
    {ACT_INTERNAL, 0, INT_PAGE_PREV, 0, ""},          // 6: Drive Rotary CCW
    {ACT_KEY, 0, KEY_UP_ARROW, 0, ""},                // 7: Setup Stick Up
    {ACT_KEY, 0, KEY_DOWN_ARROW, 0, ""},              // 8: Setup Stick Down
    {ACT_KEY, 0, KEY_LEFT_ARROW, 0, ""},              // 9: Setup Stick Left
    {ACT_KEY, 0, KEY_RIGHT_ARROW, 0, ""},             // 10: Setup Stick Right
    {ACT_INTERNAL, 0, INT_MODE_NEXT, 0, ""},          // 11: Setup Stick Click
    {ACT_KEY, 0, KEY_KP_PLUS, 0, ""},                 // 12: Setup FFB +
    {ACT_KEY, 0, KEY_KP_MINUS, 0, ""},                // 13: Setup FFB -
    {ACT_KEY, MOD_SHIFT, 'a', 0, ""},                 // 14: Setup ABS +
    {ACT_KEY, MOD_CTRL, 'a', 0, ""},                  // 15: Setup ABS -
    {ACT_KEY, MOD_SHIFT, 't', 0, ""},                 // 16: Setup TC +
    {ACT_KEY, MOD_CTRL, 't', 0, ""},                  // 17: Setup TC -
    {ACT_KEY, MOD_SHIFT, 'b', 0, ""},                 // 18: Setup Bias +
    {ACT_KEY, MOD_CTRL, 'b', 0, ""},                  // 19: Setup Bias -
    {ACT_KEY, MOD_SHIFT, 'e', 0, ""},                 // 20: Setup Map +
    {ACT_KEY, MOD_CTRL, 'e', 0, ""},                  // 21: Setup Map -
    {ACT_INTERNAL, 0, INT_SELECT_FFB, 0, ""},         // 22: Button MENU
    {ACT_INTERNAL, 0, INT_SELECT_ABS, 0, ""},         // 23: Button MEDIA
    {ACT_INTERNAL, 0, INT_SELECT_TC, 0, ""},          // 24: Button TEL
    {ACT_INTERNAL, 0, INT_SELECT_BIAS, 0, ""},        // 25: Button RADIO
    {ACT_INTERNAL, 0, INT_SELECT_MAP, 0, ""},         // 26: Button NAV Short
    {ACT_KEY, MOD_SHIFT, 'i', 0, "IGNITION"},         // 27: Button NAV Long
    {ACT_INTERNAL, 0, INT_CYCLE_MODE, 0, ""},              // 28: Button OPTION
    {ACT_KEY, 0, KEY_ESC, FLAG_HOLD, "PAUSE"},               // 29: Button BACK
    {ACT_KEY, MOD_SHIFT, 'i', FLAG_BOTH_EDGES, "IGNITION"},  // 30: Switch 1 (D6)
    {ACT_KEY, 0, 'l', FLAG_BOTH_EDGES, "LIGHTS"},            // 31: Switch 2 (D7)
    {ACT_KEY, MOD_ALT, 'w', FLAG_BOTH_EDGES, "WIPERS"},      // 32: Switch 3 (D8)
    {ACT_KEY, 0, 's', FLAG_HOLD, "STARTER"},                 // 33: Button 1 (A0)
    {ACT_KEY, MOD_ALT, 'l', 0, "PIT LIM"},                   // 34: Button 2 (A1)
    {ACT_KEY, 0, 'f', 0, "FLASH"}                            // 35: Button 3 (A2)
};

ActionBinding bindings[NUM_SLOTS];
ExtraSettings extraSettings = {300, 1, 1, 1};

const uint16_t PIT_FLASH_STEPS[] PROGMEM = {
    0, 40, 60, 80, 100, 120, 140, 160, 180, 200, 250, 300, 350, 400, 500, 600, 750, 1000};
const uint8_t PIT_FLASH_STEP_COUNT =
    sizeof(PIT_FLASH_STEPS) / sizeof(PIT_FLASH_STEPS[0]);

// -----------------------------------------------------------
// STATE & TELEMETRY VARIABLES (FIXED BUFFERS)
// -----------------------------------------------------------
const unsigned long TELEMETRY_TIMEOUT_MS = 3000UL;
const unsigned long HOLD_THRESHOLD_MS = 600UL;
const unsigned long DEFAULT_TAP_MS = 45UL;

unsigned long lastKeepAlive = 0;
unsigned long lastTelemetryReceived = 0;
bool isSimHubConnected = false;
bool isGameRunning = false;

uint16_t lastRotaryValue = 0;
bool rotaryInitialized = false;

// Telemetry strings
char gameGear[4] = "-";
char gameSpd[6] = "0";
char lapCur[12] = "-:--.--";
char lapLast[12] = "-:--.--";
char lapBest[12] = "-:--.--";
char lapDelta[10] = "+0.00";
char gameTC[4] = "-";
char gameBias[6] = "-";
char gameLap[6] = "-";
char gameABS[4] = "-";
char gameMap[4] = "-";

int gameRPM = 0;
int gameMaxRPM = 8000;
int gamePit = 0;

// Backlight & animation state
bool backlightOn = true;
unsigned long lastFlashTime = 0;
bool flashPhaseOn = true;
unsigned long modeBlinkUntil = 0;
unsigned long pitFlashPreviewUntil = 0;
unsigned long pitFlashSaveAt = 0;
unsigned long wakeUntil = 0;
bool mediaActive = false;
unsigned long mediaReleaseAt = 0;

// USB host power / suspend tracking (ATmega32U4)
uint8_t lastUsbFrame = 0;
bool seenUsbFrame = false;
unsigned long lastUsbActiveMs = 0;
bool usbHostActive = false;
bool inUsbSleep = false;
bool manualUsbKill = false;
bool waitingUsbReattach = false;
unsigned long usbReattachStartedMs = 0;

// UI State
int currentControlMode = 2; // Default TC
uint8_t activeMode = MODE_DRIVE;
int raceScreenPage = 0;
unsigned long messageTimer = 0;
unsigned long animationTimer = 0;
bool animRight = true;
char prevRow[2][17] = {"", ""};
uint8_t loadedCharset = 0; // 0 = none, 1 = EQ vertical bars, 2 = RPM horizontal bar
uint8_t eqCur[16] = {0};
uint8_t eqTarget[16] = {0};
uint8_t eqTick = 0;
uint16_t eqRng = 0xACE1u;

// Input timing & hold tracking
unsigned long lastMenuCycle = 0;

unsigned long navPressTime = 0;
bool navPressed = false;
bool navLongFired = false;

byte stickLatchedDir = 0;
int8_t heldStickSlot = -1;
int8_t heldBtnSlot = -1;
uint8_t extLastRaw[EXT_INPUT_COUNT];
uint8_t extStableState[EXT_INPUT_COUNT];
unsigned long extLastChangeMs[EXT_INPUT_COUNT];
int8_t extHeldSlot[EXT_INPUT_COUNT] = {-1, -1, -1, -1, -1, -1};
bool monitorEnabled = false;

struct ActiveTap {
  bool active;
  uint8_t type;
  uint8_t modifiers;
  uint8_t code;
  unsigned long releaseAt;
};
ActiveTap activeTaps[4];

// Non-blocking Serial Line Buffer
char serialBuf[192];
uint8_t serialLen = 0;
bool serialOverflow = false;

// CAN RX buffer
long unsigned int rxId;
unsigned char len = 0;
unsigned char rxBuf[8];

// -----------------------------------------------------------
// EEPROM CONFIG HELPERS
// -----------------------------------------------------------
uint16_t sanitizePitFlashMs(long val) {
  if (val <= 0)
    return 0;
  if (val < 40)
    return 40;
  if (val > 1000)
    return 1000;
  return (uint16_t)val;
}

uint16_t stepPitFlash(uint16_t cur, bool inc) {
  if (inc) {
    for (uint8_t i = 0; i < PIT_FLASH_STEP_COUNT; i++) {
      uint16_t v = pgm_read_word(&PIT_FLASH_STEPS[i]);
      if (v > cur)
        return v;
    }
    return 1000;
  } else {
    for (int8_t i = (int8_t)PIT_FLASH_STEP_COUNT - 1; i >= 0; i--) {
      uint16_t v = pgm_read_word(&PIT_FLASH_STEPS[i]);
      if (v < cur)
        return v;
    }
    return 0;
  }
}

uint16_t computeBindingsChecksumN(uint8_t slotCount) {
  uint16_t sum = 0x5A3C;
  const uint8_t *raw = (const uint8_t *)bindings;
  size_t byteCount = (size_t)slotCount * sizeof(ActionBinding);
  for (size_t i = 0; i < byteCount; i++) {
    sum = (uint16_t)((sum << 1) | (sum >> 15));
    sum ^= raw[i];
    sum += (uint16_t)(raw[i] + i);
  }
  return sum;
}

uint16_t computeChecksumWithExtraN(uint8_t slotCount, size_t extraBytes) {
  uint16_t sum = computeBindingsChecksumN(slotCount);
  const uint8_t *ext = (const uint8_t *)&extraSettings;
  size_t bindingsBytes = (size_t)slotCount * sizeof(ActionBinding);
  for (size_t i = 0; i < extraBytes; i++) {
    sum = (uint16_t)((sum << 1) | (sum >> 15));
    sum ^= ext[i];
    sum += (uint16_t)(ext[i] + bindingsBytes + i);
  }
  return sum;
}

int msgEepromAddr(uint8_t id) {
  return (int)(sizeof(ConfigHeader) + sizeof(bindings) + sizeof(ExtraSettings) +
               (size_t)id * sizeof(CustomMsg));
}

void readCustomMsg(uint8_t id, CustomMsg &out) {
  if (id >= NUM_CUSTOM_MSGS) {
    memset(&out, 0, sizeof(CustomMsg));
    return;
  }
  EEPROM.get(msgEepromAddr(id), out);
  out.l1[16] = '\0';
  out.l2[16] = '\0';
}

void writeDefaultMsgsToEEPROM() {
  for (uint8_t i = 0; i < NUM_CUSTOM_MSGS; i++) {
    CustomMsg m;
    memcpy_P(&m, &DEFAULT_MSGS[i], sizeof(CustomMsg));
    m.l1[16] = '\0';
    m.l2[16] = '\0';
    EEPROM.put(msgEepromAddr(i), m);
  }
}

uint16_t computeFullChecksumN(uint8_t slotCount, size_t extraBytes,
                              int msgBaseAddr) {
  uint16_t sum = computeChecksumWithExtraN(slotCount, extraBytes);
  size_t baseOffset = (size_t)slotCount * sizeof(ActionBinding) + extraBytes;
  for (uint8_t idx = 0; idx < NUM_CUSTOM_MSGS; idx++) {
    CustomMsg m;
    EEPROM.get(msgBaseAddr + (int)((size_t)idx * sizeof(CustomMsg)), m);
    m.l1[16] = '\0';
    m.l2[16] = '\0';
    const uint8_t *raw = (const uint8_t *)&m;
    for (size_t i = 0; i < sizeof(CustomMsg); i++) {
      sum = (uint16_t)((sum << 1) | (sum >> 15));
      sum ^= raw[i];
      sum += (uint16_t)(raw[i] + baseOffset + idx * sizeof(CustomMsg) + i);
    }
  }
  return sum;
}

void loadDefaultConfig() {
  for (uint8_t i = 0; i < NUM_SLOTS; i++) {
    memcpy_P(&bindings[i], &DEFAULT_BINDINGS[i], sizeof(ActionBinding));
    bindings[i].label[9] = '\0';
  }
  extraSettings.pitFlashMs = 300;
  extraSettings.idleSleep = 1;
  extraSettings.idleMedia = 1;
  extraSettings.usbSleep = 1;
}

void saveConfig() {
  ConfigHeader hdr;
  hdr.magic = CONFIG_MAGIC;
  hdr.version = CONFIG_VERSION;
  hdr.count = NUM_SLOTS;
  hdr.checksum =
      computeFullChecksumN(NUM_SLOTS, sizeof(ExtraSettings), msgEepromAddr(0));
  EEPROM.put(0, hdr);
  EEPROM.put((int)sizeof(ConfigHeader), bindings);
  EEPROM.put((int)(sizeof(ConfigHeader) + sizeof(bindings)), extraSettings);
}

void loadConfig() {
  ConfigHeader hdr;
  EEPROM.get(0, hdr);
  if (hdr.magic == CONFIG_MAGIC) {
    if (hdr.version == CONFIG_VERSION && hdr.count == NUM_SLOTS) {
      EEPROM.get((int)sizeof(ConfigHeader), bindings);
      EEPROM.get((int)(sizeof(ConfigHeader) + sizeof(bindings)), extraSettings);
      for (uint8_t i = 0; i < NUM_SLOTS; i++) {
        bindings[i].label[9] = '\0';
      }
      if (computeFullChecksumN(NUM_SLOTS, sizeof(ExtraSettings),
                               msgEepromAddr(0)) == hdr.checksum) {
        extraSettings.pitFlashMs = sanitizePitFlashMs(extraSettings.pitFlashMs);
        extraSettings.idleSleep = extraSettings.idleSleep ? 1 : 0;
        extraSettings.idleMedia = extraSettings.idleMedia ? 1 : 0;
        extraSettings.usbSleep = extraSettings.usbSleep ? 1 : 0;
        return;
      }
    } else if (hdr.version == 9 && hdr.count == 30) {
      const uint8_t OLD_SLOTS = 30;
      for (uint8_t i = 0; i < OLD_SLOTS; i++) {
        EEPROM.get((int)(sizeof(ConfigHeader) +
                         (size_t)i * sizeof(ActionBinding)),
                   bindings[i]);
        bindings[i].label[9] = '\0';
      }
      int oldExtraAddr =
          (int)(sizeof(ConfigHeader) + (size_t)OLD_SLOTS * sizeof(ActionBinding));
      EEPROM.get(oldExtraAddr, extraSettings);
      int oldMsgBase = oldExtraAddr + (int)sizeof(ExtraSettings);
      if (computeFullChecksumN(OLD_SLOTS, sizeof(ExtraSettings), oldMsgBase) ==
          hdr.checksum) {
        extraSettings.pitFlashMs = sanitizePitFlashMs(extraSettings.pitFlashMs);
        extraSettings.idleSleep = extraSettings.idleSleep ? 1 : 0;
        extraSettings.idleMedia = extraSettings.idleMedia ? 1 : 0;
        extraSettings.usbSleep = extraSettings.usbSleep ? 1 : 0;
        CustomMsg tmpMsgs[NUM_CUSTOM_MSGS];
        for (uint8_t i = 0; i < NUM_CUSTOM_MSGS; i++) {
          EEPROM.get(oldMsgBase + (int)((size_t)i * sizeof(CustomMsg)),
                     tmpMsgs[i]);
          tmpMsgs[i].l1[16] = '\0';
          tmpMsgs[i].l2[16] = '\0';
        }
        for (uint8_t i = OLD_SLOTS; i < NUM_SLOTS; i++) {
          memcpy_P(&bindings[i], &DEFAULT_BINDINGS[i], sizeof(ActionBinding));
          bindings[i].label[9] = '\0';
        }
        for (uint8_t i = 0; i < NUM_CUSTOM_MSGS; i++) {
          EEPROM.put(msgEepromAddr(i), tmpMsgs[i]);
        }
        saveConfig();
        return;
      }
    }
  }
  loadDefaultConfig();
  writeDefaultMsgsToEEPROM();
  saveConfig();
}

// -----------------------------------------------------------
// LCD RENDERING (EXACT 16x2 DIFFING, ZERO FLICKER)
// -----------------------------------------------------------
void writeLCDRow(uint8_t row, const char *text) {
  if (row >= 2)
    return;
  char padded[17];
  uint8_t i = 0;
  if (text != NULL) {
    while (i < 16 && text[i] != '\0') {
      char ch = text[i];
      if (ch < 32 || ch > 126)
        ch = ' ';
      padded[i++] = ch;
    }
  }
  while (i < 16) {
    padded[i++] = ' ';
  }
  padded[16] = '\0';

  if (strncmp(padded, prevRow[row], 16) != 0) {
    lcd.setCursor(0, row);
    lcd.print(padded);
    memcpy(prevRow[row], padded, 17);
  }
}

void writeLCDRawRow(uint8_t row, const uint8_t buf[16]) {
  if (row >= 2)
    return;
  if (memcmp(buf, prevRow[row], 16) != 0) {
    lcd.setCursor(0, row);
    for (uint8_t i = 0; i < 16; i++) {
      lcd.write(buf[i]);
    }
    memcpy(prevRow[row], buf, 16);
    prevRow[row][16] = '\0';
  }
}

void loadEqCharset() {
  if (loadedCharset == 1)
    return;
  uint8_t glyph[8];
  for (uint8_t h = 1; h <= 7; h++) {
    for (uint8_t r = 0; r < 8; r++) {
      glyph[r] = (r >= (8 - h)) ? 0x1F : 0x00;
    }
    lcd.createChar(h, glyph);
  }
  loadedCharset = 1;
}

void loadRpmCharset() {
  if (loadedCharset == 2)
    return;
  uint8_t glyph[8];
  for (uint8_t w = 1; w <= 5; w++) {
    uint8_t mask = (uint8_t)(0x1Fu << (5 - w)) & 0x1Fu;
    glyph[0] = 0x00;
    glyph[7] = 0x00;
    for (uint8_t r = 1; r <= 6; r++) {
      glyph[r] = mask;
    }
    lcd.createChar(w, glyph);
  }
  uint8_t dot[8] = {0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x04, 0x00};
  lcd.createChar(6, dot);
  loadedCharset = 2;
}

uint8_t eqNextRand() {
  uint16_t lsb = eqRng & 1u;
  eqRng >>= 1;
  if (lsb)
    eqRng ^= 0xB400u;
  return (uint8_t)(eqRng & 0xFFu);
}

void renderWindowsEq() {
  loadEqCharset();
  eqTick++;
  if ((eqTick % 3) == 0) {
    uint8_t phase = eqTick >> 2;
    for (uint8_t c = 0; c < 16; c++) {
      uint8_t r = eqNextRand();
      uint8_t val = 1;
      uint8_t wave = ((c + phase) & 3) == 0 ? 3 : 0;
      if (c == 0 || c == 15) {
        val = (uint8_t)(2 + (r % 8));
      } else if (c <= 6) {
        val = (uint8_t)(5 + (r % 12) + (wave > 0 ? 1 : 0));
      } else if (c <= 11) {
        val = (uint8_t)(3 + (r % 11) + wave);
      } else {
        val = (uint8_t)(1 + (r % 11) + wave);
      }
      if (val > 16)
        val = 16;
      eqTarget[c] = val;
    }
  }

  uint8_t r0[16];
  uint8_t r1[16];
  for (uint8_t c = 0; c < 16; c++) {
    if (eqCur[c] < eqTarget[c]) {
      eqCur[c] = (eqCur[c] + 2 <= eqTarget[c]) ? (uint8_t)(eqCur[c] + 2)
                                               : eqTarget[c];
    } else if (eqCur[c] > 0) {
      eqCur[c]--;
    }
    uint8_t h = eqCur[c];
    uint8_t b = (h >= 8) ? 8 : h;
    uint8_t t = (h > 8) ? (uint8_t)(h - 8) : 0;
    r1[c] = (b == 0) ? (uint8_t)' ' : ((b == 8) ? (uint8_t)0xFF : b);
    r0[c] = (t == 0) ? (uint8_t)' ' : ((t == 8) ? (uint8_t)0xFF : t);
  }
  writeLCDRawRow(0, r0);
  writeLCDRawRow(1, r1);
}

void renderRaceRpmPage() {
  loadRpmCharset();
  long maxR = (gameMaxRPM > 500) ? (long)gameMaxRPM : 8000L;
  long curR = (gameRPM > 0) ? (long)gameRPM : 0L;
  if (curR > maxR)
    curR = maxR;

  bool redline = (curR * 100L >= maxR * 96L);
  if (redline && (((millis() / 120UL) & 1UL) != 0)) {
    writeLCDRow_P(0, F(" >> SHIFT UP << "));
  } else {
    uint8_t totalPx = (uint8_t)((curR * 80L) / maxR);
    uint8_t fullChars = totalPx / 5;
    uint8_t remPx = totalPx % 5;
    uint8_t r0[16];
    for (uint8_t c = 0; c < 16; c++) {
      if (c < fullChars)
        r0[c] = 5;
      else if (c == fullChars && remPx > 0)
        r0[c] = remPx;
      else
        r0[c] = 6;
    }
    writeLCDRawRow(0, r0);
  }

  char row1[17];
  snprintf(row1, sizeof(row1), "G%-2s %3skm %5d", gameGear, gameSpd, gameRPM);
  writeLCDRow(1, row1);
}

void writeLCDRow_P(uint8_t row, const __FlashStringHelper *ftext) {
  char buf[17];
  strncpy_P(buf, (PGM_P)ftext, 16);
  buf[16] = '\0';
  writeLCDRow(row, buf);
}

void showMessage(const char *line1, const char *line2) {
  writeLCDRow(0, line1);
  writeLCDRow(1, line2);
  messageTimer = millis() + 600UL;
}

void showMessage_P(const __FlashStringHelper *line1,
                   const __FlashStringHelper *line2) {
  writeLCDRow_P(0, line1);
  writeLCDRow_P(1, line2);
  messageTimer = millis() + 600UL;
}

const __FlashStringHelper *modeFallbackLine2() {
  if (activeMode == MODE_WINDOWS)
    return F(" MODE: WINDOWS  ");
  if (activeMode == MODE_SETUP)
    return F(" MODE: SETUP    ");
  return F(" MODE: DRIVE    ");
}

void updateLCD() {
  if (messageTimer > 0 && millis() < messageTimer)
    return;

  char row0[17];
  char row1[17];

  // Setup-local menu: PIT FLASH SPEED (accessible even when SimHub/game is idle)
  if (activeMode == MODE_SETUP && currentControlMode == 5) {
    memset(row0, ' ', 16);
    row0[16] = '\0';
    memcpy(row0, "PIT FLASH", 9);
    if (animationTimer > 0 && millis() < animationTimer) {
      row0[14] = animRight ? '>' : '<';
      row0[15] = animRight ? '>' : '<';
    }
    if (extraSettings.pitFlashMs == 0) {
      snprintf_P(row1, sizeof(row1), PSTR("OFF (SABIT ISIK)"));
    } else {
      snprintf_P(row1, sizeof(row1), PSTR("HIZ: %u ms"), extraSettings.pitFlashMs);
    }
    writeLCDRow(0, row0);
    writeLCDRow(1, row1);
    return;
  }

  // Dedicated WINDOWS MODE (works both in-game and out-of-game)
  if (activeMode == MODE_WINDOWS) {
    renderWindowsEq();
    return;
  }

  // 1. WAITING SIMHUB (No telemetry received or timed out)
  if (!isSimHubConnected) {
    CustomMsg m;
    readCustomMsg(MSG_WAIT, m);
    writeLCDRow(0, m.l1);
    if (m.l2[0] != '\0')
      writeLCDRow(1, m.l2);
    else
      writeLCDRow_P(1, modeFallbackLine2());
    return;
  }

  // 2. READY TO RACE (SimHub connected, game not running)
  if (!isGameRunning) {
    CustomMsg m;
    readCustomMsg(MSG_READY, m);
    writeLCDRow(0, m.l1);
    if (m.l2[0] != '\0')
      writeLCDRow(1, m.l2);
    else
      writeLCDRow_P(1, modeFallbackLine2());
    return;
  }

  // 3. SETUP MODE (MFD)
  if (activeMode == MODE_SETUP) {
    const char *modeName = "TC LEVEL";
    if (currentControlMode == 0)
      modeName = "FFB GAIN";
    else if (currentControlMode == 1)
      modeName = "ABS LEVEL";
    else if (currentControlMode == 2)
      modeName = "TC LEVEL";
    else if (currentControlMode == 3)
      modeName = "BRAKE BIAS";
    else if (currentControlMode == 4)
      modeName = "ENGINE MAP";

    memset(row0, ' ', 16);
    row0[16] = '\0';
    size_t lenName = strlen(modeName);
    if (lenName > 14)
      lenName = 14;
    memcpy(row0, modeName, lenName);

    if (animationTimer > 0 && millis() < animationTimer) {
      row0[14] = animRight ? '>' : '<';
      row0[15] = animRight ? '>' : '<';
    }

    snprintf(row1, sizeof(row1), "T%s A%s M%s B%s", gameTC, gameABS, gameMap,
             gameBias);
    writeLCDRow(0, row0);
    writeLCDRow(1, row1);
    return;
  }

  // 4. DRIVE MODE (PIT / TELEMETRY)
  if (gamePit == 1) {
    snprintf(row1, sizeof(row1), "SPD: %s kmh", gameSpd);
    writeLCDRow(0, " !! PIT LIMIT !!");
    writeLCDRow(1, row1);
    return;
  }

  if (raceScreenPage == 0) {
    memset(row0, ' ', 16);
    row0[16] = '\0';

    // Lap at left (cols 0..5)
    size_t lapLen = strlen(gameLap);
    if (lapLen > 5)
      lapLen = 5;
    memcpy(row0, gameLap, lapLen);

    // Gear at center (col 7..9)
    size_t gearLen = strlen(gameGear);
    if (gearLen > 3)
      gearLen = 3;
    memcpy(row0 + 7, gameGear, gearLen);

    // Speed right-aligned (cols 12..15)
    size_t spdLen = strlen(gameSpd);
    if (spdLen > 4)
      spdLen = 4;
    if (spdLen > 0) {
      memcpy(row0 + (16 - spdLen), gameSpd, spdLen);
    }

    snprintf(row1, sizeof(row1), "T%s A%s M%s B%s", gameTC, gameABS, gameMap,
             gameBias);
    writeLCDRow(0, row0);
    writeLCDRow(1, row1);
  } else if (raceScreenPage == 1) {
    writeLCDRow(0, "CURRENT LAP:");
    writeLCDRow(1, lapCur);
  } else if (raceScreenPage == 2) {
    writeLCDRow(0, "LAST LAP:");
    writeLCDRow(1, lapLast);
  } else if (raceScreenPage == 3) {
    writeLCDRow(0, "BEST LAP:");
    writeLCDRow(1, lapBest);
  } else if (raceScreenPage == 4) {
    writeLCDRow(0, "DELTA BEST:");
    writeLCDRow(1, lapDelta);
  } else if (raceScreenPage == 5) {
    renderRaceRpmPage();
  }
}

// -----------------------------------------------------------
// NON-BLOCKING KEYBOARD & GAMEPAD EXECUTION ENGINE
// -----------------------------------------------------------
uint8_t keycodeModifierBit(uint8_t code) {
  if (code == KEY_LEFT_CTRL || code == KEY_RIGHT_CTRL)
    return MOD_CTRL;
  if (code == KEY_LEFT_SHIFT || code == KEY_RIGHT_SHIFT)
    return MOD_SHIFT;
  if (code == KEY_LEFT_ALT || code == KEY_RIGHT_ALT)
    return MOD_ALT;
  if (code == KEY_LEFT_GUI || code == KEY_RIGHT_GUI)
    return MOD_GUI;
  return 0;
}

bool slotUsesModifier(int8_t slot, uint8_t modBit) {
  if (slot < 0 || slot >= NUM_SLOTS)
    return false;
  const ActionBinding &b = bindings[slot];
  if (b.type != ACT_KEY)
    return false;
  return (b.modifiers & modBit) || (keycodeModifierBit(b.code) == modBit);
}

bool isModifierStillNeeded(uint8_t modBit) {
  for (uint8_t i = 0; i < 4; i++) {
    if (activeTaps[i].active && activeTaps[i].type == ACT_KEY) {
      if ((activeTaps[i].modifiers & modBit) ||
          (keycodeModifierBit(activeTaps[i].code) == modBit)) {
        return true;
      }
    }
  }
  if (slotUsesModifier(heldStickSlot, modBit))
    return true;
  if (slotUsesModifier(heldBtnSlot, modBit))
    return true;
  for (uint8_t i = 0; i < EXT_INPUT_COUNT; i++) {
    if (slotUsesModifier(extHeldSlot[i], modBit))
      return true;
  }
  return false;
}

void pressModifiers(uint8_t mods) {
  if (mods & MOD_CTRL)
    Keyboard.press(KEY_LEFT_CTRL);
  if (mods & MOD_SHIFT)
    Keyboard.press(KEY_LEFT_SHIFT);
  if (mods & MOD_ALT)
    Keyboard.press(KEY_LEFT_ALT);
  if (mods & MOD_GUI)
    Keyboard.press(KEY_LEFT_GUI);
}

void releaseModifiersSafely(uint8_t mods) {
  if ((mods & MOD_CTRL) && !isModifierStillNeeded(MOD_CTRL))
    Keyboard.release(KEY_LEFT_CTRL);
  if ((mods & MOD_SHIFT) && !isModifierStillNeeded(MOD_SHIFT))
    Keyboard.release(KEY_LEFT_SHIFT);
  if ((mods & MOD_ALT) && !isModifierStillNeeded(MOD_ALT))
    Keyboard.release(KEY_LEFT_ALT);
  if ((mods & MOD_GUI) && !isModifierStillNeeded(MOD_GUI))
    Keyboard.release(KEY_LEFT_GUI);
}

void triggerTap(uint8_t type, uint8_t mods, uint8_t code,
                unsigned long durationMs = DEFAULT_TAP_MS) {
  if (type != ACT_KEY && type != ACT_GAMEPAD)
    return;
  if (type == ACT_KEY && code == 0)
    return;
  if (type == ACT_GAMEPAD && (code < 1 || code > 32))
    return;

  // Reuse matching active tap or find a free slot
  int8_t idx = -1;
  for (uint8_t i = 0; i < 4; i++) {
    if (activeTaps[i].active && activeTaps[i].type == type &&
        activeTaps[i].code == code) {
      idx = i;
      break;
    }
  }
  if (idx == -1) {
    for (uint8_t i = 0; i < 4; i++) {
      if (!activeTaps[i].active) {
        idx = i;
        break;
      }
    }
  }
  if (idx == -1) {
    // Evict oldest slot cleanly
    idx = 0;
    ActiveTap old = activeTaps[0];
    activeTaps[0].active = false;
    if (old.type == ACT_KEY) {
      Keyboard.release(old.code);
      releaseModifiersSafely(old.modifiers);
    } else if (old.type == ACT_GAMEPAD) {
      Gamepad.releaseButton(old.code);
    }
  }

  activeTaps[idx].active = true;
  activeTaps[idx].type = type;
  activeTaps[idx].modifiers = mods;
  activeTaps[idx].code = code;
  activeTaps[idx].releaseAt = millis() + durationMs;

  if (type == ACT_KEY) {
    pressModifiers(mods);
    Keyboard.press(code);
  } else {
    Gamepad.pressButton(code);
  }
}

void updateActiveTaps() {
  unsigned long now = millis();
  for (uint8_t i = 0; i < 4; i++) {
    if (activeTaps[i].active && (long)(now - activeTaps[i].releaseAt) >= 0) {
      ActiveTap done = activeTaps[i];
      activeTaps[i].active = false;
      if (done.type == ACT_KEY) {
        Keyboard.release(done.code);
        releaseModifiersSafely(done.modifiers);
      } else if (done.type == ACT_GAMEPAD) {
        Gamepad.releaseButton(done.code);
      }
    }
  }
}

void executeInternal(uint8_t internalCode) {
  switch (internalCode) {
  case INT_PAGE_NEXT:
    activeMode = MODE_DRIVE;
    raceScreenPage++;
    if (raceScreenPage > 5)
      raceScreenPage = 0;
    updateLCD();
    break;
  case INT_PAGE_PREV:
    activeMode = MODE_DRIVE;
    raceScreenPage--;
    if (raceScreenPage < 0)
      raceScreenPage = 5;
    updateLCD();
    break;
  case INT_MODE_NEXT:
    if (millis() - lastMenuCycle > 250UL) {
      lastMenuCycle = millis();
      activeMode = MODE_SETUP;
      currentControlMode++;
      if (currentControlMode > 5)
        currentControlMode = 0;
      updateLCD();
    }
    break;
  case INT_SELECT_FFB:
    activeMode = MODE_SETUP;
    currentControlMode = 0;
    updateLCD();
    break;
  case INT_SELECT_ABS:
    activeMode = MODE_SETUP;
    currentControlMode = 1;
    updateLCD();
    break;
  case INT_SELECT_TC:
    activeMode = MODE_SETUP;
    currentControlMode = 2;
    updateLCD();
    break;
  case INT_SELECT_BIAS:
    activeMode = MODE_SETUP;
    currentControlMode = 3;
    updateLCD();
    break;
  case INT_SELECT_MAP:
    activeMode = MODE_SETUP;
    currentControlMode = 4;
    updateLCD();
    break;
  case INT_SELECT_PITFLASH:
    activeMode = MODE_SETUP;
    currentControlMode = 5;
    updateLCD();
    break;
  case INT_CYCLE_MODE:
    stopHold(heldStickSlot);
    stopHold(heldBtnSlot);
    if (activeMode == MODE_WINDOWS) {
      activeMode = MODE_SETUP;
      showMessage_P(F(">> SETUP MODE <<"), F("Stick: MFD"));
    } else if (activeMode == MODE_SETUP) {
      activeMode = MODE_DRIVE;
      showMessage_P(F(">> DRIVE MODE <<"), F("Stick: GEARS"));
    } else {
      activeMode = MODE_WINDOWS;
      showMessage_P(F(">> WINDOWS MODE "), F("VOL / PLAY / TRK"));
    }
    lcd.noBacklight();
    backlightOn = false;
    modeBlinkUntil = millis() + 100UL;
    break;
  default:
    break;
  }
}

void stopHold(int8_t &heldSlot) {
  if (heldSlot < 0 || heldSlot >= NUM_SLOTS)
    return;
  int8_t oldSlot = heldSlot;
  heldSlot = -1;
  const ActionBinding &b = bindings[oldSlot];
  if (b.type == ACT_KEY && b.code != 0) {
    Keyboard.release(b.code);
    releaseModifiersSafely(b.modifiers);
  } else if (b.type == ACT_GAMEPAD && b.code >= 1 && b.code <= 32) {
    Gamepad.releaseButton(b.code);
  }
}

void stopAllExtHolds() {
  for (uint8_t i = 0; i < EXT_INPUT_COUNT; i++) {
    stopHold(extHeldSlot[i]);
  }
}

void startHold(uint8_t slot, int8_t &heldSlot) {
  if (slot >= NUM_SLOTS)
    return;
  if (heldSlot == (int8_t)slot)
    return;
  stopHold(heldSlot);

  const ActionBinding &b = bindings[slot];
  if (b.type == ACT_KEY && b.code != 0) {
    heldSlot = (int8_t)slot;
    pressModifiers(b.modifiers);
    Keyboard.press(b.code);
    if (b.label[0] != '\0')
      showMessage(b.label, "HOLDING...");
  } else if (b.type == ACT_GAMEPAD && b.code >= 1 && b.code <= 32) {
    heldSlot = (int8_t)slot;
    Gamepad.pressButton(b.code);
    if (b.label[0] != '\0')
      showMessage(b.label, "HOLDING...");
  }
}

void triggerSlotTap(uint8_t slot, unsigned long durationMs = DEFAULT_TAP_MS) {
  if (slot >= NUM_SLOTS)
    return;
  const ActionBinding &b = bindings[slot];
  if (b.type == ACT_NONE)
    return;
  if (b.type == ACT_INTERNAL) {
    executeInternal(b.code);
  } else {
    triggerTap(b.type, b.modifiers, b.code, durationMs);
  }
  if (b.label[0] != '\0') {
    showMessage(b.label, "");
  }
}

void executeSlotPress(uint8_t slot, int8_t &heldSlot) {
  if (slot >= NUM_SLOTS)
    return;
  if (monitorEnabled) {
    Serial.print(F("EVT:"));
    Serial.println(slot);
  }
  const ActionBinding &b = bindings[slot];
  if (b.type == ACT_NONE)
    return;
  if ((b.flags & FLAG_HOLD) &&
      (b.type == ACT_KEY || b.type == ACT_GAMEPAD)) {
    startHold(slot, heldSlot);
  } else {
    triggerSlotTap(slot);
  }
}

// -----------------------------------------------------------
// SERIAL PROTOCOL & TELEMETRY PARSER (NON-BLOCKING)
// -----------------------------------------------------------
void copyBounded(char *dst, size_t dstSize, const char *src) {
  if (dstSize == 0)
    return;
  if (src == NULL) {
    dst[0] = '\0';
    return;
  }
  strncpy(dst, src, dstSize - 1);
  dst[dstSize - 1] = '\0';
}

void printConfigLine(uint8_t idx) {
  const ActionBinding &b = bindings[idx];
  Serial.print(F("CFG:"));
  Serial.print(idx);
  Serial.print(',');
  Serial.print(b.type);
  Serial.print(',');
  Serial.print(b.modifiers);
  Serial.print(',');
  Serial.print(b.code);
  Serial.print(',');
  Serial.print(b.flags);
  Serial.print(',');
  Serial.println(b.label);
}

void handleCommand(char *line) {
  if (strcmp(line, "$PING") == 0) {
    Serial.println(F("OK:IDRIVE:V2:SLOTS=36"));
    return;
  }

  if (strcmp(line, "$STATUS") == 0) {
    Serial.print(F("STAT:SIMHUB="));
    Serial.print(isSimHubConnected ? 1 : 0);
    Serial.print(F(",GAME="));
    Serial.print(isGameRunning ? 1 : 0);
    Serial.print(F(",MODE="));
    if (activeMode == MODE_WINDOWS)
      Serial.print(F("WINDOWS"));
    else if (activeMode == MODE_SETUP)
      Serial.print(F("SETUP"));
    else
      Serial.print(F("DRIVE"));
    Serial.print(F(",USB="));
    Serial.println(usbHostActive ? 1 : 0);
    return;
  }

  if (strcmp(line, "$PINS") == 0) {
    Serial.print(F("PINS:D6="));
    Serial.print(digitalRead(6));
    Serial.print(F(",D7="));
    Serial.print(digitalRead(7));
    Serial.print(F(",D8="));
    Serial.print(digitalRead(8));
    Serial.print(F(",A0="));
    Serial.print(digitalRead(A0));
    Serial.print(F(",A1="));
    Serial.print(digitalRead(A1));
    Serial.print(F(",A2="));
    Serial.println(digitalRead(A2));
    return;
  }

  if (strcmp(line, "$GETCFG") == 0) {
    for (uint8_t i = 0; i < NUM_SLOTS; i++) {
      printConfigLine(i);
    }
    Serial.print(F("OPT:PITFLASH="));
    Serial.println(extraSettings.pitFlashMs);
    Serial.print(F("OPT:SLEEP="));
    Serial.println(extraSettings.idleSleep);
    Serial.print(F("OPT:MEDIA="));
    Serial.println(extraSettings.idleMedia);
    Serial.print(F("OPT:USBSLEEP="));
    Serial.println(extraSettings.usbSleep);
    for (uint8_t i = 0; i < NUM_CUSTOM_MSGS; i++) {
      CustomMsg m;
      readCustomMsg(i, m);
      Serial.print(F("MSG:"));
      Serial.print(i);
      Serial.print('|');
      Serial.print(m.l1);
      Serial.print('|');
      Serial.println(m.l2);
    }
    Serial.println(F("CFG:END"));
    return;
  }

  if (strncmp(line, "$MSG:", 5) == 0) {
    char *p = line + 5;
    char *idTok = strsep(&p, "|");
    char *l1Tok = strsep(&p, "|");
    char *l2Tok = p;
    if (!idTok || !l1Tok) {
      Serial.println(F("ERR:BAD_MSG"));
      return;
    }
    int id = atoi(idTok);
    if (id < 0 || id >= NUM_CUSTOM_MSGS) {
      Serial.println(F("ERR:BAD_MSG"));
      return;
    }
    CustomMsg m;
    memset(&m, 0, sizeof(CustomMsg));
    uint8_t j = 0;
    for (uint8_t k = 0; l1Tok[k] != '\0' && j < 16; k++) {
      char ch = l1Tok[k];
      if (ch >= 32 && ch <= 126 && ch != '|')
        m.l1[j++] = ch;
    }
    if (l2Tok != NULL) {
      j = 0;
      for (uint8_t k = 0; l2Tok[k] != '\0' && j < 16; k++) {
        char ch = l2Tok[k];
        if (ch >= 32 && ch <= 126 && ch != '|')
          m.l2[j++] = ch;
      }
    }
    EEPROM.put(msgEepromAddr((uint8_t)id), m);
    saveConfig();
    updateLCD();
    Serial.print(F("OK:MSG:"));
    Serial.println(id);
    return;
  }

  if (strncmp(line, "$TESTMSG:", 9) == 0) {
    int id = atoi(line + 9);
    if (id < 0 || id >= NUM_CUSTOM_MSGS) {
      Serial.println(F("ERR:BAD_MSG"));
      return;
    }
    CustomMsg m;
    readCustomMsg((uint8_t)id, m);
    wakeUntil = millis() + 2000UL;
    lcd.backlight();
    backlightOn = true;
    showMessage(m.l1, m.l2);
    messageTimer = millis() + 1500UL;
    Serial.print(F("OK:TESTMSG:"));
    Serial.println(id);
    return;
  }

  if (strcmp(line, "$HELLO") == 0) {
    isSimHubConnected = true;
    lastTelemetryReceived = millis();
    wakeUntil = 0;
    lcd.backlight();
    backlightOn = true;
    CustomMsg m;
    readCustomMsg(MSG_HELLO, m);
    showMessage(m.l1, m.l2);
    messageTimer = millis() + 1200UL;
    Serial.println(F("OK:HELLO"));
    return;
  }

  if (strcmp(line, "$BYE") == 0) {
    isSimHubConnected = false;
    isGameRunning = false;
    gamePit = 0;
    gameRPM = 0;
    wakeUntil = 0;
    CustomMsg m;
    readCustomMsg(MSG_BYE, m);
    if (m.l1[0] != '\0' || m.l2[0] != '\0') {
      lcd.backlight();
      backlightOn = true;
      showMessage(m.l1, m.l2);
      messageTimer = millis() + 1200UL;
    } else {
      messageTimer = 0;
      updateLCD();
    }
    Serial.println(F("OK:BYE"));
    return;
  }

  if (strncmp(line, "$SLEEP:", 7) == 0) {
    extraSettings.idleSleep = (atoi(line + 7) != 0) ? 1 : 0;
    if (extraSettings.idleSleep == 0) {
      lcd.backlight();
      backlightOn = true;
    } else {
      wakeUntil = 0;
    }
    Serial.print(F("OK:SLEEP:"));
    Serial.println(extraSettings.idleSleep);
    return;
  }

  if (strncmp(line, "$MEDIA:", 7) == 0) {
    extraSettings.idleMedia = (atoi(line + 7) != 0) ? 1 : 0;
    Serial.print(F("OK:MEDIA:"));
    Serial.println(extraSettings.idleMedia);
    return;
  }

  if (strncmp(line, "$USBSLEEP:", 10) == 0) {
    extraSettings.usbSleep = (atoi(line + 10) != 0) ? 1 : 0;
    Serial.print(F("OK:USBSLEEP:"));
    Serial.println(extraSettings.usbSleep);
    return;
  }

  if (strncmp(line, "$PITFLASH:", 10) == 0) {
    extraSettings.pitFlashMs = sanitizePitFlashMs(atol(line + 10));
    pitFlashPreviewUntil = millis() + 1500UL;
    updateLCD();
    Serial.print(F("OK:PITFLASH:"));
    Serial.println(extraSettings.pitFlashMs);
    return;
  }

  if (strcmp(line, "$SAVE") == 0) {
    saveConfig();
    Serial.println(F("OK:SAVED"));
    return;
  }

  if (strcmp(line, "$RESET") == 0) {
    stopHold(heldStickSlot);
    stopHold(heldBtnSlot);
    stopAllExtHolds();
    loadDefaultConfig();
    writeDefaultMsgsToEEPROM();
    saveConfig();
    Serial.println(F("OK:RESET"));
    return;
  }

  if (strcmp(line, "$MON:1") == 0) {
    monitorEnabled = true;
    Serial.println(F("OK:MON:1"));
    return;
  }

  if (strcmp(line, "$MON:0") == 0) {
    monitorEnabled = false;
    Serial.println(F("OK:MON:0"));
    return;
  }

  if (strncmp(line, "$TEST:", 6) == 0) {
    int idx = atoi(line + 6);
    if (idx < 0 || idx >= NUM_SLOTS) {
      Serial.println(F("ERR:BAD_SLOT"));
      return;
    }
    triggerSlotTap((uint8_t)idx, 150UL);
    Serial.print(F("OK:TEST:"));
    Serial.println(idx);
    return;
  }

  if (strncmp(line, "$TESTRAW:", 9) == 0) {
    char *p = line + 9;
    char *tTok = strsep(&p, ",");
    char *mTok = strsep(&p, ",");
    char *cTok = strsep(&p, ",");
    if (!tTok || !mTok || !cTok) {
      Serial.println(F("ERR:BAD_TESTRAW"));
      return;
    }
    uint8_t t = (uint8_t)atoi(tTok);
    uint8_t m = (uint8_t)atoi(mTok);
    uint8_t c = (uint8_t)atoi(cTok);
    triggerTap(t, m, c, 150UL);
    Serial.println(F("OK:TESTRAW"));
    return;
  }

  if (strncmp(line, "$SET:", 5) == 0) {
    char *p = line + 5;
    char *iTok = strsep(&p, ",");
    char *tTok = strsep(&p, ",");
    char *mTok = strsep(&p, ",");
    char *cTok = strsep(&p, ",");
    char *fTok = strsep(&p, ",");
    char *lblTok = p; // Remainder (may contain spaces or be NULL)

    if (!iTok || !tTok || !mTok || !cTok || !fTok) {
      Serial.println(F("ERR:BAD_SET"));
      return;
    }
    int idx = atoi(iTok);
    if (idx < 0 || idx >= NUM_SLOTS) {
      Serial.println(F("ERR:BAD_SLOT"));
      return;
    }

    stopHold(heldStickSlot);
    stopHold(heldBtnSlot);
    stopAllExtHolds();

    bindings[idx].type = (uint8_t)atoi(tTok);
    bindings[idx].modifiers = (uint8_t)atoi(mTok);
    bindings[idx].code = (uint8_t)atoi(cTok);
    bindings[idx].flags = (uint8_t)atoi(fTok);

    memset(bindings[idx].label, 0, sizeof(bindings[idx].label));
    if (lblTok != NULL) {
      uint8_t j = 0;
      for (uint8_t k = 0; lblTok[k] != '\0' && j < 9; k++) {
        char ch = lblTok[k];
        if (ch == ',' || ch == '\r' || ch == '\n')
          continue;
        bindings[idx].label[j++] = ch;
      }
    }

    Serial.print(F("OK:SET:"));
    Serial.println(idx);
    return;
  }

  Serial.println(F("ERR:UNKNOWN_CMD"));
}

void handleTelemetryLine(char *line) {
  bool sawKnownField = false;
  char *cursor = line;

  while (cursor != NULL && *cursor != '\0') {
    char *token = strsep(&cursor, "|");
    if (token == NULL || *token == '\0')
      continue;

    char *colon = strchr(token, ':');
    if (colon == NULL)
      continue;
    *colon = '\0';
    const char *key = token;
    const char *val = colon + 1;

    if (strcmp(key, "G") == 0) {
      copyBounded(gameGear, sizeof(gameGear), val);
      sawKnownField = true;
    } else if (strcmp(key, "S") == 0) {
      copyBounded(gameSpd, sizeof(gameSpd), val);
      sawKnownField = true;
    } else if (strcmp(key, "C") == 0) {
      copyBounded(lapCur, sizeof(lapCur), val);
      sawKnownField = true;
    } else if (strcmp(key, "L") == 0) {
      copyBounded(lapLast, sizeof(lapLast), val);
      sawKnownField = true;
    } else if (strcmp(key, "BS") == 0) {
      copyBounded(lapBest, sizeof(lapBest), val);
      sawKnownField = true;
    } else if (strcmp(key, "D") == 0) {
      copyBounded(lapDelta, sizeof(lapDelta), val);
      sawKnownField = true;
    } else if (strcmp(key, "T") == 0) {
      copyBounded(gameTC, sizeof(gameTC), val);
      sawKnownField = true;
    } else if (strcmp(key, "F") == 0) {
      copyBounded(gameBias, sizeof(gameBias), val);
      sawKnownField = true;
    } else if (strcmp(key, "M") == 0) {
      copyBounded(gameMap, sizeof(gameMap), val);
      sawKnownField = true;
    } else if (strcmp(key, "A") == 0) {
      copyBounded(gameABS, sizeof(gameABS), val);
      sawKnownField = true;
    } else if (strcmp(key, "LP") == 0) {
      copyBounded(gameLap, sizeof(gameLap), val);
      sawKnownField = true;
    } else if (strcmp(key, "R") == 0) {
      gameRPM = atoi(val);
      sawKnownField = true;
    } else if (strcmp(key, "MR") == 0) {
      gameMaxRPM = atoi(val);
      sawKnownField = true;
    } else if (strcmp(key, "P") == 0) {
      gamePit = atoi(val);
      sawKnownField = true;
    } else if (strcmp(key, "GR") == 0) {
      isGameRunning = (atoi(val) == 1);
      sawKnownField = true;
    }
  }

  if (sawKnownField) {
    isSimHubConnected = true;
    lastTelemetryReceived = millis();
  }
}

void processSerialLine(char *line) {
  // Trim trailing spaces
  size_t l = strlen(line);
  while (l > 0 && (line[l - 1] == ' ' || line[l - 1] == '\t')) {
    line[--l] = '\0';
  }
  while (*line == ' ' || *line == '\t') {
    line++;
  }
  if (*line == '\0')
    return;

  if (line[0] == '$') {
    handleCommand(line);
  } else {
    handleTelemetryLine(line);
  }
}

void pollSerial() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r')
      continue;
    if (c == '\n') {
      if (!serialOverflow && serialLen > 0) {
        serialBuf[serialLen] = '\0';
        processSerialLine(serialBuf);
      }
      serialLen = 0;
      serialOverflow = false;
    } else if (!serialOverflow) {
      if (serialLen < sizeof(serialBuf) - 1) {
        serialBuf[serialLen++] = c;
      } else {
        serialOverflow = true;
      }
    }
  }
}

// -----------------------------------------------------------
// CAN-BUS HANDLER (BMW iDrive ZBE3)
// -----------------------------------------------------------
int8_t mapSurroundButtonSlot(byte btn) {
  switch (btn) {
  case 0x01:
    return SLOT_BTN_MENU;
  case 0x10:
    return SLOT_BTN_MEDIA;
  case 0x40:
    return SLOT_BTN_TEL;
  case 0x08:
    return SLOT_BTN_RADIO;
  case 0x04:
    return SLOT_BTN_OPTION;
  case 0x02:
    return SLOT_BTN_BACK;
  default:
    return -1;
  }
}

bool isMediaControlActive() {
  if (activeMode == MODE_WINDOWS)
    return true;
  return !isSimHubConnected && extraSettings.idleMedia == 1 &&
         !(activeMode == MODE_SETUP && currentControlMode == 5);
}

void triggerMediaTap_P(uint16_t usage, const __FlashStringHelper *l1,
                       const __FlashStringHelper *l2) {
  if (mediaActive) {
    Media.release();
  }
  Media.press(usage);
  mediaActive = true;
  mediaReleaseAt = millis() + 25UL;
  wakeUntil = millis() + 5000UL;
  lcd.backlight();
  backlightOn = true;
  showMessage_P(l1, l2);
}

void handleRotary(uint16_t cur) {
  if (!rotaryInitialized) {
    lastRotaryValue = cur;
    rotaryInitialized = true;
    return;
  }
  int16_t diff = (int16_t)(cur - lastRotaryValue);
  lastRotaryValue = cur;
  if (diff == 0)
    return;

  bool isRight = (diff > 0);
  int16_t steps = isRight ? diff : -diff;
  if (steps > 3)
    steps = 3;

  if (isMediaControlActive()) {
    for (int16_t s = 0; s < steps; s++) {
      triggerMediaTap_P(isRight ? MEDIA_VOL_UP : MEDIA_VOL_DOWN,
                        isRight ? F("VOLUME +") : F("VOLUME -"),
                        isRight ? F(">>>") : F("<<<"));
    }
    return;
  }

  uint8_t slot;
  if (activeMode == MODE_DRIVE) {
    slot = isRight ? SLOT_DRV_ROT_CW : SLOT_DRV_ROT_CCW;
  } else if (currentControlMode == 5) {
    for (int16_t s = 0; s < steps; s++) {
      extraSettings.pitFlashMs = stepPitFlash(extraSettings.pitFlashMs, isRight);
    }
    animRight = isRight;
    animationTimer = millis() + 300UL;
    pitFlashPreviewUntil = millis() + 1500UL;
    pitFlashSaveAt = millis() + 1500UL;
    updateLCD();
    return;
  } else {
    slot = (uint8_t)(SLOT_SET_FFB_INC + currentControlMode * 2 + (isRight ? 0 : 1));
    animRight = isRight;
    animationTimer = millis() + 300UL;
  }

  for (int16_t s = 0; s < steps; s++) {
    if (monitorEnabled) {
      Serial.print(F("EVT:"));
      Serial.println(slot);
    }
    triggerSlotTap(slot);
  }
}

void sendIDriveLight(bool on) {
  byte lightMsg[2] = {on ? (byte)0xFD : (byte)0xFE, 0x00};
  CAN0.sendMsgBuf(0x202, 0, 2, lightMsg);
}

void detachUsbHardware() {
#if defined(USBCON)
  UDIEN = 0;
  UDCON |= (1 << DETACH); // Disconnect D+ pull-up
  USBCON = (1 << FRZCLK); // Freeze USB clock & disable USB controller/OTG pad
  PLLCSR &= ~(1 << PLLE); // Disable USB PLL
#ifdef TXLED0
  TXLED0;
#endif
#ifdef RXLED0
  RXLED0;
#endif
#endif
}

void attachUsbHardware() {
#if defined(USBCON)
  USBDevice.attach();
#endif
}

void clearLcdCompletely() {
  lcd.noBacklight();
  lcd.clear();
  lcd.noDisplay();
  prevRow[0][0] = '\0';
  prevRow[1][0] = '\0';
  loadedCharset = 0;
  backlightOn = false;
  flashPhaseOn = true;
}

void resetRuntimeStateForShutdown() {
  for (uint8_t i = 0; i < 4; i++) {
    activeTaps[i].active = false;
  }
  isSimHubConnected = false;
  isGameRunning = false;
  gamePit = 0;
  gameRPM = 0;
  navPressed = false;
  navLongFired = false;
  stickLatchedDir = 0;
  modeBlinkUntil = 0;
  pitFlashPreviewUntil = 0;
  messageTimer = 0;
  wakeUntil = 0;
  serialLen = 0;
  serialOverflow = false;
  seenUsbFrame = false;
  usbHostActive = false;
  waitingUsbReattach = false;
}

void enterManualUsbKill(bool sendHidRelease) {
  if (sendHidRelease) {
    stopHold(heldStickSlot);
    stopHold(heldBtnSlot);
    stopAllExtHolds();
    Keyboard.releaseAll();
    Gamepad.releaseAll();
    if (mediaActive) {
      mediaActive = false;
      Media.release();
    }
    delay(15);
  }
  resetRuntimeStateForShutdown();
  manualUsbKill = true;
  inUsbSleep = true;
  sendIDriveLight(false);
  clearLcdCompletely();
  detachUsbHardware();
}

void exitManualUsbKill(unsigned long now) {
  manualUsbKill = false;
  seenUsbFrame = false;
  waitingUsbReattach = true;
  usbReattachStartedMs = now;
  attachUsbHardware();
}

bool detectUsbHostActive(unsigned long now) {
  if (manualUsbKill) {
    seenUsbFrame = false;
    return false;
  }
#if defined(USBCON)
  bool vbusOk = (USBSTA & (1 << VBUS)) != 0;
  bool hostReady = vbusOk && USBDevice.configured() && !USBDevice.isSuspended();
  if (!hostReady) {
    seenUsbFrame = false;
    return false;
  }
  uint8_t frame = UDFNUML;
  if (!seenUsbFrame) {
    lastUsbFrame = frame;
    seenUsbFrame = true;
    lastUsbActiveMs = now;
    return true;
  }
  if (frame != lastUsbFrame) {
    lastUsbFrame = frame;
    lastUsbActiveMs = now;
  }
  return (now - lastUsbActiveMs) < 500UL;
#else
  (void)now;
  return true;
#endif
}

void pollCAN() {
  if (CAN0.checkReceive() != CAN_MSGAVAIL)
    return;
  CAN0.readMsgBuf(&rxId, &len, rxBuf);

  if (inUsbSleep) {
    // Keep iDrive dark if bumped while PC/USB is off or suspended
    if (rxId == 0x5E7 || rxId == 0x267 || rxId == 0x264) {
      sendIDriveLight(false);
    }
    return;
  }

  if (rxId == 0x5E7 && len >= 5 && rxBuf[4] != 0x01) {
    byte resp[] = {0x1D, 0xE1, 0x00, 0xF0, 0xFF, 0x7F, 0xDE, rxBuf[3]};
    CAN0.sendMsgBuf(0x273, 0, 8, resp);
  } else if (rxId == 0x264 && len >= 5) {
    uint16_t cur = ((uint16_t)rxBuf[4] << 8) | rxBuf[3];
    if (rotaryInitialized && cur != lastRotaryValue) {
      wakeUntil = millis() + 5000UL;
    }
    handleRotary(cur);
  } else if (rxId == 0x267 && len >= 6) {
    byte event = rxBuf[3];
    byte type = rxBuf[4];
    byte btn = rxBuf[5];
    if (event != 0x00) {
      wakeUntil = millis() + 5000UL;
    }

    if (type == 0xDD) { // JOYSTICK DIRECTIONS
      if (event == 0x00) {
        stickLatchedDir = 0;
        stopHold(heldStickSlot);
      } else {
        byte dir = event & 0xF0; // 0x10=Up, 0x20=Right, 0x40=Down, 0x80=Left
        if (dir != stickLatchedDir &&
            (dir == 0x10 || dir == 0x20 || dir == 0x40 || dir == 0x80)) {
          stickLatchedDir = dir;
          if (isMediaControlActive()) {
            if (dir == 0x20)
              triggerMediaTap_P(MEDIA_NEXT, F("MEDIA"), F("NEXT TRACK"));
            else if (dir == 0x80)
              triggerMediaTap_P(MEDIA_PREV, F("MEDIA"), F("PREV TRACK"));
            else
              triggerMediaTap_P(MEDIA_MUTE, F("VOLUME"), F("MUTE / UNMUTE"));
          } else {
            uint8_t offset = 0;
            if (dir == 0x10)
              offset = 0; // Up
            else if (dir == 0x40)
              offset = 1; // Down
            else if (dir == 0x80)
              offset = 2; // Left
            else
              offset = 3; // Right

            uint8_t slot =
                (uint8_t)((activeMode == MODE_DRIVE ? SLOT_DRV_UP : SLOT_SET_UP) + offset);
            executeSlotPress(slot, heldStickSlot);
          }
        }
      }
    } else if (type == 0xDE && btn == 0x01) { // JOYSTICK CENTER CLICK
      if (event == 0x01) {
        if (isMediaControlActive()) {
          triggerMediaTap_P(MEDIA_PLAY_PAUSE, F("MEDIA"), F("PLAY / PAUSE"));
        } else {
          uint8_t slot = (activeMode == MODE_DRIVE) ? SLOT_DRV_CLICK : SLOT_SET_CLICK;
          executeSlotPress(slot, heldBtnSlot);
        }
      } else if (event == 0x00) {
        stopHold(heldBtnSlot);
      }
    } else if (type == 0xC0) { // SURROUND BUTTONS
      if (event == 0x00) {
        if (navPressed && !navLongFired) {
          executeSlotPress(SLOT_BTN_NAV_SHORT, heldBtnSlot);
        }
        navPressed = false;
        stopHold(heldBtnSlot);
      } else if (btn == 0x20) { // NAV: Short vs Long (Ignition)
        if (event == 0x01) {
          navPressTime = millis();
          navPressed = true;
          navLongFired = false;
        }
      } else {
        int8_t slot = mapSurroundButtonSlot(btn);
        if (slot >= 0 && event == 0x01) {
          executeSlotPress((uint8_t)slot, heldBtnSlot);
        }
      }
    }
  }
}

// -----------------------------------------------------------
// EXTERNAL SWITCHES (D6/D7/D8) & BUTTONS (A0/A1/A2)
// -----------------------------------------------------------
void initExternalInputs() {
  for (uint8_t i = 0; i < EXT_INPUT_COUNT; i++) {
    pinMode(EXT_PINS[i], INPUT_PULLUP);
  }
  delay(5);
  unsigned long now = millis();
  for (uint8_t i = 0; i < EXT_INPUT_COUNT; i++) {
    uint8_t raw = (uint8_t)digitalRead(EXT_PINS[i]);
    extLastRaw[i] = raw;
    extStableState[i] = raw;
    extLastChangeMs[i] = now;
    extHeldSlot[i] = -1;
  }
}

void pollExternalInputs(unsigned long now) {
  for (uint8_t i = 0; i < EXT_INPUT_COUNT; i++) {
    uint8_t raw = (uint8_t)digitalRead(EXT_PINS[i]);
    if (raw != extLastRaw[i]) {
      extLastRaw[i] = raw;
      extLastChangeMs[i] = now;
    }
    if ((now - extLastChangeMs[i]) >= EXT_DEBOUNCE_MS &&
        raw != extStableState[i]) {
      extStableState[i] = raw;
      if (i == EXT_USB_KILL_INDEX) {
        if (raw == HIGH) {
          if (!manualUsbKill) {
            enterManualUsbKill(true);
          }
        } else {
          if (manualUsbKill) {
            exitManualUsbKill(now);
          }
        }
        continue;
      }
      if (manualUsbKill || inUsbSleep) {
        continue;
      }
      wakeUntil = now + 5000UL;
      uint8_t slot = (uint8_t)(SLOT_EXT_SW1 + i);
      const ActionBinding &b = bindings[slot];
      if (raw == LOW) {
        executeSlotPress(slot, extHeldSlot[i]);
      } else {
        stopHold(extHeldSlot[i]);
        if (!(b.flags & FLAG_HOLD) && (b.flags & FLAG_BOTH_EDGES) &&
            b.type != ACT_NONE) {
          if (monitorEnabled) {
            Serial.print(F("EVT:"));
            Serial.println(slot);
          }
          triggerSlotTap(slot);
        }
      }
    }
  }
}

// -----------------------------------------------------------
// SETUP & MAIN LOOP
// -----------------------------------------------------------
void setup() {
  Serial.begin(115200);
  loadConfig();
  initExternalInputs();

  bool bootKill = (extStableState[EXT_USB_KILL_INDEX] == HIGH);
  if (bootKill) {
    manualUsbKill = true;
    inUsbSleep = true;
    detachUsbHardware();
  }

  lcd.begin(16, 2);
  if (bootKill) {
    clearLcdCompletely();
    if (CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_16MHZ) != CAN_OK) {
      CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_8MHZ);
    }
    CAN0.setMode(MCP_NORMAL);
    sendIDriveLight(false);
    return;
  }

#if defined(USBCON)
  bool initialVbus = (USBSTA & (1 << VBUS)) != 0;
#else
  bool initialVbus = true;
#endif
  bool initialSleep = (extraSettings.usbSleep == 1 && !initialVbus);
  if (!initialSleep) {
    lcd.display();
    lcd.backlight();
    backlightOn = true;
    CustomMsg bootMsg;
    readCustomMsg(MSG_BOOT, bootMsg);
    writeLCDRow(0, bootMsg.l1);
    writeLCDRow(1, bootMsg.l2);
    delay(1200);
  } else {
    clearLcdCompletely();
  }

  Keyboard.begin();
  Gamepad.begin();
  Media.begin();

  if (CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_16MHZ) != CAN_OK) {
    CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_8MHZ);
  }
  CAN0.setMode(MCP_NORMAL);

  usbHostActive = detectUsbHostActive(millis());
  inUsbSleep = (extraSettings.usbSleep == 1 && !usbHostActive);
  if (!inUsbSleep) {
    byte keepAlive[] = {0x63};
    CAN0.sendMsgBuf(0x563, 0, 1, keepAlive);
    sendIDriveLight(true);
    lcd.display();
    updateLCD();
  } else {
    sendIDriveLight(false);
    clearLcdCompletely();
  }
}

void loop() {
  if (!manualUsbKill && !waitingUsbReattach) {
    pollSerial();
    updateActiveTaps();
  }

  unsigned long now = millis();
  if (!manualUsbKill && waitingUsbReattach) {
#if defined(USBCON)
    bool usbReady = USBDevice.configured();
#else
    bool usbReady = true;
#endif
    if (usbReady || (now - usbReattachStartedMs >= 2500UL)) {
      waitingUsbReattach = false;
      if (usbReady) {
        Keyboard.begin();
        Gamepad.begin();
        Media.begin();
      }
    }
  }

  usbHostActive = detectUsbHostActive(now);
  bool nowUsbSleep = manualUsbKill || waitingUsbReattach ||
                     (extraSettings.usbSleep == 1 && !usbHostActive);
  if (nowUsbSleep != inUsbSleep) {
    inUsbSleep = nowUsbSleep;
    if (inUsbSleep) {
      if (!manualUsbKill && !waitingUsbReattach) {
        stopHold(heldStickSlot);
        stopHold(heldBtnSlot);
        stopAllExtHolds();
        if (mediaActive) {
          mediaActive = false;
          Media.release();
        }
      }
      isSimHubConnected = false;
      isGameRunning = false;
      gamePit = 0;
      gameRPM = 0;
      navPressed = false;
      modeBlinkUntil = 0;
      pitFlashPreviewUntil = 0;
      messageTimer = 0;
      wakeUntil = 0;
      sendIDriveLight(false);
      clearLcdCompletely();
    } else {
      byte keepAlive[] = {0x63};
      CAN0.sendMsgBuf(0x563, 0, 1, keepAlive);
      sendIDriveLight(true);
      lastKeepAlive = now;
      wakeUntil = now + 5000UL;
      lcd.display();
      lcd.backlight();
      backlightOn = true;
      updateLCD();
    }
  }

  if (!manualUsbKill && !waitingUsbReattach && mediaActive &&
      (long)(now - mediaReleaseAt) >= 0) {
    mediaActive = false;
    Media.release();
  }

  // SimHub heartbeat timeout -> return cleanly to WAITING SIMHUB
  if (isSimHubConnected && (now - lastTelemetryReceived > TELEMETRY_TIMEOUT_MS)) {
    isSimHubConnected = false;
    isGameRunning = false;
    gamePit = 0;
    gameRPM = 0;
    updateLCD();
  }

  // Debounced EEPROM save after adjusting Pit Flash on the iDrive wheel
  if (pitFlashSaveAt > 0 && (long)(now - pitFlashSaveAt) >= 0) {
    pitFlashSaveAt = 0;
    saveConfig();
  }

  // Backlight management: USB off sleep, mode blink, pit flash preview, shift light, or pit limiter flash
  if (inUsbSleep) {
    if (backlightOn) {
      lcd.noBacklight();
      backlightOn = false;
      flashPhaseOn = true;
    }
  } else if (modeBlinkUntil > 0) {
    if ((long)(now - modeBlinkUntil) >= 0) {
      modeBlinkUntil = 0;
      lcd.backlight();
      backlightOn = true;
    }
  } else {
    bool shouldFlash = false;
    unsigned long flashInterval = 80UL;

    if (pitFlashPreviewUntil > 0 && (long)(now - pitFlashPreviewUntil) < 0) {
      if (extraSettings.pitFlashMs > 0) {
        shouldFlash = true;
        flashInterval = extraSettings.pitFlashMs;
      }
    } else {
      pitFlashPreviewUntil = 0;
      if (isSimHubConnected && isGameRunning && activeMode != MODE_WINDOWS) {
        if (gamePit == 1) {
          if (extraSettings.pitFlashMs > 0) {
            shouldFlash = true;
            flashInterval = extraSettings.pitFlashMs;
          }
        } else if (gameMaxRPM > 0 && gameRPM > (long)gameMaxRPM * 96L / 100L) {
          shouldFlash = true;
          flashInterval = 80UL;
        }
      }
    }

    bool inPitMenu = (activeMode == MODE_SETUP && currentControlMode == 5);
    bool msgActive = (messageTimer > 0 && (long)(now - messageTimer) < 0);
    bool wakeActive = (wakeUntil > 0 && (long)(now - wakeUntil) < 0);
    if (!wakeActive)
      wakeUntil = 0;

    bool shouldSleep = (!isSimHubConnected && extraSettings.idleSleep == 1 &&
                        !inPitMenu && !msgActive && !wakeActive &&
                        activeMode != MODE_WINDOWS);

    if (shouldFlash) {
      if (now - lastFlashTime >= flashInterval) {
        lastFlashTime = now;
        flashPhaseOn = !flashPhaseOn;
        if (flashPhaseOn) {
          lcd.backlight();
          backlightOn = true;
        } else {
          lcd.noBacklight();
          backlightOn = false;
        }
      }
    } else if (shouldSleep) {
      if (backlightOn) {
        lcd.noBacklight();
        backlightOn = false;
        flashPhaseOn = true;
      }
    } else if (!backlightOn) {
      lcd.backlight();
      backlightOn = true;
      flashPhaseOn = true;
    }
  }

  // CAN Keep Alive (every 1s, only while not in USB sleep)
  if (!inUsbSleep && (now - lastKeepAlive > 1000UL)) {
    lastKeepAlive = now;
    byte keepAlive[] = {0x63};
    CAN0.sendMsgBuf(0x563, 0, 1, keepAlive);
    sendIDriveLight(true);
  }

  // Temporary LCD message expiry
  if (messageTimer > 0 && (long)(now - messageTimer) >= 0) {
    messageTimer = 0;
    updateLCD();
  }

  // Periodic LCD refresh
  static unsigned long lastRefresh = 0;
  bool animActive = (activeMode == MODE_WINDOWS) ||
                    (activeMode == MODE_DRIVE && isSimHubConnected &&
                     isGameRunning && gamePit == 0 && raceScreenPage == 5);
  unsigned long refreshMs = animActive ? 65UL : 150UL;
  if (!inUsbSleep && (now - lastRefresh >= refreshMs)) {
    lastRefresh = now;
    updateLCD();
  }

  // Long hold: NAV Button -> Ignition / Long Slot
  if (!inUsbSleep && navPressed && !navLongFired &&
      (now - navPressTime >= HOLD_THRESHOLD_MS)) {
    navLongFired = true;
    executeSlotPress(SLOT_BTN_NAV_LONG, heldBtnSlot);
  }

  pollCAN();
  pollExternalInputs(now);
}
