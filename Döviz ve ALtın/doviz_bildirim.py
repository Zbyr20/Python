"""TCMB günlük döviz kurlarını masaüstü bildirimi olarak gösterir.

Kullanım:
    pip install -r requirements.txt
    python doviz_bildirim.py

Kod iki parçaya ayrıldı:
- kurlari_ayristir(): sadece XML metnini işler (internet yok) → test edilebilir.
- doviz_kurlarini_al(): internetten indirir ve kurlari_ayristir()'ı çağırır.
"""
import xml.etree.ElementTree as ET

import requests

TCMB_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"
PARA_BIRIMLERI = ("USD", "EUR", "GBP")


def _sayi(currency, etiket):
    """<ForexBuying>34.1234</ForexBuying> → 34.1234; etiket yoksa veya boşsa None.

    Eski kod `usd.find("ForexBuying").text` yazıyordu: etiket yoksa find() None
    döner ve `.text` AttributeError ile patlar. Bazı para birimlerinde (ör. XDR)
    bu alanlar gerçekten boş gelir.
    """
    el = currency.find(etiket)
    if el is None or not (el.text or "").strip():
        return None
    return float(el.text.strip())


def kurlari_ayristir(xml_metni, kodlar=PARA_BIRIMLERI):
    """TCMB XML'inden {tarih, kurlar: {kod: {alis, satis}}} sözlüğü döndürür."""
    root = ET.fromstring(xml_metni)
    sonuc = {"tarih": root.get("Tarih"), "kurlar": {}}
    for kod in kodlar:
        currency = root.find(f"./Currency[@Kod='{kod}']")
        if currency is None:
            continue
        birim = int(_sayi(currency, "Unit") or 1)
        alis = _sayi(currency, "ForexBuying")
        satis = _sayi(currency, "ForexSelling")
        # JPY gibi bazıları 100 birim için verilir → 1 birime çevir
        sonuc["kurlar"][kod] = {
            "alis": alis / birim if alis is not None else None,
            "satis": satis / birim if satis is not None else None,
        }
    return sonuc


def mesaj_olustur(veri):
    satirlar = []
    for kod, kur in veri["kurlar"].items():
        if kur["alis"] is None:
            satirlar.append(f"{kod}: veri yok")
        else:
            satirlar.append(f"{kod}  Alış {kur['alis']:.4f}  Satış {kur['satis']:.4f} TL")
    # Hafta sonu / tatilde TCMB son iş gününün kurunu verir; tarihi göstermek önemli.
    satirlar.append(f"({veri['tarih']} tarihli TCMB kuru)")
    return "\n".join(satirlar)


def doviz_kurlarini_al():
    try:
        response = requests.get(TCMB_URL, timeout=10)
        response.raise_for_status()
        return mesaj_olustur(kurlari_ayristir(response.content))
    except requests.RequestException as e:
        return f"Bağlantı hatası: {e}"
    except (ET.ParseError, ValueError) as e:
        return f"TCMB verisi okunamadı: {e}"


def bildirim_gonder(mesaj):
    try:
        from plyer import notification
        notification.notify(
            title="💱 Anlık Döviz Kurları (TCMB)",
            message=mesaj,
            app_name="PythonHocam Döviz",
            timeout=8,  # Bildirimin ekranda kalma süresi (saniye)
        )
    except Exception as e:  # plyer kurulu değil / bildirim sistemi yok
        print(f"(Bildirim gösterilemedi: {e})")


if __name__ == "__main__":
    mesaj = doviz_kurlarini_al()
    print(mesaj)  # bildirim çıkmasa bile terminalde görünsün
    bildirim_gonder(mesaj)
