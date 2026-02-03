# SimHub Kurulum ve Entegrasyon Rehberi

`simhub.js` dosyasındaki kodun SimHub'a nasıl ekleneceği aşağıda adım adım anlatılmıştır. Bu işlem **Custom Serial** eklentisi kullanılarak yapılır.

## 1. Custom Serial Eklentisini Aktif Etme
1.  SimHub'ı açın.
2.  Sol menüden **"Settings"** (Ayarlar) -> **"Plugins"** sekmesine gidin.
3.  Listede **"Custom Serial devices"** eklentisini bulun ve **ENABLED** (Aktif) olduğundan emin olun.

## 2. Yeni Cihaz Profili Oluşturma
1.  Sol menüde beliren **"Custom Serial"** sekmesine tıklayın.
2.  **"New Profile"** butonuna basarak yeni bir profil oluşturun (Adını örn: "iDrive Pro" koyabilirsiniz).

## 3. Bağlantı Ayarları
Ekranın üst kısmındaki bağlantı ayarlarını şu şekilde yapın (Arduino kodundaki `Serial.begin(115200)` ile uyumlu olmalı):

*   **Port**: Arduino'nuzun bağlı olduğu COM portunu seçin (Arduino IDE'de görünen port).
*   **Baud rate**: `115200` (Çok önemli, yanlış olursa veri gelmez)
*   **Data bits**: `8`
*   **Parity**: `None`
*   **Stop bits**: `1`
*   **DTR / RTS**: Genelde kapalı kalabilir, çalışmazsa deneyebilirsiniz.

## 4. Javascript Kodunu Ekleme
SimHub'ın Arduino'ya ne göndereceğini belirlediğimiz yer burasıdır.

1.  Profil ayarlarında **"Update message"** veya **"Incoming data"** kısmına değil, **"Update message"** bölümüne odaklanın.
2.  **"Edit mode"** seçeneğini **"Javascript Code"** (Compute with Javascript) olarak seçin.
3.  Aşağıdaki boş kutuya, `simhub.js` dosyasındaki tüm kodu kopyalayıp yapıştırın:

```javascript
/* G:Gear|S:Speed|C:Current|L:Last|BS:Best|D:Delta|T:TC|F:Bias|M:Map|A:ABS|LP:Lap|R:RPM|MR:MaxRPM|P:Pit */
var g = $prop('GameRawData.Graphics.Gear');
var s = format($prop('GameRawData.Graphics.SpeedKmh'), "0");
var cur = format($prop('GameRawData.Graphics.currentTime'), "m:s.f");
var last = format($prop('GameRawData.Graphics.lastTime'), "m:s.f");
var best = format($prop('GameRawData.Graphics.bestTime'), "m:s.f");
var delta = format($prop('GameRawData.Graphics.iDeltaLapTime'), "0.00");
var tc = $prop('GameRawData.Graphics.TC');
var abs = $prop('GameRawData.Graphics.ABS');
var bias = format($prop('GameRawData.Graphics.BrakeBias'), "0.0");
var map = $prop('GameRawData.Graphics.EngineMap');
var lap = $prop('GameRawData.Graphics.completedLaps') + 1;
var rpm = $prop('GameRawData.Graphics.rpm');
var maxRpm = $prop('GameRawData.Graphics.maxRpm');
var pit = $prop('GameRawData.Graphics.isInPitLane');

if (g == 0) g = "N"; if (g == -1) g = "R";

return "G:" + g + "|S:" + s + "|C:" + cur + "|L:" + last + "|BS:" + best + "|D:" + delta + "|T:" + tc + "|F:" + bias + "|M:" + map + "|A:" + abs + "|LP:" + lap + "|R:" + rpm + "|MR:" + maxRpm + "|P:" + pit + "\n";
```

4.  **"Update frequency"** (Güncelleme hızı) ayarını **10 Hz** veya **20 Hz** yapmanız önerilir. Arduino kodunda 200ms'de bir LCD yenileme var, çok yüksek hız göndermek gereksiz işlemci yükü oluşturabilir.

## 5. Test Etme
1.  Bir oyun açın (veya SimHub'ın "Replay" özelliğini kullanarak kayıtlı bir yarışı oynatın).
2.  SimHub'da "Custom Serial" ekranında, gönderilen mesajların ("Outgoing data") aktığını görmelisiniz.
3.  Mesaj formatı şuna benzemeli: `G:3|S:120|C:1:22.5|...`
4.  Arduino ekranınızda verilerin değişmesi gerekir.
