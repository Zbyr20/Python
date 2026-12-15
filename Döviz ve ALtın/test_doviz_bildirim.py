"""Çalıştırma (bu klasörde): python -m unittest -v
İnternet gerekmez; TCMB today.xml biçiminde örnek veri kullanılır."""
import unittest

from doviz_bildirim import kurlari_ayristir, mesaj_olustur

ORNEK = """<?xml version="1.0" encoding="UTF-8"?>
<Tarih_Date Tarih="12.12.2026" Date="12/12/2026" Bulten_No="2026/240">
  <Currency CrossOrder="0" Kod="USD" CurrencyCode="USD">
    <Unit>1</Unit><Isim>ABD DOLARI</Isim><CurrencyName>US DOLLAR</CurrencyName>
    <ForexBuying>42.5012</ForexBuying><ForexSelling>42.5778</ForexSelling>
  </Currency>
  <Currency CrossOrder="9" Kod="EUR" CurrencyCode="EUR">
    <Unit>1</Unit><Isim>EURO</Isim><CurrencyName>EURO</CurrencyName>
    <ForexBuying>49.8100</ForexBuying><ForexSelling>49.9000</ForexSelling>
  </Currency>
  <Currency CrossOrder="12" Kod="JPY" CurrencyCode="JPY">
    <Unit>100</Unit><Isim>JAPON YENİ</Isim><CurrencyName>JAPENESE YEN</CurrencyName>
    <ForexBuying>27.3000</ForexBuying><ForexSelling>27.5000</ForexSelling>
  </Currency>
  <Currency CrossOrder="18" Kod="XDR" CurrencyCode="XDR">
    <Unit>1</Unit><Isim>ÖZEL ÇEKME HAKKI (SDR)</Isim><CurrencyName>SPECIAL DRAWING RIGHT (SDR)</CurrencyName>
    <ForexBuying>57.9000</ForexBuying><ForexSelling></ForexSelling>
  </Currency>
</Tarih_Date>""".encode("utf-8")


class KurTestleri(unittest.TestCase):
    def test_usd_eur_ve_tarih(self):
        veri = kurlari_ayristir(ORNEK, ("USD", "EUR"))
        self.assertEqual(veri["tarih"], "12.12.2026")
        self.assertAlmostEqual(veri["kurlar"]["USD"]["alis"], 42.5012)
        self.assertAlmostEqual(veri["kurlar"]["EUR"]["satis"], 49.9)

    def test_100_birimlik_kur_bir_birime_cevriliyor(self):
        veri = kurlari_ayristir(ORNEK, ("JPY",))
        self.assertAlmostEqual(veri["kurlar"]["JPY"]["alis"], 0.273)

    def test_bos_alan_cokertmiyor(self):
        veri = kurlari_ayristir(ORNEK, ("XDR",))
        self.assertIsNone(veri["kurlar"]["XDR"]["satis"])

    def test_listede_olmayan_kod_atlanıyor(self):
        veri = kurlari_ayristir(ORNEK, ("USD", "GBP"))
        self.assertEqual(list(veri["kurlar"]), ["USD"])

    def test_mesaj_tarihi_ve_kurlari_iceriyor(self):
        mesaj = mesaj_olustur(kurlari_ayristir(ORNEK, ("USD", "EUR")))
        self.assertIn("USD  Alış 42.5012  Satış 42.5778 TL", mesaj)
        self.assertIn("12.12.2026", mesaj)

    def test_bozuk_xml_hata_veriyor(self):
        with self.assertRaises(Exception):
            kurlari_ayristir(b"<html>bakim</html")


if __name__ == "__main__":
    unittest.main()
