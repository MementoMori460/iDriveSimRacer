# 🏎️ iDrive Button Box - Kullanım Kılavuzu

## 📺 LCD Ekran Durumları
1. **SimHub Kapalıyken:** Ekranda **`WAITING SIMHUB`** ve alt satırda aktif mod (`DRIVE` / `SETUP`) görünür.
2. **SimHub Açık, Oyun Beklenirken:** Ekranda **`READY TO RACE`** yazar.
3. **Oyun Başladığında:** Canlı vites, hız, tur süresi, TC/ABS/Map/Bias verileri ve RPM > %96 / Pit Limiter flaşı devreye girer.

---

## ⚙️ Tuş & Gamepad Özelleştirme (`iDrive_Ayarla.bat`)
Tüm 30 iDrive girişini (Sürüş Modu, Ayar Modu ve Genel Tuşlar) bilgisayarınızdan özelleştirebilirsiniz:
* **`iDrive_Ayarla.bat`** dosyasını çift tıklayarak yönetici uygulamasını açın.
* Her slota:
  * **Tek tuş** veya **Ctrl / Shift / Alt / Win kombinasyonu** (klavyeden basarak yakalama destekli),
  * **USB Gamepad Butonu (1–32)** (Thrustmaster direksiyonunuzdan buton numarası okuyarak veya elle seçerek — Arduino Leonardo Windows'ta 32 butonlu bir oyun kumandası olarak görünür),
  * **Tek Basım (Tap)** veya **Basılı Tut (Hold)** davranışı ve özel **LCD uyarı etiketi** atayabilirsiniz.
* Değişiklikleri **`Arduino'ya Kaydet (EEPROM)`** ile kalıcı hale getirin.
* *(Not: SimHub kullanacağınız zaman aynı COM portu çakışmaması için yapılandırıcı penceresini kapatın.)*

---

## 🔄 MOD DEĞİŞİMİ (3 Mod Döngüsü)
**`OPTION`** tuşuna basarak 3 mod arasında sırayla geçiş yaparsınız:
**`WINDOWS` → `SETUP` → `DRIVE`**
*(Orta tuşa 0.6 sn basılı tutma özelliği kaldırıldı; artık `OPTION` tuşu her zaman mod değiştirir — oyundayken bile tek tuşla Windows Medya moduna geçip ses/şarkı kontrolü yapabilirsiniz.)*

---

## 0. WINDOWS / MEDYA MODU (`WINDOWS`)
*SimHub açıkken de kapalıyken de `OPTION` ile bu moda geçebilirsiniz. Ekranda çalan şarkı ve sanatçı adı kayan yazı olarak görünür.*

* **Tekerlek Sağ / Sol:** Windows Ses Aç / Ses Kıs
* **Stick Orta:** Play / Pause
* **Stick Sağ / Sol:** Sonraki / Önceki Parça
* **Stick İleri / Geri:** Sessize Al / Aç (Mute)
* *(SimHub kapalıyken şarkı bilgisini LCD'ye aktarmak için `iDrive_Medya_Baslat.bat` dosyasını çalıştırabilirsiniz; SimHub açıkken `simhub.js` otomatik gönderir.)*

---

## A. SÜRÜŞ MODU (DRIVE MODE) - [Varsayılan]
*Pistteyken kullanılır. Joystick vites ve el freni/debriyaj görevi görür.*

| Tuş | Varsayılan Fonksiyon | Varsayılan Çıkış | Ekran |
| :--- | :--- | :--- | :--- |
| **Stick İLERİ** | Vites Büyüt | Space | `GEAR +` |
| **Stick GERİ** | Vites Küçült | Left Alt | `GEAR -` |
| **Stick SOL** | El Freni (Basılı Tut) | H | `HANDBRAKE` |
| **Stick SAĞ** | Debriyaj (Basılı Tut) | C | `CLUTCH` |
| **Stick ORTA** | Korna | K | `HORN` |
| **Tekerlek** | Ekran Sayfası | - | Hız/Tur/Delta Değişir |

---

## B. AYAR MODU (SETUP MODE)
*Elektronikleri ayarlamak için kullanılır. Joystick menü gezgincisidir.*

| Tuş | Varsayılan Fonksiyon | Varsayılan Çıkış | Ekran |
| :--- | :--- | :--- | :--- |
| **Stick ORTA** | **Ayar Seç (Döngü)** | (Sıradakine geçer) | `FFB` -> `ABS` -> `TC` -> `BIAS` -> `MAP` -> `PIT FLASH` |
| **Tekerlek** | **Ayarı Değiştir** | `+/-` (PIT FLASH'ta 0=Kapalı veya 40–1000 ms) | `>>` / `<<` ok çıkar |
| **Stick YÖNLER** | Araç İçi Menü (MFD) | Ok Tuşları | - |
| **MENU** | FFB Seç | - | `FFB GAIN` |
| **MEDIA** | ABS Seç | - | `ABS LEVEL` |
| **TEL** | TC Seç | - | `TC LEVEL` |
| **RADIO** | Bias Seç | - | `BRAKE BIAS` |
| **NAV (Kısa)** | Map Seç | - | `ENGINE MAP` |

---

## C. GENEL TUŞLAR (Her Zaman Aktif)

| Tuş | Varsayılan Fonksiyon | Varsayılan Çıkış | Ekran |
| :--- | :--- | :--- | :--- |
| **NAV (0.6s Uzun Bas)** | **Kontak / Marş** | Shift + I | `IGNITION` |
| **OPTION** | **Mod Değiştir (Döngü)** | `WINDOWS -> SETUP -> DRIVE` | Mod Banner |
| **BACK** | **Pause (Basılı Tut)** | ESC (Basılı Tut) | `PAUSE` |
