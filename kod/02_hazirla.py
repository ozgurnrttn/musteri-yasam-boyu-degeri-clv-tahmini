# -*- coding: utf-8 -*-
"""Online Retail II -> temizlik, veri sozlugu, zaman bazli ozellik/hedef kurulumu."""
import pandas as pd, numpy as np, json, pathlib
OUT = pathlib.Path("cikti")
df = pd.read_pickle(OUT/"raw.pkl")
log = {}
def step(name, d, note=""):
    log[name] = {"satir": int(len(d)), "musteri": int(d["Customer ID"].nunique()) if "Customer ID" in d else None, "not": note}
    print(f"{name:42s} {len(d):>9,}  cust={d['Customer ID'].nunique() if 'Customer ID' in d else '-'}")

df.columns = [c.strip() for c in df.columns]
df["Invoice"] = df["Invoice"].astype(str).str.strip()
df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
df["Country"] = df["Country"].astype(str).str.strip()
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Quantity"] = pd.to_numeric(df["Quantity"])
df["Price"] = pd.to_numeric(df["Price"])
step("0. Ham veri", df)

# --- 1. Tam yinelenen satirlar
key = ["Invoice","StockCode","Quantity","Price","InvoiceDate","Customer ID"]
dup = df.duplicated(subset=key, keep="first")
n_dup = int(dup.sum()); df = df[~dup].copy()
step("1. Yinelenen satirlar cikarildi", df, f"{n_dup:,} satir")

# --- 2. Musteri kimligi olmayan satirlar
n_nocust = int(df["Customer ID"].isna().sum())
anon_rev = float((df.loc[df["Customer ID"].isna(),"Quantity"]*df.loc[df["Customer ID"].isna(),"Price"]).sum())
df = df[df["Customer ID"].notna()].copy()
df["musteri_id"] = df["Customer ID"].astype(int).astype(str)
step("2. Kimliksiz satirlar cikarildi", df, f"{n_nocust:,} satir, {anon_rev:,.0f} GBP")

# --- 3. Muhasebe / urun olmayan kodlar
MUHASEBE = {"ADJUST","ADJUST2","BANK CHARGES","B","AMAZONFEE","CRUK","TEST001","TEST002","TEST003",
            "D","S","M","PADS","SP1002","GIFT_0001_10","GIFT_0001_20","GIFT_0001_30","GIFT_0001_40",
            "GIFT_0001_50","GIFT_0001_60","GIFT_0001_70","GIFT_0001_80","GIFT_0001_90","DCGSSGIRL","DCGSSBOY"}
HIZMET = {"POST","DOT","C2","C3"}   # kargo/posta: musteriden tahsil edilen gercek gelir -> tutulur
m = df["StockCode"].isin(MUHASEBE)
n_muh = int(m.sum()); muh_rev = float((df.loc[m,"Quantity"]*df.loc[m,"Price"]).sum())
df = df[~m].copy()
step("3. Muhasebe kodlari cikarildi", df, f"{n_muh:,} satir, net {muh_rev:,.0f} GBP")

# --- 4. 'A' faturalari (kotu borc duzeltmesi)
a = df["Invoice"].str.startswith("A")
n_a = int(a.sum()); df = df[~a].copy()
step("4. 'A' duzeltme faturalari cikarildi", df, f"{n_a} satir")

# --- 5. Gecersiz fiyat
bad = df["Price"] < 0
n_bad = int(bad.sum()); df = df[~bad].copy()
zero_price = int((df["Price"]==0).sum())
step("5. Negatif fiyatli satirlar cikarildi", df, f"{n_bad} satir; fiyati 0 olan {zero_price:,} satir birakildi (0 gelir)")

# --- 6. Iade / iptal isaretleme, net gelir
df["iade_mi"] = df["Invoice"].str.startswith("C") | (df["Quantity"] < 0)
df["satir_geliri"] = df["Quantity"] * df["Price"]
n_iade = int(df["iade_mi"].sum()); iade_tut = float(-df.loc[df["iade_mi"],"satir_geliri"].sum())
step("6. Iade satirlari isaretlendi (netlenir)", df, f"{n_iade:,} satir, {iade_tut:,.0f} GBP iade")

