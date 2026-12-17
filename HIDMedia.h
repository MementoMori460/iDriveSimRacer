#ifndef HID_MEDIA_H
#define HID_MEDIA_H

#include "HID.h"

#if defined(_USING_HID)

#define MEDIA_REPORT_ID 4

#define MEDIA_NEXT       0x00B5
#define MEDIA_PREV       0x00B6
#define MEDIA_PLAY_PAUSE 0x00CD
#define MEDIA_MUTE       0x00E2
#define MEDIA_VOL_UP     0x00E9
#define MEDIA_VOL_DOWN   0x00EA

static const uint8_t _mediaHidReportDescriptor[] PROGMEM = {
    0x05, 0x0C,             // USAGE_PAGE (Consumer Devices)
    0x09, 0x01,             // USAGE (Consumer Control)
    0xA1, 0x01,             // COLLECTION (Application)
    0x85, MEDIA_REPORT_ID,  //   REPORT_ID (4)
    0x19, 0x00,             //   USAGE_MINIMUM (0)
    0x2A, 0x3C, 0x02,       //   USAGE_MAXIMUM (0x023C)
    0x15, 0x00,             //   LOGICAL_MINIMUM (0)
    0x26, 0x3C, 0x02,       //   LOGICAL_MAXIMUM (0x023C)
    0x95, 0x01,             //   REPORT_COUNT (1)
    0x75, 0x10,             //   REPORT_SIZE (16)
    0x81, 0x00,             //   INPUT (Data,Ary,Abs)
    0xC0                    // END_COLLECTION
};

class HIDMedia_ {
public:
  HIDMedia_(void) {
    static HIDSubDescriptor node(_mediaHidReportDescriptor,
                                 sizeof(_mediaHidReportDescriptor));
    HID().AppendDescriptor(&node);
  }

  void begin(void) { release(); }

  void press(uint16_t usage) {
    uint8_t buf[2] = {(uint8_t)(usage & 0xFF), (uint8_t)(usage >> 8)};
    HID().SendReport(MEDIA_REPORT_ID, buf, 2);
  }

  void release(void) {
    uint8_t buf[2] = {0, 0};
    HID().SendReport(MEDIA_REPORT_ID, buf, 2);
  }
};

#endif // _USING_HID
#endif // HID_MEDIA_H
