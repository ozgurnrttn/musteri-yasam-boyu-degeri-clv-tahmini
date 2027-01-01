# Müşteri Yaşam Boyu Değeri (CLV) Tahmini

Ana teslimat: **`rapor.html`** — tarayıcıda çift tıklayarak açılır, internet bağlantısı gerektirmez.
Grafikler HTML içine gömülü SVG'dir; dışarıdan betik veya yazı tipi indirmez.

<!-- ozet -->
## Özet

| | |
|---|---|
| **Sorun** | Önümüzdeki altı ayda hangi müşterinin ne kadar gelir bırakacağını tahmin edip pazarlama bütçesini buna göre dağıtmak. |
| **Yaklaşım** | Bir online perakendecinin 1.067.371 fatura satırında iadeleri netleyip eğitim ve testi takvime göre ayırdım; olasılıksal müşteri modellerini (BG/NBD + Gamma-Gamma) ve makine öğrenmesini aynı test döneminde, basit bir kuralla birlikte karşılaştırdım. |
| **Bulgu** | En iyi model “son 180 günü taşı” kuralını yalnızca %5,3 geçiyor. Gelirin %67'si 796 Şampiyon müşteride; Riskli segmentte model en çok yanılıyor ama bu müşterilerin %55'i geri döndü. |
| **Önerilen aksiyon** | Bütçeyi tahmin edilen gelirden değil net katkıdan kurmak; Şampiyonlar için tahmini harcama tavanı değil alt sınır saymak; geri kazanım bütçesini belirsizliğin en yüksek olduğu Riskli segmente ayırmak. |

Ayrıntılı anlatım: [ozgurnurettinozturk.com/projeler/musteri-yasam-boyu-degeri-clv-tahmini](https://ozgurnurettinozturk.com/projeler/musteri-yasam-boyu-degeri-clv-tahmini)
<!-- /ozet -->

## Ne yapıldı

Online Retail II veri setinin 25 aylık işlem kayıtları üzerinde, her müşterinin **sonraki 183 günde**
getireceği net gelir tahmin edildi. Eğitim/test ayrımı takvim zamanına göre yapıldı; test dönemi
(10.06.2011 – 09.12.2011) model tarafından hiç görülmedi.

| | |
|---|---|
| Veri | [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI, CC BY 4.0 |
| Veri dönemi | 2009-12-01 – 2011-12-09 (739 gün) |
| Test kohortu | 4.326 müşteri |
| En iyi model | BG/NBD + Gamma-Gamma — MAE 607 GBP |
| En güçlü temel tahmin | Son 180 günü taşı — MAE 641 GBP |
| Üst %10 yakalama | %61,5 (kusursuz sıralamanın tavanı %68,8) |

## Çalıştırma

Veri dosyası depoda yok (45 MB). UCI'dan indirip `veri/online_retail_II.xlsx` olarak koyun
veya yolunu argüman olarak verin. Komutlar bu klasörden çalıştırılır:

```
python kod/01_incele.py veri/online_retail_II.xlsx
python kod/02_hazirla.py
python kod/03_model.py
python kod/04_grafik.py
python kod/05_rapor.py
python kod/06_disaktar.py
```

Gereken paketler: `pandas`, `numpy`, `scipy`, `scikit-learn`, `openpyxl`.
BG/NBD ve Gamma-Gamma hazır kütüphaneyle değil, olabilirlik fonksiyonlarından doğrudan yazıldı
(`kod/03_model.py`), Nelder–Mead ile kestirildi.

## Dosyalar

| Yol | İçerik |
|---|---|
| `rapor.html` | Ana teslimat — tek dosyalık rapor |
| `kod/01_incele.py` | İki Excel sayfasını birleştirir, yapı ve kalite teşhisi |
| `kod/02_hazirla.py` | Temizlik, iade netleme, 24 özellik, zaman bazlı hedefler |
| `kod/03_model.py` | Temel tahminler, BG/NBD + Gamma-Gamma, gradyan artırma, metrikler, segmentler |
| `kod/04_grafik.py` | Gömülü SVG grafikler |
| `kod/05_rapor.py` | `rapor.html` üretimi |
| `kod/06_disaktar.py` | Müşteri bazında tahminlerin CSV çıktısı |
| `cikti/sonuc.json` | Tüm metrikler, model parametreleri, kırılımlar |
| `cikti/clv_tahminleri.csv` | 4.326 müşteri × 17 sütun: tahmin, p10–p90 aralığı, gerçekleşen, hata |
| `cikti/*.pkl` | Ara çıktılar (yeniden üretilebilir) |

`cikti/raw.pkl` (95 MB ham veri önbelleği) silindi; `01_incele.py` yeniden üretir.

## Not

Rapordaki brüt kâr ve net katkı rakamları **senaryodur** — veri setinde maliyet ve marj alanı yok.
Edinim kanalı alanı da yok; kanal kırılımı yerine edinim çeyreği ve ülke grubu vekil olarak kullanıldı.
Tahminler beklenen değerdir, gelir garantisi değil.
