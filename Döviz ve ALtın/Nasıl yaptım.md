1-Gerekli kütüphaneler
        pip install 
            requests
            beautifulsoup4 
            plyer

2-Kurulum ve çalıştırma (bu klasörde)
        pip install -r requirements.txt
        python doviz_bildirim.py

3-Testler (internet gerekmez)
        python -m unittest -v

Not: beautifulsoup4 artık gerekmiyor; XML'i Python'un kendi xml.etree modülü okuyor.
TCMB hafta sonu ve tatillerde son iş gününün kurunu yayınlar, bu yüzden bildirimde tarih de yazıyor.

