# -*- coding: utf-8 -*-
"""Musteri bazinda CLV tahminlerini CSV olarak disa aktarir."""
import pandas as pd, pathlib
OUT = pathlib.Path("cikti")
te = pd.read_pickle(OUT/"test_tahmin.pkl")
d = pd.DataFrame({
    "musteri_id":        te.index,
    "ulke":              te["ulke"].values,
    "segment":           te["segment"].values,
    "deger_dilimi":      te["deger_dilimi"].astype(str).values,
    "edinim_ceyregi":    te["edinim_ceyrek"].values,
    "siparis_sayisi":    te["siparis_say"].values,
    "son_alistan_gun":   te["recency_gun"].values,
    "gecmis_net_gelir":  te["net_gelir"].round(2).values,
    "iade_orani":        te["iade_orani"].round(4).values,
    "p_canli_bgnbd":     te["p_canli"].round(4).values,
    "beklenen_islem_183g": te["beklenen_islem"].round(3).values,
    "beklenen_sepet":    te["beklenen_sepet"].round(2).values,
    "clv_tahmin_183g":   te["tahmin"].round(2).values,
    "clv_alt_p10":       te["alt_p10"].round(2).values,
    "clv_ust_p90":       te["ust_p90"].round(2).values,
    "gerceklesen_183g":  te["hedef_net_gelir"].round(2).values,
    "hata":              te["hata"].round(2).values,
}).sort_values("clv_tahmin_183g", ascending=False)
d.to_csv(OUT/"clv_tahminleri.csv", index=False, encoding="utf-8-sig")
print("clv_tahminleri.csv:", len(d), "satir,", len(d.columns), "sutun")
print(d.head(5).to_string())
