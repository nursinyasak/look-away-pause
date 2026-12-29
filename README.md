# Look Away Pause

Ekrana bakmadığınızda tarayıcıdaki videoyu durduran, geri baktığınızda devam ettiren Python uygulaması.

## Nasıl çalışır?
Kamera → MediaPipe Face Landmarker → baş yönü → gecikmeli karar → Windows medya oturumu

## Kurulum (Windows)
    pip install -r requirements.txt
    python main.py

## Kullanım
`k` kalibre eder, `a` açar/kapatır, `q` çıkar.