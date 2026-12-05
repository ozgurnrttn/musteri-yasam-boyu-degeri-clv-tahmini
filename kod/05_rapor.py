# -*- coding: utf-8 -*-
"""Tek dosyalik, cevrimdisi calisan rapor.html uretir."""
import json, pathlib, pandas as pd, numpy as np
OUT = pathlib.Path("cikti"); ROOT = pathlib.Path(".")
S=json.load(open(OUT/"sonuc.json",encoding="utf-8")); M=json.load(open(OUT/"meta.json",encoding="utf-8"))
G=json.load(open(OUT/"grafik.json",encoding="utf-8")); K=json.load(open(OUT/"kalib.json",encoding="utf-8"))
te=pd.read_pickle(OUT/"test_tahmin.pkl")
RAPOR_TARIHI="3 Aralık 2026"
def tl(v,d=0):
    s=f"{v:,.{d}f}"; return s.replace(",","§").replace(".",",").replace("§",".")
def pc(v,d=1): return f"%{v:,.{d}f}".replace(".",",")

AD={"M1. BG/NBD + Gamma-Gamma":"BG/NBD + Gamma-Gamma","M3. Iki asamali (sinif x Poisson regresyon)":"İki aşamalı (sınıflandırıcı × Poisson regresyon)",
    "M5. Gradyan artirma (Poisson, ham hedef)":"Gradyan artırma (Poisson sapma, ham hedef)","M2. Gradyan artirma (log hedef)":"Gradyan artırma (log hedef)",
    "M4. Ridge (log-log)":"Ridge regresyon (log–log)","T1. Son 180 gun taşıma":"Temel 1 · Son 180 günün gelirini taşı",
    "T2. Gunluk ortalama x 183":"Temel 2 · Günlük ortalama gelir × 183","T3. Kisi basi global ortalama":"Temel 3 · Herkese eğitim ortalaması"}
TIP={"M1. BG/NBD + Gamma-Gamma":"olasılıksal","M3. Iki asamali (sinif x Poisson regresyon)":"makine öğrenmesi",
     "M5. Gradyan artirma (Poisson, ham hedef)":"makine öğrenmesi","M2. Gradyan artirma (log hedef)":"makine öğrenmesi",
     "M4. Ridge (log-log)":"doğrusal","T1. Son 180 gun taşıma":"temel","T2. Gunluk ortalama x 183":"temel","T3. Kisi basi global ortalama":"temel"}
