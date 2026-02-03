#include "LiquidCrystal_Soft.h"
#include <Arduino.h>
#include <SPI.h>
#include <mcp_can.h>

// -----------------------------------------------------------
// AYARLAR
// -----------------------------------------------------------
// LCD Pinleri (Software I2C: SDA=4, SCL=5)
#define SDA_PIN 4
#define SCL_PIN 5
#define I2C_ADDR 0x27

// CAN Bus Chip Select Pini (Seeed V2.0 -> 9)
const int SPI_CS_PIN = 9;

// Nesneler
LiquidCrystal_Soft lcd(I2C_ADDR, SDA_PIN, SCL_PIN);
MCP_CAN CAN0(SPI_CS_PIN);

// Durum Değişkenleri
unsigned long lastKeepAlive = 0;
long lastRotaryValue = -1;

void setup() {
  Serial.begin(115200);

  // LCD Başlat
  lcd.begin(16, 2);
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("BMW iDrive ZBE3");

  // CAN Bus Başlat (500kbps)
  if (CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_16MHZ) == CAN_OK) {
    Serial.println("CAN Init OK!");
    lcd.setCursor(0, 1);
    lcd.print("CAN: 500kbps OK");
  } else if (CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_8MHZ) == CAN_OK) {
    Serial.println("CAN Init OK (8MHz)!");
    lcd.setCursor(0, 1);
    lcd.print("CAN: 8MHz OK ");
  } else {
    Serial.println("CAN Init Failed");
    lcd.setCursor(0, 1);
    lcd.print("Init Fail!");
  }

  // Modu Normal'e al
  CAN0.setMode(MCP_NORMAL);

  // --- İLK UYANDIRMA ---
  byte wake[] = {0xFD, 0x00};
  CAN0.sendMsgBuf(0x202, 0, 2, wake);
  delay(10);
  CAN0.sendMsgBuf(0x202, 0, 2, wake);
  delay(10);
}

long unsigned int rxId;
unsigned char len = 0;
unsigned char rxBuf[8];

void loop() {
  // -----------------------------------------------------------
  // 1. UYANDIRMA VE KEEP ALIVE (Sürekli)
  // -----------------------------------------------------------
  if (millis() - lastKeepAlive > 1000) {
    lastKeepAlive = millis();

    // Alive Mesajı
    byte keepAlive[] = {0x63};
    byte stat1 = CAN0.sendMsgBuf(0x563, 0, 1, keepAlive);

    // Işık Mesajı
    byte lightMsg[] = {0xFD, 0x00};
    byte stat2 = CAN0.sendMsgBuf(0x202, 0, 2, lightMsg);

    // DIAGNOSTIC (Sağ Üst Köşe)
    lcd.setCursor(15, 0);
    if (stat1 == CAN_OK || stat2 == CAN_OK)
      lcd.print(".");
    else
      lcd.print("E");
  }

  // -----------------------------------------------------------
  // 2. CAN BUS DİNLEME ve CEVAPLAMA
  // -----------------------------------------------------------
  if (CAN0.checkReceive() == CAN_MSGAVAIL) {
    CAN0.readMsgBuf(&rxId, &len, rxBuf);

    // --- INIT SEQUENCE (5E7 -> 273) ---
    if (rxId == 0x5E7) {
      byte receivedByte4 = rxBuf[3];
      byte statusByte = rxBuf[4];

      if (statusByte != 0x01) {
        byte resp[] = {0x1D, 0xE1, 0x00, 0xF0, 0xFF, 0x7F, 0xDE, receivedByte4};
        CAN0.sendMsgBuf(0x273, 0, 8, resp);
        lcd.setCursor(15, 0);
        lcd.print("I");
      }
    }

    // --- ROTARY DECODE (0x264) ---
    else if (rxId == 0x264) {
      long currentRotary = (long)rxBuf[4] * 256 + rxBuf[3];

      if (lastRotaryValue == -1) {
        lastRotaryValue = currentRotary;
      }

      if (currentRotary != lastRotaryValue) {
        lcd.clear();
        lcd.setCursor(0, 0);
        if (currentRotary > lastRotaryValue)
          lcd.print("SAG >> ");
        else
          lcd.print("SOL << ");
        lcd.print(currentRotary);
        lastRotaryValue = currentRotary;
      }
    }

    // --- BUTTON & STICK DECODE (0x267) ---
    else if (rxId == 0x267) {
      byte event = rxBuf[3];
      byte type = rxBuf[4];
      byte btn = rxBuf[5];

      // Debug için Serial Monitor'e yaz
      Serial.print("BTN -> Type: 0x");
      Serial.print(type, HEX);
      Serial.print(" | Code: 0x");
      Serial.print(btn, HEX);
      Serial.print(" | Event: 0x");
      Serial.println(event, HEX);

      lcd.setCursor(0, 0);

      // 1. JOYSTICK YÖNLERİ (Type 0xDD)
      if (type == 0xDD) {
        lcd.clear();
        lcd.print("JOYSTICK:");
        lcd.setCursor(0, 1);

        if (event == 0x11)
          lcd.print("YUKARI");
        else if (event == 0x21)
          lcd.print("SAG");
        else if (event == 0x41)
          lcd.print("ASAGI");
        else if (event == 0x81)
          lcd.print("SOL");
        else if (event == 0x00)
          lcd.print("BIRAKILDI"); // Release
        else {
          lcd.print("YON? 0x");
          lcd.print(event, HEX);
        }
      }

      // 2. JOYSTICK BASMA (Type 0xDE)
      else if (type == 0xDE) {
        if (event == 0x01) { // Press
          lcd.clear();
          lcd.print("JOYSTICK:");
          lcd.setCursor(0, 1);
          lcd.print("ORTA TUS (OK)");
        }
      }

      // 3. NORMAL TUŞLAR (Type 0xC0)
      else if (type == 0xC0 && event == 0x01) { // Normal Tuş & Basma
        lcd.clear();
        lcd.print("TUS BASILDI:");
        lcd.setCursor(0, 1);

        if (btn == 0x01)
          lcd.print("MENU");
        else if (btn == 0x08)
          lcd.print("RADIO");
        else if (btn == 0x10)
          lcd.print("MEDIA");
        else if (btn == 0x40)
          lcd.print("TEL");
        else if (btn == 0x04)
          lcd.print("OPTION");
        else if (btn == 0x02)
          lcd.print("BACK");
        else if (btn == 0x20)
          lcd.print("NAV");
        else {
          lcd.print("KOD: 0x");
          lcd.print(btn, HEX);
        }
      }
    }
  }
}
