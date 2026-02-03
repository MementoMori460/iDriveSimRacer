/*
 * SoftI2CMaster.h -- Multi-instance software I2C Master library
 *
 * Adapted for local project usage.
 */

#ifndef SoftI2CMaster_h
#define SoftI2CMaster_h

#include <Arduino.h>

class SoftI2CMaster {
public:
  SoftI2CMaster(uint8_t sdaPin, uint8_t sclPin) {
    _sdaPin = sdaPin;
    _sclPin = sclPin;
    _usePullups = true;
  }

  void begin() {
    pinMode(_sdaPin, INPUT);
    pinMode(_sclPin, INPUT);
    if (_usePullups) {
      digitalWrite(_sdaPin, HIGH);
      digitalWrite(_sclPin, HIGH);
    }
  }

  uint8_t start(uint8_t address) {
    // Start condition
    i2c_start();
    // Send address + Write bit (0)
    return i2c_write((address << 1) | 0);
  }

  void stop() { i2c_stop(); }

  uint8_t write(uint8_t data) { return i2c_write(data); }

  // Basic low-level I2C
private:
  uint8_t _sdaPin;
  uint8_t _sclPin;
  bool _usePullups;

  void i2c_start() {
    digitalWrite(_sdaPin, LOW); // SDA Low
    pinMode(_sdaPin, OUTPUT);
    delayMicroseconds(5);
    digitalWrite(_sclPin, LOW); // SCL Low
    pinMode(_sclPin, OUTPUT);
    delayMicroseconds(5);
  }

  void i2c_stop() {
    pinMode(_sclPin, OUTPUT); // Ensure SCL is low first
    digitalWrite(_sclPin, LOW);
    pinMode(_sdaPin, OUTPUT);
    digitalWrite(_sdaPin, LOW);

    // Stop condition: SCL High, then SDA High
    pinMode(_sclPin, INPUT); // SCL High (pullup)
    delayMicroseconds(5);
    pinMode(_sdaPin, INPUT); // SDA High (pullup)
    delayMicroseconds(5);
  }

  uint8_t i2c_write(uint8_t c) {
    for (uint8_t i = 0; i < 8; i++) {
      pinMode(_sclPin, OUTPUT); // SCL Low
      digitalWrite(_sclPin, LOW);

      if (c & 0x80) {
        pinMode(_sdaPin, INPUT); // SDA High
      } else {
        pinMode(_sdaPin, OUTPUT);
        digitalWrite(_sdaPin, LOW); // SDA Low
      }
      c <<= 1;
      delayMicroseconds(5); // Setup time

      pinMode(_sclPin, INPUT); // SCL High (Clock pulse)
      // While SCL is low (clock stretching) - not implemented for simplicity
      delayMicroseconds(5); // Hold time
    }

    // ACK / NACK
    pinMode(_sclPin, OUTPUT); // SCL Low
    digitalWrite(_sclPin, LOW);
    pinMode(_sdaPin, INPUT); // Release SDA for ACK
    delayMicroseconds(5);

    pinMode(_sclPin, INPUT); // SCL High
    delayMicroseconds(5);
    uint8_t ack = !digitalRead(_sdaPin); // Read ACK

    pinMode(_sclPin, OUTPUT); // SCL Low
    digitalWrite(_sclPin, LOW);

    return ack;
  }
};

#endif