mt=S["metrik"]; mt99=S["metrik99"]; order=sorted(mt,key=lambda k:mt[k]["MAE"]); best=S["en_iyi"]
m1=mt[best]; t1=mt["T1. Son 180 gun taşıma"]
iyilesme=100*(t1["MAE"]-m1["MAE"])/t1["MAE"]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{
 --bg:#0b0a11; --bg2:#0f0e16; --card:#14121d; --card2:#191726; --line:#2a2738;
 --tx:#f3f2f7; --tx2:#b2bed6; --tx3:#6f7a96; --ac:#8b5cf6; --ac2:#22d3ee; --ac3:#f472b6; --warn:#fbbf24; --ok:#34d399;
 --fh:'Outfit','Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
 --fb:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
 --fm:ui-monospace,'SFMono-Regular','Cascadia Mono',Consolas,monospace;
 --mw:1060px;
}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--tx);font-family:var(--fb);font-size:16px;line-height:1.65;overflow-x:hidden}
.kap{max-width:var(--mw);margin:0 auto;padding:0 22px}
h1,h2,h3,h4{font-family:var(--fh);line-height:1.22;letter-spacing:-.02em}
h2{font-size:clamp(1.45rem,3.6vw,2rem);margin:0 0 6px}
h3{font-size:clamp(1.08rem,2.4vw,1.28rem);margin:30px 0 10px;color:var(--tx)}
h4{font-size:1rem;margin:20px 0 7px;color:var(--ac2);font-weight:600}
p{margin:0 0 13px;color:var(--tx2)}
p strong,li strong{color:var(--tx);font-weight:600}
a{color:var(--ac2);text-decoration:none;border-bottom:1px solid rgba(34,211,238,.3)}
a:hover{border-bottom-color:var(--ac2)}
ul,ol{margin:0 0 14px;padding-left:20px;color:var(--tx2)}
li{margin-bottom:7px}
code{font-family:var(--fm);font-size:.86em;background:#1d1a2b;padding:1.5px 5px;border-radius:4px;color:#d7cffb}

.kapak{position:relative;overflow:hidden;border-bottom:1px solid var(--line);
 background:radial-gradient(1100px 520px at 15% -10%,rgba(139,92,246,.22),transparent 60%),
            radial-gradient(760px 420px at 92% 8%,rgba(34,211,238,.14),transparent 62%),var(--bg)}
.kapak .kap{padding:54px 22px 44px}
.etiket{display:inline-flex;align-items:center;gap:8px;font-size:.73rem;letter-spacing:.14em;text-transform:uppercase;
 color:var(--ac2);border:1px solid rgba(34,211,238,.28);background:rgba(34,211,238,.07);padding:5px 11px;border-radius:99px;font-weight:600}
.kapak h1{font-size:clamp(2rem,6.2vw,3.5rem);margin:20px 0 14px;max-width:21ch}
.kapak h1 em{font-style:normal;background:linear-gradient(100deg,var(--ac),var(--ac2));-webkit-background-clip:text;
 background-clip:text;-webkit-text-fill-color:transparent;color:var(--ac)}
.ozet{font-size:clamp(1rem,2.3vw,1.14rem);color:var(--tx2);max-width:62ch;margin-bottom:28px}
.kunye{display:grid;grid-template-columns:repeat(auto-fit,minmax(212px,1fr));gap:1px;background:var(--line);
 border:1px solid var(--line);border-radius:14px;overflow:hidden;margin-top:6px}
.kunye div{background:var(--card);padding:14px 16px}
.kunye dt{font-size:.68rem;letter-spacing:.11em;text-transform:uppercase;color:var(--tx3);margin-bottom:5px;font-weight:600}
.kunye dd{font-size:.94rem;color:var(--tx);font-weight:500;line-height:1.45}
.kunye dd small{display:block;color:var(--tx3);font-weight:400;font-size:.8rem;margin-top:2px}
.belirsiz{color:var(--warn)}

nav{position:sticky;top:0;z-index:60;background:rgba(11,10,17,.9);backdrop-filter:blur(12px);
 border-bottom:1px solid var(--line)}
nav .kap{display:flex;gap:4px;overflow-x:auto;padding:0 14px;scrollbar-width:none}
nav .kap::-webkit-scrollbar{display:none}
nav a{flex:0 0 auto;padding:12px 11px;font-size:.81rem;color:var(--tx3);border:0;font-weight:500;white-space:nowrap}
nav a:hover{color:var(--tx)}
nav a.act{color:var(--ac2);box-shadow:inset 0 -2px 0 var(--ac2)}

section{padding:46px 0;border-bottom:1px solid var(--line)}
section>.kap>.no{font-family:var(--fm);font-size:.73rem;color:var(--ac);letter-spacing:.14em;margin-bottom:7px;font-weight:600}
.alt{color:var(--tx3);font-size:.93rem;margin:-2px 0 20px;max-width:70ch}

.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:12px;margin:22px 0}
.kpi div{background:var(--card);border:1px solid var(--line);border-radius:13px;padding:15px 16px;position:relative;overflow:hidden}
.kpi div::after{content:"";position:absolute;inset:0 auto auto 0;width:3px;height:100%;background:var(--ac);opacity:.85}
.kpi div.c2::after{background:var(--ac2)} .kpi div.c3::after{background:var(--ac3)} .kpi div.c4::after{background:var(--warn)}
.kpi b{display:block;font-family:var(--fh);font-size:clamp(1.35rem,3.5vw,1.72rem);font-weight:650;letter-spacing:-.02em;line-height:1.15}
.kpi span{display:block;font-size:.76rem;color:var(--tx3);margin-top:5px;line-height:1.4}
.kart{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:18px 0}
.kart.vurgu{border-color:rgba(139,92,246,.45);background:linear-gradient(160deg,rgba(139,92,246,.1),var(--card) 55%)}
.kart.uyari{border-color:rgba(251,191,36,.4);background:linear-gradient(160deg,rgba(251,191,36,.08),var(--card) 55%)}
.kart h4{margin-top:0}
.ikili{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.ucul{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}

figure{margin:20px 0;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 16px 12px;overflow:hidden}
figure svg.grafik{display:block;width:100%;height:auto}
figcaption{font-size:.81rem;color:var(--tx3);margin-top:10px;padding-top:10px;border-top:1px solid var(--line);line-height:1.5}
figcaption b{color:var(--tx2);font-weight:600}

.tbl{overflow-x:auto;margin:18px 0;border:1px solid var(--line);border-radius:13px;background:var(--card)}
table{width:100%;border-collapse:collapse;font-size:.855rem;min-width:540px}
th,td{padding:9px 12px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th{background:var(--card2);color:var(--tx3);font-size:.71rem;letter-spacing:.07em;text-transform:uppercase;font-weight:600}
td:first-child,th:first-child{text-align:left;white-space:normal;min-width:180px}
tbody tr:last-child td{border-bottom:0}
tbody tr.en{background:rgba(139,92,246,.11)}
tbody tr.en td:first-child{font-weight:650;color:var(--tx)}
tbody tr.tem td{color:var(--tx3)}
td.num{font-family:var(--fm);font-size:.8rem}
.rozet{display:inline-block;font-size:.67rem;padding:2px 7px;border-radius:99px;font-weight:600;letter-spacing:.03em}
.r-ol{background:rgba(139,92,246,.18);color:#c4b5fd} .r-ml{background:rgba(34,211,238,.15);color:#67e8f9}
.r-te{background:rgba(111,122,150,.18);color:var(--tx3)} .r-do{background:rgba(244,114,182,.15);color:#f9a8d4}
.iyi{color:var(--ok)} .kotu{color:var(--warn)}

.hesap{background:var(--card2);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:20px 0}
.hesap .ayar{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:16px;margin-bottom:18px}
.hesap label{display:block;font-size:.78rem;color:var(--tx2);margin-bottom:7px;font-weight:500}
.hesap label b{color:var(--ac2);font-family:var(--fm);font-size:.85rem}
.hesap input[type=range]{width:100%;accent-color:var(--ac);height:4px}
.hesap .sonuc{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--line);
 border:1px solid var(--line);border-radius:11px;overflow:hidden}
.hesap .sonuc div{background:var(--card);padding:13px 14px}
.hesap .sonuc b{display:block;font-family:var(--fh);font-size:1.26rem;font-weight:650}
.hesap .sonuc span{font-size:.73rem;color:var(--tx3)}
.not{font-size:.78rem;color:var(--tx3);margin-top:12px;font-style:italic}

.adim{counter-reset:a;list-style:none;padding:0}
.adim li{counter-increment:a;position:relative;padding:12px 0 12px 42px;border-bottom:1px solid var(--line)}
.adim li:last-child{border-bottom:0}
.adim li::before{content:counter(a);position:absolute;left:0;top:12px;width:26px;height:26px;border-radius:8px;
 background:rgba(139,92,246,.15);color:#c4b5fd;font-family:var(--fm);font-size:.78rem;display:grid;place-items:center;font-weight:600}
.oneri{list-style:none;padding:0}
.oneri>li{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--ac);border-radius:0 12px 12px 0;
 padding:15px 18px;margin-bottom:12px}
.oneri>li>b{display:block;font-family:var(--fh);font-size:1.03rem;color:var(--tx);margin-bottom:5px;font-weight:600}
.oneri>li p:last-child{margin-bottom:0}
.sinir{list-style:none;padding:0}
.sinir>li{display:flex;gap:12px;padding:13px 0;border-bottom:1px solid var(--line)}
.sinir>li:last-child{border-bottom:0}
.sinir>li>span{flex:0 0 auto;width:24px;height:24px;border-radius:7px;background:rgba(251,191,36,.14);color:var(--warn);
 display:grid;place-items:center;font-size:.8rem;font-weight:700;font-family:var(--fm)}
.sinir>li>div>b{color:var(--tx);font-weight:600}

footer{padding:34px 0 44px;color:var(--tx3);font-size:.84rem}
footer .kap{display:flex;flex-wrap:wrap;gap:14px;justify-content:space-between;align-items:center}

@media(max-width:720px){
 body{font-size:15px}
 .ikili{grid-template-columns:1fr}
 section{padding:34px 0}
 .kapak .kap{padding:36px 20px 32px}
 td:first-child,th:first-child{min-width:150px}
 .kpi{grid-template-columns:1fr 1fr;gap:9px}
 .kpi div{padding:12px 13px}
 /* dar ekranda grafikleri kucultmek yerine yatay kaydirilabilir yap: yazilar okunur kalsin */
 figure{overflow:hidden;overflow-x:auto;padding:14px 14px 10px;-webkit-overflow-scrolling:touch}
 figure svg.grafik[viewBox^="0 0 790"]{min-width:620px}
 figure svg.grafik[viewBox^="0 0 380"]{min-width:355px}
 figcaption{position:sticky;left:0;max-width:calc(100vw - 72px)}
 figcaption::after{content:"⟷ grafiği yana kaydırabilirsiniz";display:block;margin-top:6px;color:var(--ac);opacity:.7;font-size:.74rem}
}
@media print{
 nav{display:none} body{background:#fff;color:#111}
 section{break-inside:avoid;border-color:#ddd} figure,.kart,.tbl,.hesap{break-inside:avoid}
 :root{--bg:#fff;--card:#fff;--card2:#f6f6f9;--tx:#111;--tx2:#333;--tx3:#666;--line:#ddd}
}
"""

JS = """
(function(){
 var ln=[].slice.call(document.querySelectorAll('nav a')), sc=[].slice.call(document.querySelectorAll('section[id]'));
 function akt(){ var y=window.scrollY+140, c=sc[0];
   sc.forEach(function(s){ if(s.offsetTop<=y) c=s; });
   ln.forEach(function(a){ a.classList.toggle('act', a.getAttribute('href')==='#'+c.id); }); }
 window.addEventListener('scroll',akt,{passive:true}); akt();
 var T=window.CLV_TOPLAM, gi=document.getElementById('g-marj'), li=document.getElementById('g-lojistik'),
     ci=document.getElementById('g-cac'), ri=document.getElementById('g-oran');
 function bic(v){ return new Intl.NumberFormat('tr-TR',{maximumFractionDigits:0}).format(Math.round(v)); }
 function hes(){
   var m=+gi.value, l=+li.value, c=+ci.value, r=+ri.value;
   document.getElementById('v-marj').textContent=m+'%';
   document.getElementById('v-lojistik').textContent=l+'%';
   document.getElementById('v-cac').textContent=bic(c)+' GBP';
   document.getElementById('v-oran').textContent=r+'%';
   var gelir=T, brut=gelir*m/100, net=brut-gelir*l/100, butce=net*r/100;
   document.getElementById('s-gelir').textContent=bic(gelir);
   document.getElementById('s-brut').textContent=bic(brut);
   document.getElementById('s-net').textContent=bic(net);
   document.getElementById('s-butce').textContent=bic(butce);
   document.getElementById('s-musteri').textContent=bic(butce/Math.max(c,1));
 }
 [gi,li,ci,ri].forEach(function(e){ e.addEventListener('input',hes); }); hes();
})();
"""

SOZLUK=[("Invoice","Metin","Sipariş / fatura numarası. <code>C</code> ile başlayanlar iptal-iade faturasıdır.","Fatura seviyesinde gruplama anahtarı; sipariş sayısı ve frekans buradan gelir."),
 ("StockCode","Metin","Ürün kodu. 5 haneli sayı + opsiyonel harf. 63 adet standart dışı kod muhasebe/hizmet kalemidir.","Ürün çeşitliliği özelliği; muhasebe kodları temizlikte ayıklanır."),
 ("Description","Metin","Ürün adı. 4.382 satırda boş.","Kullanılmadı; modelde ürün metni yok."),
 ("Quantity","Tam sayı","Satır adedi. Negatif değer iade/iptal demektir.","Sepet büyüklüğü ve iade tespiti."),
 ("InvoiceDate","Tarih-saat","İşlem zamanı, 2009-12-01 → 2011-12-09.","Tüm zaman bazlı pencerelerin, recency ve frekansın temeli."),
 ("Price","Ondalık","Birim fiyat (GBP). Negatif fiyat yalnızca düzeltme kayıtlarında.","Gelir hesabı: <code>Quantity × Price</code>."),
 ("Customer ID","Tam sayı","Müşteri kimliği. 243.007 satırda boş (kimliksiz kasa işlemleri).","Analiz birimi. Boş olanlar müşteriye bağlanamadığı için çıkarıldı."),
 ("Country","Metin","Teslimat ülkesi, 43 ülke. Satırların %92'si Birleşik Krallık.","Coğrafya kırılımı ve <code>uk_mi</code> özelliği."),
 ("<em>satir_geliri</em> (türetildi)","Ondalık","<code>Quantity × Price</code>. İadelerde negatif.","Net gelirin yapı taşı."),
 ("<em>iade_mi</em> (türetildi)","Mantıksal","Fatura <code>C</code> ile başlıyorsa veya adet negatifse doğru.","İade oranı özelliği ve net gelir hesabı."),
 ("<em>net_gelir</em> (türetildi)","Ondalık","Dönem içindeki satışlar eksi iadeler.","Hem özellik hem hedef değişken."),
 ("<em>kanal</em>","—",'<span class="belirsiz">Veri setinde yok.</span> Edinim kanalı alanı bu kaynakta bulunmuyor.',"Vekil olarak edinim çeyreği + ülke grubu kullanıldı; gerçek kanal etiketi üretilmedi.")]

ozl="".join(f"<tr><td>{a}</td><td>{b}</td><td style='text-align:left;white-space:normal'>{c}</td>"
            f"<td style='text-align:left;white-space:normal;color:var(--tx3)'>{d}</td></tr>" for a,b,c,d in SOZLUK)

TEM=[]
for k,v in M["temizlik"].items():
    TEM.append(f"<tr><td>{k[3:] if k[1]=='.' else k}</td><td class='num'>{tl(v['satir'])}</td>"
               f"<td class='num'>{tl(v['musteri'])}</td><td style='text-align:left;white-space:normal;color:var(--tx3)'>{v['not'] or '—'}</td></tr>")
tem="".join(TEM)

def satir(k):
    v=mt[k]; v9=mt99[k]
    kl="en" if k==best else ("tem" if k.startswith("T") else "")
    rz={"olasılıksal":"r-ol","makine öğrenmesi":"r-ml","temel":"r-te","doğrusal":"r-do"}[TIP[k]]
    sp=v["toplam_sapma_%"]
    sprn=f"<span class='{'iyi' if abs(sp)<20 else 'kotu'}'>{sp:+.1f}%</span>".replace(".",",")
    sm=f"{v['Spearman']:.3f}".replace(".",",") if v["Spearman"]==v["Spearman"] else "—"
    return (f"<tr class='{kl}'><td>{AD[k]}<br><span class='rozet {rz}'>{TIP[k]}</span></td>"
            f"<td class='num'>{tl(v['MAE'])}</td><td class='num'>{tl(v['RMSE'])}</td><td class='num'>{tl(v['MedAE'])}</td>"
            f"<td class='num'>{tl(v9['MAE'])}</td><td class='num'>{sm}</td>"
            f"<td class='num'>{pc(100*v['ust10_yakalama'],1)}</td><td class='num'>{sprn}</td></tr>")
mtab="".join(satir(k) for k in order)

def seg_satir(d):
    r=""
    for k,v in d.items():
        sp=v["sapma_%"]
        r+=(f"<tr><td>{k}</td><td class='num'>{tl(v['n'])}</td><td class='num'>{tl(v['aktif_%'],0)}%</td>"
            f"<td class='num'>{tl(v['gercek_ort'])}</td><td class='num'>{tl(v['tahmin_ort'])}</td>"
            f"<td class='num'>{tl(v['MAE'])}</td>"
            f"<td class='num'><span class='{'iyi' if abs(sp)<20 else 'kotu'}'>{sp:+.0f}%</span></td>"
            f"<td class='num'>{tl(v['gelir_payi_%'],1)}%</td></tr>")
    return r
segt=seg_satir(S["segment"]); cert=seg_satir(S["ceyrek"]); dilt=seg_satir(S["dilim"]); ulkt=seg_satir(S["ulke"])
tulk="".join(f"<tr><td>{k}</td><td class='num'>{tl(v['n'])}</td><td class='num'>{tl(v['gercek_ort'])}</td>"
             f"<td class='num'>{tl(v['tahmin_ort'])}</td><td class='num'>{tl(v['MAE'])}</td>"
             f"<td class='num'>{v['sapma_%']:+.0f}%</td></tr>" for k,v in S["top_ulke"].items())

PENC=M["pencereler"]
toplam_tahmin=S["toplam_tahmin"]; toplam_gercek=S["toplam_gercek"]
n_test=S["n_test"]; n_egitim=S["n_egitim"]
sampiyon=S["segment"]["Sampiyon"]; riskli=S["segment"]["Riskli"]; uyku=S["segment"]["Uykuda"]
d5=S["dilim"]["D5 (en yüksek)"]; d1=S["dilim"]["D1 (en düşük)"]
pasif_yuzde=100-S["test_aktif_%"]
oran_mm=S["hedef_ozet"]["mean"]/S["hedef_ozet"]["50%"]
yd_kat=S["ulke"]["Yurt dışı"]["gercek_ort"]/S["ulke"]["Birleşik Krallık"]["gercek_ort"]
yinelenen=M["temizlik"]["0. Ham veri"]["satir"]-M["temizlik"]["1. Yinelenen satirlar cikarildi"]["satir"]

NAV=[("ozet","Özet"),("veri","Veri"),("sozluk","Veri sözlüğü"),("temizlik","Temizlik"),("tanim","CLV tanımı"),
     ("yontem","Yöntem"),("model","Model karşılaştırması"),("kpi","KPI ve grafikler"),("segment","Segment & kanal"),
     ("belirsizlik","Belirsizlik"),("is","İş önerileri"),("sinir","Sınırlamalar"),("ek","Yöntem eki")]
nav="".join(f'<a href="#{i}">{t}</a>' for i,t in NAV)

HTML = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Müşteri Yaşam Boyu Değeri (CLV) Tahmini — Analiz Raporu</title>
<meta name="description" content="Online Retail II veri seti üzerinde 183 günlük müşteri yaşam boyu değeri tahmini: veri temizliği, zaman bazlı doğrulama, BG/NBD + Gamma-Gamma ile makine öğrenmesi karşılaştırması ve pazarlama kararlarına bağlanması.">
<style>{CSS}</style>
</head>
<body>

<header class="kapak">
 <div class="kap">
  <span class="etiket">Müşteri Analitiği · Portfolyo Projesi</span>
  <h1>Müşteri Yaşam Boyu Değeri <em>(CLV) Tahmini</em></h1>
  <p class="ozet">Bir online perakendecinin 25 aylık gerçek işlem kayıtları üzerinde, her müşterinin
   <strong>önümüzdeki 183 günde</strong> getireceği net gelirin tahmini. Zaman bazlı eğitim/test ayrımı,
   olasılıksal müşteri modelleri ile makine öğrenmesinin karşılaştırması ve çıkan tahminlerin
   kampanya bütçesi ile elde tutma kararlarına bağlanması.</p>
  <dl class="kunye">
   <div><dt>Veri dönemi</dt><dd>1 Aralık 2009 – 9 Aralık 2011<small>739 gün · 25 ay</small></dd></div>
   <div><dt>Veri kaynağı</dt><dd><a href="https://archive.ics.uci.edu/dataset/502/online+retail+ii" target="_blank" rel="noopener">Online Retail II — UCI</a><small>CC BY 4.0 · Dr. Daqing Chen</small></dd></div>
   <div><dt>Analiz birimi</dt><dd>{tl(n_test)} müşteri<small>test kohortu · fatura: {tl(M['fatura_say'])}</small></dd></div>
   <div><dt>Tahmin ufku</dt><dd>183 gün (6 ay)<small>hedef dönem: 10.06.2011 – 09.12.2011</small></dd></div>
  </dl>
 </div>
</header>

<nav><div class="kap">{nav}</div></nav>

<section id="ozet">
 <div class="kap">
  <div class="no">01 — YÖNETİCİ ÖZETİ</div>
  <h2>Sonuç: tahmin işe yarıyor, ama gelir garantisi değil</h2>
  <p class="alt">Aşağıdaki her sayı, 2011-06-10 ile 2011-12-09 arasındaki <strong>gerçekten gözlenmiş</strong> gelirle
   karşılaştırılarak ölçüldü. Model bu dönemi hiç görmedi.</p>

  <div class="kpi">
   <div><b>{tl(m1['MAE'])} GBP</b><span>En iyi modelin müşteri başına ortalama hatası (MAE) · {AD[best]}</span></div>
   <div class="c2"><b>{pc(iyilesme,1)}</b><span>En güçlü temel tahmine (son 180 günü taşı) göre MAE iyileşmesi</span></div>
   <div class="c3"><b>{pc(100*m1['ust10_yakalama'],0)}</b><span>Tahmine göre seçilen üst %10 müşterinin yakaladığı gerçek gelir (tavan: {pc(100*m1['ust10_tavan'],0)})</span></div>
   <div class="c4"><b>{m1['toplam_sapma_%']:+.0f}%</b><span>Toplam gelirde sapma: model portföy gelirini olduğundan düşük tahmin ediyor</span></div>
  </div>

  <div class="kart vurgu">
   <h4>Beş cümlede bulgular</h4>
   <ol>
    <li><strong>Gelir aşırı yoğun.</strong> Test döneminde gerçekleşen {tl(toplam_gercek)} GBP gelirin
        {pc(S['ust10_pay'],0)}'ı en değerli %10 müşteriden geldi; {tl(n_test)} müşterinin
        {pc(pasif_yuzde,0)}'ı dönemde hiç alışveriş yapmadı. Bu yüzden iyi bir CLV modeli öncelikle
        <em>kimin geri döneceğini</em> doğru sıralamak zorunda.</li>
    <li><strong>Olasılıksal model seviyeyi, makine öğrenmesi sıralamayı daha iyi tutuyor.</strong>
        BG/NBD + Gamma-Gamma en düşük MAE'yi ({tl(m1['MAE'])} GBP) ve en az toplam sapmayı ({m1['toplam_sapma_%']:+.1f}%) veriyor;
        buna karşılık Ridge ve iki aşamalı modeller sıralama korelasyonunda daha yüksek
        (Spearman {mt['M4. Ridge (log-log)']['Spearman']:.3f} ve {mt['M3. Iki asamali (sinif x Poisson regresyon)']['Spearman']:.3f}'e karşı {m1['Spearman']:.3f}).</li>
    <li><strong>Basit temel tahmin hiç de kötü değil.</strong> "Son 180 günün gelirini olduğu gibi taşı" kuralı
        {tl(t1['MAE'])} GBP MAE veriyor. Tüm modelleme çabası bunun yalnızca {pc(iyilesme,1)} üzerine çıkabildi —
        bu, CLV çalışmalarında alışılmış bir mertebedir ve temel tahmini raporlamadan model başarısı iddia etmek yanıltıcı olur.</li>
    <li><strong>Büyük müşterilerde sistematik eksik tahmin var.</strong> En yüksek değer dilimi D5'te sapma
        {d5['sapma_%']:+.0f}%, "Şampiyon" segmentinde {sampiyon['sapma_%']:+.0f}%. Tahminler bütçe <em>tavanı</em> olarak kullanılırsa
        en kârlı müşterilere az yatırım yapma riski doğar.</li>
    <li><strong>Belirsizlik ihmal edilebilir değil.</strong> Nominal %80'lik tahmin aralığının ampirik kapsaması
        {pc(100*S['kapsama80'],1)}, medyan genişliği {tl(S['aralik_medyan_genislik'])} GBP. Müşteri başına tek bir sayı değil,
        bir aralık raporlanmalı.</li>
   </ol>
  </div>
 </div>
</section>

<section id="veri">
 <div class="kap">
  <div class="no">02 — VERİ KAPSAMI VE KAYNAK</div>
  <h2>Hangi veri, nereden, hangi lisansla</h2>
  <p>Analiz, <a href="https://archive.ics.uci.edu/dataset/502/online+retail+ii" target="_blank" rel="noopener">UCI Machine Learning
   Repository'deki <strong>Online Retail II</strong></a> veri setiyle yapıldı. Birleşik Krallık merkezli, ağırlıklı olarak
   hediyelik eşya toptancılığı yapan gerçek bir online perakendecinin tüm fatura satırlarını içerir.
   Lisans <strong>Creative Commons Attribution 4.0 (CC BY 4.0)</strong>; kaynak gösterilerek kullanılabilir.
   Veri Dr. Daqing Chen (London South Bank University) tarafından derlenmiştir.</p>

  <div class="kpi">
   <div><b>{tl(1067371)}</b><span>Ham fatura satırı (iki sayfa birleştirildi)</span></div>
   <div class="c2"><b>{tl(M['musteri_say'])}</b><span>Kimliği olan tekil müşteri</span></div>
   <div class="c3"><b>{tl(M['fatura_say'])}</b><span>Fatura · bunların {tl(M['iade_fatura_say'])}'u iade/iptal</span></div>
   <div class="c4"><b>{tl(M['urun_say'])}</b><span>Tekil ürün kodu · {M['ulke_say']} ülke</span></div>
  </div>

  <figure>
   {G['zaman']}
   <figcaption><b>Zaman pencereleri.</b> Özellikler yalnızca açık mavi pencerelerden, hedef yalnızca pembe pencerelerden
    hesaplanır. Eğitim hedefi ile test hedefi hiçbir günü paylaşmaz — model, değerlendirildiği dönemi hiç görmez.</figcaption>
  </figure>

  <div class="kart uyari">
   <h4>Veri setinin bu proje için iki açık eksiği</h4>
   <p><strong>1. Edinim kanalı alanı yok.</strong> Veride reklam, arama, e-posta gibi bir kanal etiketi bulunmuyor.
    Uydurulmuş kanal etiketi üretilmedi. Kanal sorusunu yanıtlamak için <em>vekil</em> olarak iki değişken kullanıldı:
    müşterinin <strong>edinim çeyreği</strong> (ilk siparişinin düştüğü çeyrek) ve <strong>ülke grubu</strong>.
    Bunlar kanalın yerine geçmez, yalnızca kohort davranışını gösterir.</p>
   <p><strong>2. Maliyet ve marj verisi yok.</strong> Veri yalnızca satış fiyatını içerir. Brüt kâr ve net katkı bu yüzden
    <em>ölçülmüş değil, senaryo</em> olarak sunulur; ilgili bölümdeki değerler kaydırılabilir varsayımlardır.</p>
  </div>
 </div>
</section>

<section id="sozluk">
 <div class="kap">
  <div class="no">03 — VERİ SÖZLÜĞÜ</div>
  <h2>Alanlar, anlamları ve projedeki rolü</h2>
  <p class="alt">İstenen alanların (müşteri, sipariş, tarih, ürün, miktar, gelir, iade, kanal) veri setindeki karşılıkları.
   Bulunmayan alan "yok" olarak işaretlendi.</p>
  <div class="tbl"><table>
   <thead><tr><th>Alan</th><th style="text-align:left">Tip</th><th style="text-align:left">Tanım</th><th style="text-align:left">Projede kullanımı</th></tr></thead>
   <tbody>{ozl}</tbody>
  </table></div>
 </div>
</section>

<section id="temizlik">
 <div class="kap">
  <div class="no">04 — TEMİZLİK</div>
  <h2>İptal, iade, mükerrer kayıt ve uç değerler</h2>
  <p>Her adım satır ve müşteri sayısına etkisiyle birlikte kayıt altına alındı. Hiçbir adım "veriyi düzeltmek" için
   değer değiştirmedi; yalnızca kapsam dışı kayıtlar ayıklandı ve iadeler netlendi.</p>
  <div class="tbl"><table>
   <thead><tr><th>Adım</th><th>Kalan satır</th><th>Müşteri</th><th style="text-align:left">Etki</th></tr></thead>
   <tbody>{tem}</tbody>
  </table></div>

  <h3>Kararlar ve gerekçeleri</h3>
  <ol class="adim">
   <li><strong>Mükerrer kayıtlar.</strong> Fatura + ürün + adet + fiyat + zaman damgası + müşteri birebir aynı olan
    {tl(yinelenen)} satır sistem kaynaklı tekrar kabul edilip bir kopyası tutuldu.</li>
   <li><strong>Kimliği olmayan satırlar.</strong> 243.007 satır (yaklaşık 1,78 milyon GBP) hiçbir müşteriye bağlanamadığı
    için <em>CLV analizinden</em> çıkarıldı. Bu ciro şirket için gerçektir; yalnızca kişi bazlı modellemeye girmez.
    Raporlanan toplam gelirin şirketin gerçek cirosunun altında kalmasının sebebi budur.</li>
   <li><strong>Muhasebe ve ürün olmayan kodlar.</strong> <code>ADJUST</code>, <code>BANK CHARGES</code>, <code>AMAZONFEE</code>,
    <code>D</code> (indirim), <code>S</code> (numune), <code>M</code> (manuel), <code>B</code>, <code>CRUK</code> (bağış),
    <code>TEST001-3</code> ve hediye çeki kodları çıkarıldı. Posta ve kargo kalemleri
    (<code>POST</code>, <code>DOT</code>, <code>C2</code>) <strong>bilerek tutuldu</strong>: bunlar müşteriden tahsil edilen
    gerçek gelirdir.</li>
   <li><strong>İptal ve iadeler.</strong> Silinmedi. <code>C</code> faturaları ve negatif adetler iade olarak işaretlendi ve
    gerçekleştikleri dönemin gelirinden <em>düşüldü</em>. Böylece hem hedef değişken net gelir oldu, hem de müşteri başına
    <code>iade_orani</code> özelliği elde edildi. İadeleri silmek, satın alma davranışını olduğundan iyi gösterirdi.</li>
   <li><strong>Uç değerler.</strong> Kırpma yapılmadı; netleme zaten dengeliyor. En büyük iki kayıt
    (80.995 adetlik 168.470 GBP'lik sipariş ve 74.215 adetlik 77.184 GBP'lik sipariş) <em>aynı gün iptal edilmiş</em>
    siparişlerdir ve netlendiğinde sıfıra iniyorlar. Kalan uç değerler (örneğin tek başına test dönemi gelirinin
    %4'ünü oluşturan 18102 numaralı toptancı müşteri) gerçek ve tekrar eden siparişlerdir; onları atmak portföyün
    en önemli parçasını saklamak olurdu. Bunun yerine metrikler hem tam veri hem <strong>%99 kırpılmış</strong> veri
    üzerinde ayrı ayrı raporlandı.</li>
   <li><strong>Negatif fiyat.</strong> Yalnızca <code>A</code> ile başlayan 6 kötü-borç düzeltme kaydında görüldü; çıkarıldı.
    Fiyatı 0 olan satırlar (promosyon/hediye) bırakıldı, geliri sıfır olduğu için sonucu etkilemiyor.</li>
  </ol>
 </div>
</section>

<section id="tanim">
 <div class="kap">
  <div class="no">05 — CLV TANIMI</div>
  <h2>Hangi dönem, hangi gelir tanımı</h2>
  <div class="kart vurgu">
   <h4>Bu raporda CLV</h4>
   <p style="font-size:1.05rem;color:var(--tx)"><strong>Bir müşterinin, özellik penceresinin bittiği günden itibaren
    gelecek 183 gün (6 ay) içinde getireceği, iadeler düşülmüş net satış geliri (GBP).</strong></p>
   <p>Bu bir <em>sonlu ufuklu</em> CLV tanımıdır: "sonsuz yaşam boyu" değil, 6 aylık öngörü. Seçim nedeni, veri döneminin
    739 gün olması; sonsuz ufuklu bir tahminin doğrulanabileceği bir gelecek dönem veride yok. Doğrulanamayan bir
    sayı raporlamak yerine, doğrulanabilir bir ufuk seçildi. İskonto oranı uygulanmadı: 6 ay içinde paranın zaman
    değeri etkisi, modelin hata payının yanında ihmal edilebilir.</p>
  </div>

  <h3>Gelir, brüt kâr ve net katkı aynı şey değil</h3>
  <div class="ucul">
   <div class="kart"><h4>1 · Net gelir <span class="rozet r-ol">ölçüldü</span></h4>
    <p>Satış tutarı eksi iadeler. Veriden doğrudan hesaplanır. <strong>Modelin tahmin ettiği budur.</strong>
     Test döneminde gerçekleşen: {tl(toplam_gercek)} GBP.</p></div>
   <div class="kart"><h4>2 · Brüt kâr <span class="rozet r-te">senaryo</span></h4>
    <p>Net gelir × brüt marj. Veri setinde ürün maliyeti <em>yok</em>, bu yüzden marj bir varsayımdır.
     Hediyelik eşya toptancılığında %30–40 bandı tipiktir; raporda öntanımlı %35 kullanıldı.</p></div>
   <div class="kart"><h4>3 · Net katkı <span class="rozet r-te">senaryo</span></h4>
    <p>Brüt kâr eksi müşteriye atfedilebilir değişken maliyetler (sipariş toplama, kargo, iade işleme, ödeme komisyonu).
     Pazarlama bütçesi <em>bu</em> rakamdan ayrılmalı, gelirden değil.</p></div>
  </div>
  <p class="not">İade etkisi iki kez sayılmaz: iade tutarı gelirden zaten düşüldüğü için, net katkıdaki yük yalnızca
   iadenin <em>operasyonel</em> maliyetini temsil eder.</p>
 </div>
</section>

<section id="yontem">
 <div class="kap">
  <div class="no">06 — YÖNTEM</div>
  <h2>Zaman bazlı ayrım ve sızıntının önlenmesi</h2>
  <p>CLV tahmininde en sık yapılan hata, müşterileri rastgele eğitim/test olarak bölmektir. O zaman model
   "geleceği" aynı takvim döneminden öğrenir ve gerçekte ulaşılamayacak bir başarı raporlanır.
   Burada ayrım <strong>takvim zamanına</strong> göre yapıldı.</p>

  <div class="tbl"><table style="min-width:460px">
   <thead><tr><th>Küme</th><th style="text-align:left">Özellik penceresi (X)</th><th style="text-align:left">Hedef penceresi (y)</th><th>Müşteri</th><th>Hedefte aktif</th></tr></thead>
   <tbody>
    <tr><td>Eğitim</td><td style="text-align:left">{PENC['egitim_ozellik'][0]} → {PENC['egitim_ozellik'][1]} ({PENC['egitim_ozellik'][2]} gün)</td>
        <td style="text-align:left">{PENC['egitim_hedef'][0]} → {PENC['egitim_hedef'][1]} ({PENC['egitim_hedef'][2]} gün)</td>
        <td class="num">{tl(n_egitim)}</td><td class="num">{pc(S['egitim_aktif_%'],1)}</td></tr>
    <tr class="en"><td>Test (raporlanan)</td><td style="text-align:left">{PENC['test_ozellik'][0]} → {PENC['test_ozellik'][1]} ({PENC['test_ozellik'][2]} gün)</td>
        <td style="text-align:left">{PENC['test_hedef'][0]} → {PENC['test_hedef'][1]} ({PENC['test_hedef'][2]} gün)</td>
        <td class="num">{tl(n_test)}</td><td class="num">{pc(S['test_aktif_%'],1)}</td></tr>
   </tbody>
  </table></div>

  <h3>Sızıntıyı önleyen dört kural</h3>
  <ul>
   <li><strong>Her özellik yalnızca özellik penceresinden hesaplanır.</strong> Hedef penceresindeki hiçbir sipariş,
    iade veya tutar özelliğe girmez — tek bir gün bile taşmaz.</li>
   <li><strong>Pencere uzunlukları sabit.</strong> Her iki kümede özellik penceresi 365 gün, hedef penceresi 183 gün.
    Farklı uzunlukta pencereler, eğitim ile test arasında karşılaştırılamaz özellikler üretirdi.</li>
   <li><strong>Hedef pencereleri çakışmaz.</strong> Eğitim hedefi {PENC['egitim_hedef'][1]}'de biter, test hedefi
    {PENC['test_hedef'][0]}'da başlar.</li>
   <li><strong>Kohort tanımı ileriye bakmaz.</strong> Bir müşteri kümeye, yalnızca <em>özellik penceresinde</em>
    en az bir satın alma yaptıysa girer. "Hedef dönemde alışveriş yapanlar" üzerinden seçim yapmak
    en ciddi sızıntı biçimidir; aktif olmayan {pc(pasif_yuzde,0)} müşteri kümede tutuldu ve hedefi 0 kabul edildi.</li>
  </ul>

  <h3>Üretilen 24 özellik</h3>
  <p>Hepsi özellik penceresinden türetilir: <code>siparis_say</code>, <code>frekans</code> (tekrar alış sayısı),
   <code>recency_gun</code>, <code>T_gun</code> (müşteri yaşı), <code>t_x_gun</code> (ilk–son alış aralığı),
   <code>brut_gelir</code>, <code>net_gelir</code>, <code>ort_sepet</code>, <code>med_sepet</code>,
   <code>tekrar_ort_deger</code>, <code>ort_adet</code>, <code>ort_urun_ces</code>, <code>aktif_ay</code>,
   <code>iade_tutar</code>, <code>iade_orani</code>, <code>gelir_son90g</code>, <code>gelir_son180g</code>,
   <code>siparis_son90g</code>, <code>siparis_son180g</code>, <code>ivme_90_90</code> (son 90 günün önceki 90 güne oranı),
   <code>ort_aralik_gun</code>, <code>std_aralik_gun</code>, <code>gunluk_gelir</code>, <code>uk_mi</code>.</p>

  <h3>Hata metrikleri ve MAPE'nin neden kullanılmadığı</h3>
  <p>Test kohortundaki müşterilerin <strong>{pc(pasif_yuzde,1)}'ı</strong> hedef dönemde hiç alışveriş yapmadı;
   yani gerçek değerleri tam olarak 0. MAPE ve benzeri yüzdesel metrikler bu noktalarda tanımsızdır
   (sıfıra bölme) ve sıfıra yakın değerlerde patlar. Bu yüzden şu metrikler kullanıldı:
   <strong>MAE</strong> (ana karar metriği, GBP cinsinden yorumlanabilir), <strong>RMSE</strong> (uç değerlere duyarlı),
   <strong>MedAE</strong> (tipik müşteri hatası), aktif ve pasif müşteriler için ayrı MAE,
   <strong>Spearman korelasyonu</strong> (sıralama kalitesi) ve <strong>üst %10 yakalama oranı</strong>
   (bütçe kararı için en doğrudan ölçü). Ek olarak toplam gelir sapması, portföy seviyesinde yanlılığı gösterir.</p>
 </div>
</section>

<section id="model">
 <div class="kap">
  <div class="no">07 — MODEL KARŞILAŞTIRMASI</div>
  <h2>Üç temel tahmin, beş model, tek test dönemi</h2>
  <p class="alt">Tüm satırlar aynı {tl(n_test)} müşteri ve aynı hedef dönem ({PENC['test_hedef'][0]} → 2011-12-09) üzerinde ölçüldü.</p>

  <figure>{G['mae']}
   <figcaption><b>Ortalama absolut hata.</b> Gri çubuklar modellemeden önce aşılması gereken eşiği gösterir.
    Bir CLV çalışmasında temel tahmini raporlamamak, başarıyı olduğundan büyük göstermenin en kolay yoludur.</figcaption>
  </figure>

  <div class="tbl"><table>
   <thead><tr><th>Model</th><th>MAE (GBP)</th><th>RMSE</th><th>MedAE</th><th>MAE %99 kırpılmış</th><th>Spearman</th><th>Üst %10 yakalama</th><th>Toplam sapma</th></tr></thead>
   <tbody>{mtab}</tbody>
  </table></div>

  <h3>Modeller ne yapıyor</h3>
  <ul>
   <li><strong>Temel 1 — son 180 günü taşı.</strong> Müşterinin son 180 günde bıraktığı net geliri aynen gelecek
    döneme kopyalar. Parametresiz, açıklanması bir cümle. Aşılması gereken gerçek eşik budur.</li>
   <li><strong>Temel 2 — günlük ortalama × 183.</strong> Tüm geçmişi düzleştirir; eski ve pasifleşmiş müşterileri
    fazla tahmin eder ({mt['T2. Gunluk ortalama x 183']['toplam_sapma_%']:+.0f}% toplam sapma), bu yüzden en kötü MAE'lerden biri.</li>
   <li><strong>Temel 3 — herkese eğitim ortalaması.</strong> Hiçbir müşteri bilgisi kullanmaz; metriklerin
    ölçek referansı. Sıralama bilgisi sıfır olduğu için üst %10 yakalaması tam da rastgele seviyede
    ({pc(100*mt['T3. Kisi basi global ortalama']['ust10_yakalama'],0)}).</li>
   <li><strong>BG/NBD + Gamma-Gamma.</strong> İki ayrı olasılıksal model: BG/NBD müşterinin kaç kez daha alışveriş
    yapacağını ve hâlâ "canlı" olma olasılığını, Gamma-Gamma ise sipariş başına ortalama tutarını modelliyor.
    CLV = beklenen işlem sayısı × beklenen sepet. Hedef değişkeni hiç görmez; yalnızca özellik penceresindeki
    frekans/recency/tutar üçlüsünden uyarlanır. Kestirilen parametreler:
    <code>r={S['par_bgnbd']['r']:.3f}</code>, <code>α={S['par_bgnbd']['alpha']:.2f}</code>,
    <code>a={S['par_bgnbd']['a']:.3f}</code>, <code>b={S['par_bgnbd']['b']:.3f}</code>;
    Gamma-Gamma <code>p={S['par_gg']['p']:.2f}</code>, <code>q={S['par_gg']['q']:.2f}</code>,
    <code>γ={S['par_gg']['gamma']:.0f}</code>.</li>
   <li><strong>Gradyan artırma (Poisson).</strong> 24 özellik üzerinde ağaç tabanlı regresyon; Poisson sapma kaybı
    sıfır yığılmış ve sağa çarpık hedefe uygundur, tahminleri negatif olamaz.</li>
   <li><strong>İki aşamalı model.</strong> Önce "bu müşteri dönecek mi?" sınıflandırıcısı, sonra yalnızca dönen
    müşteriler üzerinde eğitilen harcama regresyonu; ikisinin çarpımı. Sıralamada en iyilerden biri
    (Spearman {mt['M3. Iki asamali (sinif x Poisson regresyon)']['Spearman']:.3f}), fakat seviyede
    {mt['M3. Iki asamali (sinif x Poisson regresyon)']['toplam_sapma_%']:+.0f}% sapıyor.</li>
   <li><strong>Gradyan artırma (log hedef) ve Ridge.</strong> Logaritmik hedefte kare hata ile optimize edilen modeller
    geometrik ortalamayı hedefler; sağa çok çarpık bir dağılımda bu, toplamı ciddi biçimde eksik tahmin eder
    ({mt['M2. Gradyan artirma (log hedef)']['toplam_sapma_%']:+.0f}% ve {mt['M4. Ridge (log-log)']['toplam_sapma_%']:+.0f}%).
    Medyan hatada iyi, portföy toplamında kullanılamaz. Bu, log dönüşümünün bedava olmadığının somut örneği.</li>
  </ul>

  <div class="kart uyari">
   <h4>Tek bir "en iyi model" yok — karara göre model seçilmeli</h4>
   <p><strong>Bütçe büyüklüğü hesaplanacaksa</strong> (toplam ne kadar gelir bekliyoruz?) BG/NBD + Gamma-Gamma:
    en düşük MAE ve en az toplam sapma. <strong>Kimi hedefleyeceğiz sorusunda</strong> (sıralama) iki aşamalı model
    veya Ridge daha iyi ayırıyor. Pratikte ikisi birlikte kullanılır: sıralama için biri, tutar için diğeri.</p>
  </div>
 </div>
</section>

<section id="kpi">
 <div class="kap">
  <div class="no">08 — KPI VE GRAFİKLER</div>
  <h2>Portföyün şekli ve modelin davranışı</h2>

  <div class="kpi">
   <div><b>{tl(toplam_gercek)}</b><span>Test döneminde gerçekleşen net gelir (GBP)</span></div>
   <div class="c2"><b>{tl(toplam_tahmin)}</b><span>Modelin öngördüğü toplam (GBP) · {m1['toplam_sapma_%']:+.1f}% sapma</span></div>
   <div class="c3"><b>{tl(S['hedef_ozet']['50%'])}</b><span>Medyan müşterinin gerçek 6 aylık geliri (GBP)</span></div>
   <div class="c4"><b>{tl(S['hedef_ozet']['mean'])}</b><span>Ortalama müşteri geliri (GBP) — medyanın {oran_mm:.1f} katı</span></div>
  </div>

  <div class="ikili">
   <figure>{G['dagilim']}
    <figcaption><b>Hedef dağılımı.</b> Sıfırda büyük bir yığılma ve sağa çok uzun bir kuyruk.
     Ortalamanın medyanın {oran_mm:.1f} katı olması, "ortalama müşteri"
     diye konuşmanın bu veride yanıltıcı olduğunu gösteriyor.</figcaption></figure>
   <figure>{G['lorenz']}
    <figcaption><b>Gelir konsantrasyonu.</b> En değerli %10 müşteri gelirin {pc(S['ust10_pay'],0)}'ını,
     %20'si yaklaşık dörtte üçünü getiriyor. CLV modelinin asıl işi bu üst dilimi doğru seçmek.</figcaption></figure>
  </div>

  <figure>{G['kalib']}
   <figcaption><b>Kalibrasyon.</b> Müşteriler tahmine göre on desile ayrıldı; her desilde tahmin ortalaması ile
    gerçekleşen ortalama karşılaştırıldı. İlk dokuz desilde uyum yakın; sapma neredeyse tamamen en üst desilde
    (D10) ve eksik tahmin yönünde toplanıyor.</figcaption></figure>

  <div class="ikili">
   <figure>{G['lift']}
    <figcaption><b>Kümülatif yakalama.</b> Müşteriler tahmine göre sıralandığında, ilk %10 gerçek gelirin
     {pc(100*m1['ust10_yakalama'],0)}'ını yakalıyor. Kusursuz sıralamanın tavanı {pc(100*m1['ust10_tavan'],0)};
     yani modelin sıralaması mümkün olanın {pc(100*m1['ust10_yakalama']/m1['ust10_tavan'],0)}'ına ulaşıyor.</figcaption></figure>
   <figure>{G['hata']}
    <figcaption><b>Hata dağılımı.</b> Medyan hata {tl(m1['MedAE'])} GBP, dağılım sıfır etrafında yoğun.
     Ancak eksik tahmin tarafındaki kuyruk daha uzun: büyük müşterilerde hata büyük ve tek yönlü.</figcaption></figure>
  </div>

  <div class="ikili">
   <figure>{G['onem']}
    <figcaption><b>Özellik önemi.</b> Permütasyon yöntemiyle, gradyan artırma modelinin R² kaybı.
     Parasal büyüklük (net gelir, medyan sepet) ve yakınlık/düzen (son alıştan bu yana geçen süre,
     sipariş aralığının standart sapması) birlikte baskın.</figcaption></figure>
   <figure>{G['saclim']}
    <figcaption><b>Tahmin – gerçek.</b> 900 müşterilik rastgele örnek, her iki eksen logaritmik.
     Noktaların kesikli çizgi etrafındaki yayılımı, tek bir müşteri için hatanın büyüklük mertebesine
     varabildiğini gösteriyor. Model portföy ve dilim seviyesinde güvenilir, birey seviyesinde kaba.</figcaption></figure>
  </div>
 </div>
</section>

<section id="segment">
 <div class="kap">
  <div class="no">09 — SEGMENT VE EDİNİM KIRILIMI</div>
  <h2>Model nerede iyi, nerede yanılıyor</h2>

  <h3>RFM tabanlı segmentler</h3>
  <p class="alt">Segmentler yalnızca özellik penceresindeki sipariş sayısı ve son alış tarihinden tanımlandı
   (Şampiyon: en az 5 sipariş ve son 60 gün içinde alış; Sadık: en az 3 sipariş, son 120 gün; Riskli: en az 3 sipariş ama 120 günden
   eski; Yeni/gelişen: en çok 2 sipariş, son 90 gün; Uykuda: kalanlar).</p>
  <figure>{G['segment']}
   <figcaption><b>Segment bazında gerçek ve tahmin.</b> Gelirin {pc(sampiyon['gelir_payi_%'],0)}'ı tek bir segmentten
    (Şampiyon, n={tl(sampiyon['n'])}) geliyor ve model bu segmentte {sampiyon['sapma_%']:+.0f}% eksik tahmin ediyor.</figcaption></figure>
  <div class="tbl"><table>
   <thead><tr><th>Segment</th><th>Müşteri</th><th>Hedefte aktif</th><th>Gerçek ort. (GBP)</th><th>Tahmin ort.</th><th>MAE</th><th>Sapma</th><th>Gelir payı</th></tr></thead>
   <tbody>{segt}</tbody>
  </table></div>
  <p><strong>Okunuşu:</strong> "Riskli" segment en zoru — {riskli['sapma_%']:+.0f}% sapma ile en yüksek göreli hata orada.
   Bu segment 3 veya daha fazla sipariş vermiş ama 120 günden fazla sessiz kalmış müşterilerden oluşuyor; geri dönüp
   dönmeyecekleri veriden kestirilemiyor. Oysa {pc(riskli['aktif_%'],0)}'ı aslında geri döndü. Tam da bu belirsizlik,
   elde tutma kampanyasının en yüksek getiriyi vaat ettiği yer.</p>

  <h3>Değer dilimleri</h3>
  <div class="tbl"><table>
   <thead><tr><th>Dilim (geçmiş net gelire göre)</th><th>Müşteri</th><th>Hedefte aktif</th><th>Gerçek ort. (GBP)</th><th>Tahmin ort.</th><th>MAE</th><th>Sapma</th><th>Gelir payı</th></tr></thead>
   <tbody>{dilt}</tbody>
  </table></div>
  <p>Sapma işaretinin dilimler arasında döndüğüne dikkat: en alt dilimde model <strong>fazla</strong>
   ({d1['sapma_%']:+.0f}%), en üst dilimde <strong>eksik</strong> ({d5['sapma_%']:+.0f}%) tahmin ediyor.
   Bu, ortalamaya regresyonun klasik imzasıdır ve bütçe tahsisinde doğrudan sonucu var: tahminler ham tavan olarak
   kullanılırsa küçük müşterilere fazla, büyüklere az harcanır.</p>

  <h3>Edinim kohortu — kanal vekili</h3>
  <div class="kart uyari">
   <p><strong>Burada "kanal" veri setinde yok.</strong> Aşağıdaki kırılım müşterinin <em>ilk siparişinin düştüğü çeyreği</em>
    kullanır. Bir edinim kanalı değildir; aynı dönemde kazanılmış müşterilerin birlikte davranmasını gösterir.
    Gerçek kanal analizi için veriye <code>kanal</code>, <code>kampanya</code> ve <code>edinim maliyeti</code>
    alanlarının eklenmesi gerekir.</p>
  </div>
  <figure>{G['ceyrek']}
   <figcaption><b>Edinim çeyreğine göre gerçek ve tahmin.</b> Eski kohortlar (2010Q2–Q3) hem daha değerli hem eksik
    tahmin ediliyor; yeni kohortlar (2011Q1–Q2) fazla tahmin ediliyor.</figcaption></figure>
  <div class="tbl"><table>
   <thead><tr><th>Edinim çeyreği</th><th>Müşteri</th><th>Hedefte aktif</th><th>Gerçek ort. (GBP)</th><th>Tahmin ort.</th><th>MAE</th><th>Sapma</th><th>Gelir payı</th></tr></thead>
   <tbody>{cert}</tbody>
  </table></div>
  <p>Örüntü net ve uyarıcı: <strong>yeni müşteriler için model iyimser, olgun müşteriler için kötümser.</strong>
   Yeni kohortlarda kısa gözlem süresi (düşük <code>T_gun</code>) modelin yüksek bir satın alma hızı varsayması
   sonucunu doğuruyor. Yeni müşteri edinimine yapılacak yatırım bu tahminlere dayandırılırsa, geri dönüş
   olduğundan iyi görünür.</p>

  <h3>Coğrafya</h3>
  <div class="tbl"><table>
   <thead><tr><th>Grup</th><th>Müşteri</th><th>Hedefte aktif</th><th>Gerçek ort. (GBP)</th><th>Tahmin ort.</th><th>MAE</th><th>Sapma</th><th>Gelir payı</th></tr></thead>
   <tbody>{ulkt}</tbody>
  </table></div>
  <div class="tbl"><table style="min-width:420px">
   <thead><tr><th>Yurt dışı — ilk 8 ülke</th><th>Müşteri</th><th>Gerçek ort.</th><th>Tahmin ort.</th><th>MAE</th><th>Sapma</th></tr></thead>
   <tbody>{tulk}</tbody>
  </table></div>
  <p>Yurt dışı müşteriler sayıca az (n={tl(S['ulke']['Yurt dışı']['n'])}) ama müşteri başına
   {yd_kat:.1f} kat değerli; model bu grupta
   {S['ulke']['Yurt dışı']['sapma_%']:+.0f}% eksik tahmin ediyor. Bu kırılımda ülke başına müşteri sayısı tek haneli
   seviyelere düştüğü için, tek tek ülke rakamları yönlendirici olarak değil, gösterge olarak okunmalı.</p>
 </div>
</section>

<section id="belirsizlik">
 <div class="kap">
  <div class="no">10 — BELİRSİZLİK</div>
  <h2>Tek sayı değil, aralık</h2>
  <p>Her müşteri için kuantil gradyan artırma ile alt (%10) ve üst (%90) tahminler üretildi.
   Nominal %80'lik bu aralığın <strong>ampirik kapsaması {pc(100*S['kapsama80'],1)}</strong>;
   nominal %90'lık aralık (p5–p95) ise {pc(100*S['kapsama90'],1)} kapsıyor.
   İkisi de nominal değerin altında: aralıklar <em>olması gerekenden dar</em>.</p>

  <div class="kpi">
   <div><b>{pc(100*S['kapsama80'],1)}</b><span>Nominal %80 aralığın ampirik kapsaması</span></div>
   <div class="c2"><b>{pc(100*S['kapsama90'],1)}</b><span>Nominal %90 aralığın ampirik kapsaması</span></div>
   <div class="c3"><b>{tl(S['aralik_medyan_genislik'])} GBP</b><span>%80 aralığının medyan genişliği</span></div>
   <div class="c4"><b>{tl(m1['MAE_aktif'])} / {tl(m1['MAE_pasif'])}</b><span>Aktif ve pasif müşterilerde MAE (GBP)</span></div>
  </div>

  <p>Belirsizliğin iki ayrı kaynağı var ve karıştırılmamalı:</p>
  <ul>
   <li><strong>Dönecek mi? (ikili belirsizlik)</strong> Pasif müşterilerde MAE {tl(m1['MAE_pasif'])} GBP — model
    geri dönmeyecek müşterilere sıfırdan büyük bir beklenti atfediyor. BG/NBD bu kısmı "canlı olma olasılığı"
    olarak açıkça verir ve segment seviyesinde iyi kalibredir, tek müşteride değil.</li>
   <li><strong>Ne kadar harcayacak? (tutar belirsizliği)</strong> Aktif müşterilerde MAE {tl(m1['MAE_aktif'])} GBP.
    Sepet büyüklüğündeki değişkenlik, hele toptancı müşterilerde, tek bir siparişle tahmini ikiye katlayabilir.</li>
  </ul>
  <p>Bu iki kaynağın birleştiği yer en değerli müşteriler: orada alt sınır (p10) sıfıra iniyor.
   Sebebi veri: eğitim döneminde benzer profildeki müşterilerin yaklaşık onda biri sonraki dönemde hiç alışveriş
   yapmadı, dolayısıyla %10'luk kuantil gerçekten sıfırdır. Yani "bu müşteri kesin 50.000 GBP getirir" denemez;
   doğru ifade, <em>beklenen değerin</em> yüksek olduğu ama tek bir müşterinin tamamen susma ihtimalinin
   ihmal edilemez olduğudur. Elde tutma yatırımının gerekçesi de tam olarak budur.</p>
  <div class="kart">
   <h4>Pratik sonuç</h4>
   <p>Müşteri bazında rakam <strong>nokta tahmin olarak değil, dilim olarak</strong> kullanılmalı: "bu müşteri
    6 ayda 1.240 GBP getirecek" yerine "üst %10 dilimde, beklenen aralık 600–2.400 GBP". Kalibrasyon grafiği
    ilk dokuz desilde uyumun iyi olduğunu gösteriyor; karar kuralları dilim seviyesinde kurulduğunda model güvenilir.</p>
  </div>
 </div>
</section>

<section id="is">
 <div class="kap">
  <div class="no">11 — İŞ ÖNERİLERİ</div>
  <h2>Tahminden karara: bütçe ve elde tutma</h2>

  <h3>Bütçe tavanı neyden hesaplanır</h3>
  <p>Pazarlama bütçesi tahmin edilen <em>gelirden</em> değil, <strong>net katkıdan</strong> ayrılır.
   Aşağıdaki hesap, modelin öngördüğü toplam {tl(toplam_tahmin)} GBP geliri üç adımda indirger.
   Marj ve yük oranları veri setinde bulunmadığı için <strong>varsayımdır</strong>; kaydırarak kendi
   rakamlarınızı deneyebilirsiniz.</p>

  <div class="hesap">
   <div class="ayar">
    <div><label>Brüt marj: <b id="v-marj">35%</b></label><input type="range" id="g-marj" min="10" max="70" value="35" step="1"></div>
    <div><label>Değişken yük (kargo, iade işleme, komisyon): <b id="v-lojistik">6%</b></label><input type="range" id="g-lojistik" min="0" max="25" value="6" step="1"></div>
    <div><label>Müşteri edinim/aktifleştirme maliyeti: <b id="v-cac">25 GBP</b></label><input type="range" id="g-cac" min="5" max="150" value="25" step="5"></div>
    <div><label>Net katkının pazarlamaya ayrılan payı: <b id="v-oran">30%</b></label><input type="range" id="g-oran" min="5" max="60" value="30" step="1"></div>
   </div>
   <div class="sonuc">
    <div><b id="s-gelir">—</b><span>Öngörülen net gelir (GBP)</span></div>
    <div><b id="s-brut">—</b><span>Brüt kâr (senaryo)</span></div>
    <div><b id="s-net">—</b><span>Net katkı (senaryo)</span></div>
    <div><b id="s-butce">—</b><span>Pazarlama bütçesi tavanı</span></div>
    <div><b id="s-musteri">—</b><span>Karşılanabilir müşteri sayısı</span></div>
   </div>
   <p class="not">Bu hesap bir gelir taahhüdü değil; model çıktısının bütçe kararına nasıl bağlandığını gösteren
    bir senaryo aracıdır. Modelin toplamı {m1['toplam_sapma_%']:+.1f}% saptırdığı için, tavan hesabında
    bu yanlılığın payı ayrıca düşünülmelidir.</p>
  </div>

  <h3>Segment bazında ne yapmalı</h3>
  <ol class="oneri">
   <li><b>Şampiyonlar — gelirin {pc(sampiyon['gelir_payi_%'],0)}'ı, {tl(sampiyon['n'])} müşteri</b>
    <p>Burada amaç kazanmak değil, <strong>kaybetmemek</strong>. Müşteri başına ortalama {tl(sampiyon['gercek_ort'])} GBP'lik
     6 aylık gelir söz konusu; tek bir şampiyonun kaybı, yüzlerce küçük müşterinin kazancına bedel.
     Önerilen: kişiye atanmış hesap yönetimi, stok önceliği, kademeli hacim indirimi.
     Modelin bu segmentte {sampiyon['sapma_%']:+.0f}% eksik tahmin ettiği hatırlanmalı — tahmin, harcama tavanı değil
     <em>alt sınır</em> olarak okunmalı.</p></li>
   <li><b>Riskli — {tl(riskli['n'])} müşteri, en yüksek göreli hata</b>
    <p>Düzenli alışveriş yapmışken 120 günden uzun süre sessiz kalanlar. Gerçekte {pc(riskli['aktif_%'],0)}'ı geri döndü,
     yani segment yarı yarıya. Geri kazanım kampanyasının asıl adresi bu: belirsizliğin yüksek olduğu yerde
     müdahalenin marjinal etkisi en büyük. Önerilen: A/B testli kademeli teklif — önce tekliften ucuz temas
     (hatırlatma, yeni ürün bildirimi), yanıt vermeyene maliyetli teklif.</p></li>
   <li><b>Uykuda — {tl(uyku['n'])} müşteri, gelirin yalnızca {pc(uyku['gelir_payi_%'],0)}'ı</b>
    <p>Kohortun en kalabalık grubu ama getirisi düşük ve dönüş oranı {pc(uyku['aktif_%'],0)}.
     Burada doğru karar genellikle <strong>harcamamak</strong>: kitlesel indirim yerine düşük maliyetli otomatik
     temas yeter. Tahmin modelinin en net iş değeri, bu {tl(uyku['n'])} kişi üzerinde boşa gidecek bütçeyi önlemesi.</p></li>
   <li><b>Yeni / gelişen — model burada iyimser</b>
    <p>Edinim kohortu analizi 2011Q1–Q2 müşterilerinde {S['ceyrek']['2011Q1']['sapma_%']:+.0f}% ve
     {S['ceyrek']['2011Q2']['sapma_%']:+.0f}% <em>fazla</em> tahmin gösteriyor. Yeni müşterilerin CLV'si üzerine
     kurulan edinim bütçesi bu yüzden aşağı yönlü düzeltilmeli; ikinci siparişin gerçekleşmesi beklenmeden
     yüksek CLV varsayımıyla harcama yapılmamalı.</p></li>
   <li><b>Yurt dışı — az sayıda, yüksek değerli</b>
    <p>Müşteri başına {yd_kat:.1f} kat gelir,
     {S['ulke']['Yurt dışı']['sapma_%']:+.0f}% eksik tahmin. Lojistik ve iade maliyetleri burada farklı olduğundan
     net katkı hesabı ülke bazında ayrı yapılmalı; gelir sıralaması tek başına yanıltıcı.</p></li>
  </ol>

  <div class="kart vurgu">
   <h4>Modeli karar kuralına çevirmenin üç kuralı</h4>
   <ul>
    <li><strong>Dilim kullan, nokta kullanma.</strong> Müşterileri tahmin desillerine ayır, bütçeyi desile ata.
     Kalibrasyon ilk dokuz desilde güvenilir, bireysel tahmin değil.</li>
    <li><strong>Teklif maliyetini net katkıyla karşılaştır.</strong> Bir müşteriye yapılacak harcamanın üst sınırı,
     o desilin <em>tahmin edilen net katkısının</em> bir yüzdesi olmalı; gelirinin değil.</li>
    <li><strong>Kampanyayı testle doğrula.</strong> CLV tahmini kimi hedefleyeceğini söyler, kampanyanın işe yarayıp
     yaramadığını söylemez. Artımlı etki yalnızca kontrol gruplu testle ölçülür.</li>
   </ul>
  </div>
 </div>
</section>

<section id="sinir">
 <div class="kap">
  <div class="no">12 — SINIRLAMALAR</div>
  <h2>Bu rapordaki sayıların sınırları</h2>
  <ul class="sinir">
   <li><span>1</span><div><b>Tahminler gelir garantisi değildir.</b> Rapordaki her rakam, geçmiş davranışın belirli bir
    dönemde tekrar etmesi koşuluna bağlı bir beklenen değerdir. Müşteri başına ortalama {tl(m1['MAE'])} GBP sapma
    söz konusu; tek bir müşteri için tahmin, gerçeğin birkaç katı veya kesri olabilir.</div></li>
   <li><span>2</span><div><b>Veri dönemi 2009–2011 ile sınırlı ve o dönemin koşullarını taşıyor.</b> Küresel finansal krizin
    ardından gelen yıllar, hediyelik eşya toptancılığına özgü güçlü bir yıl sonu mevsimselliği ve o günün fiyat
    seviyeleri sonuçlara gömülüdür. Test dönemi (Haziran–Aralık 2011) Noel sezonunu kapsar, eğitim hedefi
    (Aralık 2010–Haziran 2011) ise sezonun sonundan başlar. Bu asimetri, modelin test döneminde eksik tahmin
    etmesinin nedenlerinden biridir ve model başka bir takvim dilimine olduğu gibi taşınamaz.</div></li>
   <li><span>3</span><div><b>Ufuk 183 gündür, "yaşam boyu" değil.</b> Daha uzun ufuklu tahminler bu veriyle
    <em>doğrulanamaz</em>. Sonsuz ufuklu bir CLV rakamı üretmek teknik olarak mümkün ama bu raporda bilerek
    yapılmadı: ölçülemeyen bir çıktı raporlanmaz.</div></li>
   <li><span>4</span><div><b>Brüt kâr ve net katkı ölçülmedi.</b> Veride ürün maliyeti, kargo maliyeti ve edinim maliyeti
    yok. İlgili bölümdeki tüm kâr rakamları, oranları açıkça gösterilen senaryolardır. Gerçek marjlarla
    yeniden hesaplanmaları gerekir.</div></li>
   <li><span>5</span><div><b>Edinim kanalı analizi vekil üzerinden yapıldı.</b> Veri setinde kanal alanı bulunmadığından
    edinim çeyreği ve ülke grubu kullanıldı. Kanal bazlı bütçe kararları bu kırılıma dayandırılamaz.</div></li>
   <li><span>6</span><div><b>Kimliksiz işlemler kapsam dışında.</b> Ham verinin yaklaşık %23'ü bir müşteriye
    bağlanamadığı için analizden çıktı. Bu gelir şirket için gerçektir; dolayısıyla rapordaki toplamlar
    şirketin gerçek cirosunun altındadır ve "pazar büyüklüğü" olarak okunamaz.</div></li>
   <li><span>7</span><div><b>Gelir birkaç müşteriye aşırı bağımlı.</b> En büyük tek müşteri test dönemi gelirinin
    yaklaşık %4'ünü, en büyük on müşteri %21'ini oluşturuyor. Bu kadar yoğun bir portföyde toplam seviyesindeki
    metrikler, bir avuç müşterinin davranışına duyarlıdır. Bu nedenle tüm metrikler %99 kırpılmış veri üzerinde
    ikinci kez raporlandı.</div></li>
   <li><span>8</span><div><b>Tahmin aralıkları dar.</b> Nominal %80 aralığın ampirik kapsaması
    {pc(100*S['kapsama80'],1)}, yani gerçek belirsizlik raporlanandan büyük. Aralıklar planlama için alt sınır
    kabul edilmeli.</div></li>
   <li><span>9</span><div><b>Nedensellik yok.</b> Model kimin ne kadar harcayacağını kestirir; bir kampanyanın
    harcamayı <em>artırıp artırmayacağını</em> söylemez. Bütçe kararları kontrol gruplu testlerle doğrulanmadan
    kalıcı hale getirilmemelidir.</div></li>
   <li><span>10</span><div><b>Tek bir veri kaynağı, tek bir perakendeci.</b> Bulgular bu işletmenin toptancı ağırlıklı
    müşteri tabanına özgüdür. Farklı sektör ve sepet yapısında hem metrik seviyeleri hem model sıralaması değişir.</div></li>
  </ul>
 </div>
</section>

<section id="ek">
 <div class="kap">
  <div class="no">13 — YÖNTEM EKİ</div>
  <h2>Tekrar üretilebilirlik</h2>
  <p>Analiz Python 3.13 ile yapıldı; pandas, NumPy, scikit-learn ve SciPy kullanıldı. BG/NBD ve Gamma-Gamma
   modelleri hazır bir CLV kütüphanesi yerine, Fader ve Hardie'nin yayınlanmış olabilirlik fonksiyonlarından
   doğrudan yazıldı ve Nelder–Mead ile kestirildi; beklenen işlem sayısı için Gauss hipergeometrik fonksiyon
   (<code>scipy.special.hyp2f1</code>) kullanıldı.</p>
  <div class="tbl"><table style="min-width:420px">
   <thead><tr><th>Dosya</th><th style="text-align:left">İçerik</th></tr></thead>
   <tbody>
    <tr><td><code>kod/01_incele.py</code></td><td style="text-align:left">Excel'in iki sayfasını birleştirir, yapı ve kalite teşhisi</td></tr>
    <tr><td><code>kod/02_hazirla.py</code></td><td style="text-align:left">Temizlik, iade netleme, fatura toplaması, 24 özellik ve zaman bazlı hedefler</td></tr>
    <tr><td><code>kod/03_model.py</code></td><td style="text-align:left">BG/NBD + Gamma-Gamma kestirimi, temel tahminler, gradyan artırma, metrikler, segment kırılımları</td></tr>
    <tr><td><code>kod/04_grafik.py</code></td><td style="text-align:left">Gömülü SVG grafiklerin üretimi</td></tr>
    <tr><td><code>kod/05_rapor.py</code></td><td style="text-align:left">Bu HTML raporunun üretimi</td></tr>
    <tr><td><code>cikti/sonuc.json</code></td><td style="text-align:left">Tüm metrikler, parametreler ve kırılımlar (makine okunur)</td></tr>
   </tbody>
  </table></div>
  <p class="not">Rapor tek dosyadır: grafikler HTML içine gömülü SVG'dir, dış betik veya yazı tipi indirmez,
   internet bağlantısı olmadan açılır.</p>
  <h4>Kaynak gösterimi</h4>
  <p>Chen, D. (2019). <em>Online Retail II</em> [Veri seti]. UCI Machine Learning Repository.
   <a href="https://doi.org/10.24432/C5CG6D" target="_blank" rel="noopener">doi.org/10.24432/C5CG6D</a> · CC BY 4.0.<br>
   Fader, P. S., Hardie, B. G. S. ve Lee, K. L. (2005). "Counting Your Customers the Easy Way:
   An Alternative to the Pareto/NBD Model." <em>Marketing Science</em>, 24(2), 275–284.</p>
 </div>
</section>

<footer><div class="kap">
 <span>Müşteri Yaşam Boyu Değeri (CLV) Tahmini</span>
 <span>Veri: Online Retail II (UCI, CC BY 4.0) · Veri dönemi 2009-12-01 – 2011-12-09</span>
</div></footer>

<script>window.CLV_TOPLAM={toplam_tahmin:.2f};</script>
<script>{JS}</script>
</body>
</html>"""

(ROOT/"rapor.html").write_text(HTML, encoding="utf-8", newline="\n")
print("rapor.html yazildi:", len(HTML), "karakter |", round(len(HTML.encode())/1024,1), "KB")
