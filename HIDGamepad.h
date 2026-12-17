#ifndef HID_GAMEPAD_H
#define HID_GAMEPAD_H

#include "HID.h"

#if defined(_USING_HID)

#define GAMEPAD_REPORT_ID 3

typedef struct __attribute__((packed)) {
  uint32_t buttons;
  int8_t x;
  int8_t y;
} GamepadReport;

static const uint8_t _gamepadHidReportDescriptor[] PROGMEM = {
    0x05, 0x01,             // USAGE_PAGE (Generic Desktop)
    0x09, 0x04,             // USAGE (Joystick)
    0xA1, 0x01,             // COLLECTION (Application)
    0x85, GAMEPAD_REPORT_ID,//   REPORT_ID (3)
    0x05, 0x09,             //   USAGE_PAGE (Button)
    0x19, 0x01,             //   USAGE_MINIMUM (Button 1)
    0x29, 0x20,             //   USAGE_MAXIMUM (Button 32)
    0x15, 0x00,             //   LOGICAL_MINIMUM (0)
    0x25, 0x01,             //   LOGICAL_MAXIMUM (1)
    0x75, 0x01,             //   REPORT_SIZE (1)
    0x95, 0x20,             //   REPORT_COUNT (32)
    0x81, 0x02,             //   INPUT (Data,Var,Abs)
    0x05, 0x01,             //   USAGE_PAGE (Generic Desktop)
    0x09, 0x30,             //   USAGE (X)
    0x09, 0x31,             //   USAGE (Y)
    0x15, 0x81,             //   LOGICAL_MINIMUM (-127)
    0x25, 0x7F,             //   LOGICAL_MAXIMUM (127)
    0x75, 0x08,             //   REPORT_SIZE (8)
    0x95, 0x02,             //   REPORT_COUNT (2)
    0x81, 0x02,             //   INPUT (Data,Var,Abs)
    0xC0                    // END_COLLECTION
};

class HIDGamepad_ {
public:
  HIDGamepad_(void) {
    static HIDSubDescriptor node(_gamepadHidReportDescriptor,
                                 sizeof(_gamepadHidReportDescriptor));
    HID().AppendDescriptor(&node);
    _report.buttons = 0;
    _report.x = 0;
    _report.y = 0;
  }

  void begin(void) {
    _report.buttons = 0;
    _report.x = 0;
    _report.y = 0;
    sendReport();
  }

  void pressButton(uint8_t btn) {
    if (btn < 1 || btn > 32)
      return;
    uint32_t bit = 1UL << (btn - 1);
    if ((_report.buttons & bit) == 0) {
      _report.buttons |= bit;
      sendReport();
    }
  }

  void releaseButton(uint8_t btn) {
    if (btn < 1 || btn > 32)
      return;
    uint32_t bit = 1UL << (btn - 1);
    if (_report.buttons & bit) {
      _report.buttons &= ~bit;
      sendReport();
    }
  }

  void releaseAll(void) {
    if (_report.buttons != 0) {
      _report.buttons = 0;
      sendReport();
    }
  }

  bool isPressed(uint8_t btn) const {
    if (btn < 1 || btn > 32)
      return false;
    return (_report.buttons & (1UL << (btn - 1))) != 0;
  }

private:
  GamepadReport _report;

  void sendReport(void) {
    HID().SendReport(GAMEPAD_REPORT_ID, &_report, sizeof(GamepadReport));
  }
};

#endif // _USING_HID
#endif // HID_GAMEPAD_H
