#ifndef LiquidCrystal_Soft_h
#define LiquidCrystal_Soft_h

#include "SoftI2CMaster.h"
#include <Arduino.h>

// Commands
#define LCD_CLEARDISPLAY 0x01
#define LCD_RETURNHOME 0x02
#define LCD_ENTRYMODESET 0x04
#define LCD_DISPLAYCONTROL 0x08
#define LCD_CURSORSHIFT 0x10
#define LCD_FUNCTIONSET 0x20
#define LCD_SETCGRAMADDR 0x40
#define LCD_SETDDRAMADDR 0x80

// Flags for display entry mode
#define LCD_ENTRYRIGHT 0x00
#define LCD_ENTRYLEFT 0x02
#define LCD_ENTRYSHIFTINCREMENT 0x01
#define LCD_ENTRYSHIFTDECREMENT 0x00

// Flags for display on/off control
#define LCD_DISPLAYON 0x04
#define LCD_DISPLAYOFF 0x00
#define LCD_CURSORON 0x02
#define LCD_CURSOROFF 0x00
#define LCD_BLINKON 0x01
#define LCD_BLINKOFF 0x00

// Flags for display/cursor shift
#define LCD_DISPLAYMOVE 0x08
#define LCD_CURSORMOVE 0x00
#define LCD_MOVERIGHT 0x04
#define LCD_MOVELEFT 0x00

// Flags for function set
#define LCD_8BITMODE 0x10
#define LCD_4BITMODE 0x00
#define LCD_2LINE 0x08
#define LCD_1LINE 0x00
#define LCD_5x10DOTS 0x04
#define LCD_5x8DOTS 0x00

// Flags for backlight control
#define LCD_BACKLIGHT 0x08
#define LCD_NOBACKLIGHT 0x00

class LiquidCrystal_Soft : public Print {
public:
  LiquidCrystal_Soft(uint8_t addr, uint8_t sda, uint8_t scl) : _i2c(sda, scl) {
    _addr = addr;
    _cols = 16;
    _rows = 2;
    _backlightval = LCD_BACKLIGHT;
  }

  void begin(uint8_t cols, uint8_t rows) {
    _cols = cols;
    _rows = rows;
    _i2c.begin();

    delay(50);
    expanderWrite(_backlightval);
    delay(1000);

    // 4-bit initialization sequence
    write4bits(0x03 << 4);
    delayMicroseconds(4500);
    write4bits(0x03 << 4);
    delayMicroseconds(4500);
    write4bits(0x03 << 4);
    delayMicroseconds(150);
    write4bits(0x02 << 4);

    _displayfunction = LCD_4BITMODE | LCD_2LINE | LCD_5x8DOTS;
    command(LCD_FUNCTIONSET | _displayfunction);

    _displaycontrol = LCD_DISPLAYON | LCD_CURSOROFF | LCD_BLINKOFF;
    display();

    clear();

    _displaymode = LCD_ENTRYLEFT | LCD_ENTRYSHIFTDECREMENT;
    command(LCD_ENTRYMODESET | _displaymode);

    home();
  }

  void clear() {
    command(LCD_CLEARDISPLAY);
    delayMicroseconds(2000);
  }

  void home() {
    command(LCD_RETURNHOME);
    delayMicroseconds(2000);
  }

  void setCursor(uint8_t col, uint8_t row) {
    int row_offsets[] = {0x00, 0x40, 0x14, 0x54};
    if (row >= _rows) {
      row = _rows - 1;
    }
    command(LCD_SETDDRAMADDR | (col + row_offsets[row]));
  }

  void noDisplay() {
    _displaycontrol &= ~LCD_DISPLAYON;
    command(LCD_DISPLAYCONTROL | _displaycontrol);
  }
  void display() {
    _displaycontrol |= LCD_DISPLAYON;
    command(LCD_DISPLAYCONTROL | _displaycontrol);
  }

  void noBacklight() {
    _backlightval = LCD_NOBACKLIGHT;
    expanderWrite(0);
  }
  void backlight() {
    _backlightval = LCD_BACKLIGHT;
    expanderWrite(0);
  }

  inline size_t write(uint8_t value) {
    send(value, Rs);
    return 1;
  }

private:
  void command(uint8_t value) { send(value, 0); }

  void send(uint8_t value, uint8_t mode) {
    uint8_t highnib = value & 0xF0;
    uint8_t lownib = (value << 4) & 0xF0;
    write4bits((highnib) | mode);
    write4bits((lownib) | mode);
  }

  void write4bits(uint8_t value) {
    expanderWrite(value);
    pulseEnable(value);
  }

  void expanderWrite(uint8_t _data) {
    _i2c.start(_addr);
    _i2c.write((int)(_data) | _backlightval);
    _i2c.stop();
  }

  void pulseEnable(uint8_t _data) {
    expanderWrite(_data | En);
    delayMicroseconds(1);
    expanderWrite(_data & ~En);
    delayMicroseconds(50);
  }

  uint8_t _addr;
  uint8_t _cols;
  uint8_t _rows;
  uint8_t _backlightval;
  uint8_t _displayfunction;
  uint8_t _displaycontrol;
  uint8_t _displaymode;
  SoftI2CMaster _i2c;

  const uint8_t En = B00000100; // Enable bit
  const uint8_t Rw = B00000010; // Read/Write bit
  const uint8_t Rs = B00000001; // Register select bit
};

#endif