# --- 7. Uc deger teshisi (cikarma yok, netleme zaten dengeliyor)
q = df["satir_geliri"]
uc = {"satir_geliri_p999": float(q.quantile(0.999)), "satir_geliri_max": float(q.max()),
      "satir_geliri_min": float(q.min()),
      "p999_ustu_satir": int((q > q.quantile(0.999)).sum())}
buyuk = df.reindex(df["satir_geliri"].abs().sort_values(ascending=False).index).head(6)
uc["en_buyuk_satirlar"] = buyuk[["Invoice","StockCode","Quantity","Price","satir_geliri","musteri_id","InvoiceDate"]].assign(
    InvoiceDate=lambda d: d.InvoiceDate.astype(str)).to_dict("records")
print("\nEn buyuk 6 satir:\n", buyuk[["Invoice","StockCode","Quantity","Price","satir_geliri","musteri_id"]].to_string())

# --- Fatura seviyesi
inv = (df.groupby(["musteri_id","Invoice"])
         .agg(tarih=("InvoiceDate","min"), net_gelir=("satir_geliri","sum"),
              adet=("Quantity","sum"), urun_cesidi=("StockCode","nunique"),
              iade_mi=("iade_mi","max"), ulke=("Country","last"))
         .reset_index())
inv["iade_mi"] = inv["iade_mi"].astype(bool)
print("\nFatura sayisi:", len(inv), "| iade faturasi:", int(inv.iade_mi.sum()))
print("Veri donemi:", df.InvoiceDate.min(), "->", df.InvoiceDate.max())
print("Toplam net gelir: %.0f GBP" % df.satir_geliri.sum())

# --- Zaman pencereleri
W = {"egitim_ozellik": ("2009-12-01","2010-12-01"),
     "egitim_hedef":   ("2010-12-01","2011-06-02"),
     "test_ozellik":   ("2010-06-10","2011-06-10"),
     "test_hedef":     ("2011-06-10","2011-12-10")}
W = {k:(pd.Timestamp(a),pd.Timestamp(b)) for k,(a,b) in W.items()}
for k,(a,b) in W.items(): print(f"{k:16s} {a.date()} -> {b.date()}  ({(b-a).days} gun)")

