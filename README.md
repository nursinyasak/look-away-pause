# Look Away Pause

Dizi ya da film izlerken ekrana bakmadığınızda tarayıcıdaki videoyu durduran, geri baktığınızda devam ettiren Python uygulaması.

## Nasıl çalışır?

    Kamera → Yüz analizi → Baş yönü ve gözler → Gecikmeli karar → Videoyu durdur / devam ettir

1. OpenCV kameradan kareleri alır.
2. MediaPipe Face Landmarker yüzü analiz eder.
3. Dönüşüm matrisinden başın sağa-sola (yaw) ve yukarı-aşağı (pitch) açıları hesaplanır. Göz hareketleri ve göz kapalılığı ek kontrol olarak kullanılır.
4. 1,5 saniye bakılmazsa video durur, 0,5 saniye bakılırsa devam eder.

## Neden bu yöntemler?

| Seçim | Nedeni |
|---|---|
| Python | Görüntü işleme kütüphaneleri hazır, prototip geliştirmek hızlı |
| MediaPipe | Hazır model sunar, veri toplayıp model eğitmeyi gerektirmez ve CPU’da çalışabilir |
| Öncelikle baş yönü | Sıradan bir webcam’de göz bebeği takibinden daha kararlıdır |
| Yumuşatma | Açılardaki anlık titremeyi azaltır |
| Gecikme | Göz kırpma ya da kısa bakışlarda videonun durmasını önler |
| Windows medya oturumu | Yalnızca tarayıcıyı hedefler, masaüstü Spotify etkilenmez; elle durdurulmuş videoyu başlatmaz |

Görüntüler bilgisayarda işlenir; kaydedilmez ve gönderilmez.

## Kurulum (Windows)

    pip install -r requirements.txt
    python main.py

İlk çalıştırmada yüz modeli indirilir.

## Kullanım

Uygulama penceresi seçiliyken:

- `k`: ekrana bakarken kalibre eder
- `a`: özelliği açar ya da kapatır
- `q`: çıkar

## Sınırlamalar

- Yalnızca Windows’ta çalışır.
- Tarayıcıdan açılan müzik de durabilir.
- Loş ışık ve gözlük yansıması algılamayı zayıflatabilir.
- Eşik değerleri kameraya ve oturuş konumuna göre ayar isteyebilir.

## Geliştirme fikirleri

- [ ] Tarayıcı eklentisi
- [ ] Ayarlanabilir eşikler
- [ ] Doğruluk testleri
