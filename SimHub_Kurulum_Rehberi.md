# SimHub Kurulum ve Entegrasyon Rehberi

`simhub.js` dosyasındaki kodun SimHub'a nasıl ekleneceği aşağıda adım adım anlatılmıştır. Bu işlem **Custom Serial** eklentisi kullanılarak yapılır.

> **Önemli:** SimHub ve `iDrive_Ayarla.bat` (Yapılandırıcı) aynı anda aynı `COM` portunu (`COM7`) kullanamaz. Tuş atamalarını değiştirdikten sonra yapılandırıcıyı kapatıp SimHub'ı açın.

## 1. Custom Serial Eklentisini Aktif Etme
1. SimHub'ı açın.
2. Sol menüden **"Settings"** (Ayarlar) -> **"Plugins"** sekmesine gidin.
3. Listede **"Custom Serial devices"** eklentisini bulun ve **ENABLED** (Aktif) olduğundan emin olun.

## 2. Yeni Cihaz Profili Oluşturma
1. Sol menüde beliren **"Custom Serial"** sekmesine tıklayın.
2. **"New Profile"** butonuna basarak yeni bir profil oluşturun (Adını örn: `iDrive Pro` koyabilirsiniz).

## 3. Bağlantı Ayarları
Ekranın üst kısmındaki bağlantı ayarlarını şu şekilde yapın (Arduino kodundaki `Serial.begin(115200)` ile uyumlu olmalı):

* **Port**: Arduino Leonardo'nun bağlı olduğu COM portunu seçin (örn: `COM10`).
* **Baud rate**: `115200`
* **Data bits**: `8`
* **Parity**: `None`
* **Stop bits**: `1`
* **Enable DTR / RTS**: Açık olmalı (Arduino Leonardo USB CDC veri akışı için gereklidir).
* **Automatic reconnect**: Açık olması önerilir (USB çıkar-tak veya güncelleme sonrası otomatik bağlanır).

## 4. Javascript Kodunu Ekleme
1. Profil ayarlarında **"Update message"** bölümüne gidin.
2. **"Edit mode"** seçeneğini **"Javascript Code"** olarak seçin.
3. Aşağıdaki kodu (güncel `simhub.js` ile birebir aynıdır) yapıştırın:

```javascript
/* G:Gear|S:Speed|C:Current|L:Last|BS:Best|D:Delta|T:TC|F:Bias|M:Map|A:ABS|LP:Lap|R:RPM|MR:MaxRPM|P:Pit|GR:GameRunning|MA:MediaArtist|MT:MediaTitle */

function n(p, dec) {
    try {
        var v = $prop(p);
        if (v == null || v === "" || v === "N/A") return "0";
        var num = Number(v);
        if (isNaN(num)) return "0";
        return num.toFixed(dec);
    } catch (e) { return "0"; }
}

function t(p) {
    try {
        var v = $prop(p);
        if (v == null || v === "" || v === "N/A") return "0:00.000";
        if (typeof v === 'string') return v;
        return format(v, 'm\\:ss\\.fff');
    } catch (e) { return "0:00.000"; }
}

function cleanText(p, maxLen) {
    try {
        var v = $prop(p);
        if (v == null) return "";
        var s = String(v);
        s = s.replace(/ğ/g, "g").replace(/Ğ/g, "G")
             .replace(/ü/g, "u").replace(/Ü/g, "U")
             .replace(/ş/g, "s").replace(/Ş/g, "S")
             .replace(/ı/g, "i").replace(/İ/g, "I")
             .replace(/ö/g, "o").replace(/Ö/g, "O")
             .replace(/ç/g, "c").replace(/Ç/g, "C");
        s = s.replace(/\|/g, " ").replace(/[\r\n]+/g, " ");
        s = s.replace(/[^\x20-\x7E]/g, "");
        if (s.length > maxLen) s = s.substring(0, maxLen);
        return s.trim();
    } catch (e) { return ""; }
}

var gear = $prop('Gear');
if (gear == null || gear == '') gear = 'N';
if (gear == '0' || gear === 0) gear = 'N';
if (gear == '-1' || gear === -1) gear = 'R';

var spd = n('SpeedKmh', 0);
var curTime = t('CurrentLapTime');
var lastTime = t('LastLapTime');
var bestTime = t('BestLapTime');
var delta = n('DeltaToSessionBest', 2);
var tc = n('TCLevel', 0);
var abs = n('ABSLevel', 0);
var bias = n('BrakeBias', 1);
var map = n('EngineMap', 0);
var lap = $prop('CurrentLap') || "1";
var rpm = n('Rpms', 0);
var mRpm = n('MaxRpm', 0);
var pit = $prop('PitLimiterOn') ? "1" : "0";

// Detect if game is actually running
var gameRunning = $prop('DataCorePlugin.GameRunning') ? "1" : "0";
var mArtist = cleanText('MediaInfo.Artist', 20);
var mTitle = cleanText('MediaInfo.Title', 26);

var parts = [
    "G:" + gear, "S:" + spd, "C:" + curTime, "L:" + lastTime, "BS:" + bestTime, "D:" + delta,
    "T:" + tc, "F:" + bias, "M:" + map, "A:" + abs, "LP:" + lap, "R:" + rpm, "MR:" + mRpm, "P:" + pit,
    "GR:" + gameRunning, "MA:" + mArtist, "MT:" + mTitle
];
return "|" + parts.join("|") + "\n";
```

4. **"Update frequency"** (Güncelleme hızı) ayarını **10 Hz – 20 Hz** yapın. Arduino LCD'yi 150 ms'de bir günceller.

### 4.1. Bağlanma ve Kapanma Mesajları (İsteğe Bağlı ama Önerilen)
Protocol definition altındaki iki alana (**Edit mode: Javascript**) aşağıdaki tek satırları eklerseniz:

* **Message after device connect:**
  ```javascript
  return "$HELLO\n";
  ```
  SimHub bağlandığı anda ekranda kısa süre `SIMHUB CONNECTED` gösterir ve uyku modundan çıkar.

* **Message before device disconnect:**
  ```javascript
  return "$BYE\n";
  ```
  SimHub kapandığında 3 saniye beklemeden anında `WAITING SIMHUB` durumuna geçer ve uyku modu açıksa LCD arka ışığını kapatır.

## 5. LCD Ekran Durumları ve Test
* **SimHub Kapalı / Bağlantı Yok:** LCD'de **`WAITING SIMHUB`** yazar; **Uyku Modu** açıksa arka ışık kapanır (iDrive'a dokunduğunuzda 5 sn yanar).
* **SimHub Açık / Oyun Kapalı (`GR:0`):** LCD'de **`READY TO RACE`** yazar.
* **Oyun Açık (`GR:1`):** Vites, hız, tur, TC/ABS/Map/Bias değerleri ve %96+ RPM'de Shift Light flaşı + ayarlanabilir Pit Limiter flaşı aktif olur.