def ozellikler(inv, bas, bit):
    d = inv[(inv.tarih>=bas)&(inv.tarih<bit)].copy()
    satis = d[~d.iade_mi]
    g = satis.groupby("musteri_id")
    f = pd.DataFrame(index=g.size().index)
    f["ilk_satis"]   = g.tarih.min()
    f["son_satis"]   = g.tarih.max()
    f["siparis_say"] = g.size()
    f["frekans"]     = f["siparis_say"] - 1                      # tekrar satin alma
    f["T_gun"]       = (bit - f["ilk_satis"]).dt.days
    f["recency_gun"] = (bit - f["son_satis"]).dt.days
    f["t_x_gun"]     = (f["son_satis"] - f["ilk_satis"]).dt.days
    f["brut_gelir"]  = g.net_gelir.sum()
    f["ort_sepet"]   = g.net_gelir.mean()
    f["med_sepet"]   = g.net_gelir.median()
    f["ort_adet"]    = g.adet.mean()
    f["ort_urun_ces"]= g.urun_cesidi.mean()
    f["aktif_ay"]    = g.tarih.apply(lambda s: s.dt.to_period("M").nunique())
    # tekrar islemlerin ortalama degeri (Gamma-Gamma icin)
    def tekrar_ort(s):
        s = s.sort_index()
        return s.iloc[1:].mean() if len(s) > 1 else np.nan
    f["tekrar_ort_deger"] = satis.sort_values("tarih").groupby("musteri_id").net_gelir.apply(tekrar_ort)
    # iadeler
    iade = d[d.iade_mi].groupby("musteri_id").net_gelir.sum()
    f["iade_tutar"] = (-iade).reindex(f.index).fillna(0.0)
    f["net_gelir"]  = f["brut_gelir"] - f["iade_tutar"]
    f["iade_orani"] = (f["iade_tutar"]/f["brut_gelir"].replace(0,np.nan)).fillna(0).clip(0,1)
    # son donem ivmesi
    for p in (90,180):
        r = satis[satis.tarih >= bit-pd.Timedelta(days=p)].groupby("musteri_id").net_gelir.sum()
        f[f"gelir_son{p}g"] = r.reindex(f.index).fillna(0.0)
        c = satis[satis.tarih >= bit-pd.Timedelta(days=p)].groupby("musteri_id").size()
        f[f"siparis_son{p}g"] = c.reindex(f.index).fillna(0)
    onceki90 = satis[(satis.tarih>=bit-pd.Timedelta(days=180))&(satis.tarih<bit-pd.Timedelta(days=90))]\
                 .groupby("musteri_id").net_gelir.sum().reindex(f.index).fillna(0.0)
    f["ivme_90_90"] = (f["gelir_son90g"]+1)/(onceki90+1)
    # siparis araligi
    def arali(s):
        s = np.sort(s.values.astype("datetime64[D]").astype(int))
        return np.diff(s) if len(s)>1 else np.array([])
    ar = satis.groupby("musteri_id").tarih.apply(arali)
    f["ort_aralik_gun"] = ar.apply(lambda a: a.mean() if len(a) else np.nan).reindex(f.index)
    f["std_aralik_gun"] = ar.apply(lambda a: a.std() if len(a)>1 else np.nan).reindex(f.index)
    f["gunluk_gelir"]   = f["net_gelir"]/f["T_gun"].clip(lower=1)
    f["ulke"] = satis.sort_values("tarih").groupby("musteri_id").ulke.last()
    f["uk_mi"] = (f["ulke"]=="United Kingdom").astype(int)
    f["edinim_ceyrek"] = f["ilk_satis"].dt.to_period("Q").astype(str)
    f["pencere_bitis"] = bit
    return f

def hedef(inv, bas, bit):
    d = inv[(inv.tarih>=bas)&(inv.tarih<bit)]
    return d.groupby("musteri_id").net_gelir.sum()

sets = {}
for ad, (oz, hd) in {"egitim":("egitim_ozellik","egitim_hedef"), "test":("test_ozellik","test_hedef")}.items():
    X = ozellikler(inv, *W[oz])
    y = hedef(inv, *W[hd]).reindex(X.index).fillna(0.0)
    X["hedef_net_gelir"] = y
    X["aktif_oldu"] = (y > 0).astype(int)
    sets[ad] = X
    print(f"\n[{ad}] n={len(X)}  aktif={int(X.aktif_oldu.sum())} ({X.aktif_oldu.mean():.1%})"
          f"  hedef toplam={y.sum():,.0f}  ortalama={y.mean():,.1f}  medyan={y.median():,.1f}"
          f"  min={y.min():,.0f} max={y.max():,.0f}")

sets["egitim"].to_pickle(OUT/"egitim.pkl"); sets["test"].to_pickle(OUT/"test.pkl")
inv.to_pickle(OUT/"faturalar.pkl")
meta = {"temizlik": log, "uc_deger": uc,
        "pencereler": {k:[str(a.date()),str(b.date()),(b-a).days] for k,(a,b) in W.items()},
        "veri_donemi": [str(df.InvoiceDate.min()), str(df.InvoiceDate.max())],
        "toplam_net_gelir": float(df.satir_geliri.sum()),
        "fatura_say": int(len(inv)), "iade_fatura_say": int(inv.iade_mi.sum()),
        "musteri_say": int(df.musteri_id.nunique()), "ulke_say": int(df.Country.nunique()),
        "urun_say": int(df.StockCode.nunique()),
        "hizmet_kodlari": sorted(HIZMET), "muhasebe_kodlari": sorted(MUHASEBE)}
json.dump(meta, open(OUT/"meta.json","w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("\nOK")
