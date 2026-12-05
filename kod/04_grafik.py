# -*- coding: utf-8 -*-
"""Rapor ve site sayfasi icin cevrimdisi calisan gomulu SVG grafikleri uretir (TR ve EN)."""
import pandas as pd, numpy as np, json, pathlib, sys
OUT = pathlib.Path("cikti")
S = json.load(open(OUT/"sonuc.json", encoding="utf-8"))
M = json.load(open(OUT/"meta.json", encoding="utf-8"))
te = pd.read_pickle(OUT/"test_tahmin.pkl")
y  = te.hedef_net_gelir.to_numpy(float); p = te.tahmin.to_numpy(float)

AC="var(--ch-a,#8b5cf6)"; AC2="var(--ch-b,#22d3ee)"; AC3="var(--ch-c,#f472b6)"; WARN="var(--ch-w,#fbbf24)"
GRID="var(--ch-grid,#2a2738)"; TXT="var(--ch-tx,#b2bed6)"; TXT2="var(--ch-tx2,#6f7a96)"
PANEL="var(--ch-panel,#14121d)"; KONTRAST="var(--ch-kontrast,#0b0a11)"
NOTR1="#495072"; NOTR2="#4b5878"; NOTR3="#6b7280"

# ---------------------------------------------------------------- dil tablosu
L = {
 "tr": {
  "pencere": ["Eğitim · özellik penceresi","Eğitim · hedef (y)","Test · özellik penceresi","Test · hedef (y)"],
  "gun":"gün",
  "pencere_not":"Hedef pencereler çakışmaz: eğitim hedefi 2011-06-02'de biter, test hedefi 2011-06-10'da başlar.",
  "sifir":"0 GBP",
  "dagilim_x":"Hedef dönem net geliri (GBP, logaritmik eksen) · y: müşteri sayısı",
  "dagilim_not":"{z} müşteri (%{o}) hedef dönemde hiç alışveriş yapmadı · {n} müşteride net iade",
  "lorenz_ust":"üst %{q} → %{v}", "lorenz_x":"Müşteriler gelire göre sıralı (x) · kümülatif gelir payı (y)",
  "mae_not":"Ortalama Absolut Hata (MAE, GBP) · düşük olan iyi · mor: model, gri: temel tahmin",
  "lift_ust":"Tahmine göre sıralı müşterilerin yakaladığı gerçek gelir",
  "lift_lg":["BG/NBD + Gamma-Gamma","Temel: son 180 gün","Kusursuz sıralama","Rastgele (çapraz)"],
  "kalib_lg":["Gerçek ortalama gelir","Tahmin ortalaması","%80 tahmin aralığı (p10–p90)"],
  "kalib_not":"D1 = en düşük tahmin desili · D10 = en yüksek",
  "hata_x":["−3.000","0","+3.000"],
  "hata_alt":"Hata = tahmin − gerçek (GBP, ±3.000 aralığına kırpıldı)",
  "hata_ust":"Pembe: eksik tahmin · Mor: fazla tahmin",
  "grup_lg":["Gerçek ortalama (GBP)","Tahmin ortalaması (GBP)"],
  "grup_alt":"n={n} · gelir payı %{g}", "grup_sapma":"sapma %{s}",
  "onem_not":"Permütasyon önemi (R² kaybı) · gradyan artırma modeli",
  "saclim_alt":"x: tahmin (GBP) · y: gerçek (GBP) · logaritmik · 900 müşteri örneği",
  "saclim_ust":"kesikli çizgi = kusursuz tahmin",
  "model": {"M1. BG/NBD + Gamma-Gamma":"BG/NBD + Gamma-Gamma",
            "M3. Iki asamali (sinif x Poisson regresyon)":"İki aşamalı (sınıf × Poisson)",
            "M5. Gradyan artirma (Poisson, ham hedef)":"Gradyan artırma (Poisson)",
            "M2. Gradyan artirma (log hedef)":"Gradyan artırma (log hedef)",
            "M4. Ridge (log-log)":"Ridge (log–log)","T1. Son 180 gun taşıma":"Temel: son 180 gün taşıma",
            "T2. Gunluk ortalama x 183":"Temel: günlük ortalama × 183","T3. Kisi basi global ortalama":"Temel: global ortalama"},
  "segment": {"Sampiyon":"Şampiyon","Sadik":"Sadık","Uykuda":"Uykuda","Riskli":"Riskli","Yeni / gelisen":"Yeni/gelişen"},
  "ozellik": {"net_gelir":"net gelir","med_sepet":"medyan sepet","gelir_son180g":"son 180 gün geliri",
    "t_x_gun":"ilk–son alış aralığı","std_aralik_gun":"sipariş aralığı std.","recency_gun":"son alıştan bu yana",
    "gelir_son90g":"son 90 gün geliri","siparis_say":"sipariş sayısı","tekrar_ort_deger":"tekrar alış ort. değeri",
    "brut_gelir":"brüt gelir","ort_aralik_gun":"ort. sipariş aralığı","ort_adet":"ort. adet","frekans":"frekans",
    "aktif_ay":"aktif ay sayısı","ort_sepet":"ortalama sepet","T_gun":"müşteri yaşı (gün)","gunluk_gelir":"günlük gelir",
    "iade_orani":"iade oranı","siparis_son180g":"son 180 gün sipariş","siparis_son90g":"son 90 gün sipariş",
    "ivme_90_90":"90/90 ivme","ort_urun_ces":"ort. ürün çeşidi","iade_tutar":"iade tutarı","uk_mi":"BK müşterisi mi"},
  "aria": {"zaman":"Egitim ve test icin ozellik ve hedef pencerelerinin zaman cizelgesi",
    "dagilim":"Hedef donem gelir dagilimi","lorenz":"Gelir konsantrasyonu Lorenz egrisi",
    "mae":"Modellerin MAE karsilastirmasi","lift":"Kumulatif gelir yakalama egrisi",
    "kalib":"Tahmin desillerine gore kalibrasyon","hata":"Hata dagilimi histogrami",
    "segment":"Segment bazinda gercek ve tahmin","ceyrek":"Edinim ceyregi bazinda gercek ve tahmin",
    "onem":"Ozellik onemi","saclim":"Tahmin ve gercek dagilim grafigi"},
 },
 "en": {
  "pencere": ["Train · feature window","Train · target (y)","Test · feature window","Test · target (y)"],
  "gun":"days",
  "pencere_not":"The target windows never overlap: the training target ends 2011-06-02, the test target starts 2011-06-10.",
  "sifir":"£0",
  "dagilim_x":"Net revenue in the target period (£, log axis) · y: number of customers",
  "dagilim_not":"{z} customers ({o}%) bought nothing in the target period · {n} had net returns",
  "lorenz_ust":"top {q}% → {v}%", "lorenz_x":"Customers ranked by revenue (x) · cumulative revenue share (y)",
  "mae_not":"Mean absolute error (£) · lower is better · purple: model, grey: baseline",
  "lift_ust":"Real revenue captured by customers ranked on prediction",
  "lift_lg":["BG/NBD + Gamma-Gamma","Baseline: last 180 days","Perfect ranking","Random (diagonal)"],
  "kalib_lg":["Actual mean revenue","Mean prediction","80% prediction interval (p10–p90)"],
  "kalib_not":"D1 = lowest prediction decile · D10 = highest",
  "hata_x":["−3,000","0","+3,000"],
  "hata_alt":"Error = prediction − actual (£, clipped to ±3,000)",
  "hata_ust":"Pink: under-prediction · Purple: over-prediction",
  "grup_lg":["Actual mean (£)","Mean prediction (£)"],
  "grup_alt":"n={n} · revenue share {g}%", "grup_sapma":"bias {s}%",
  "onem_not":"Permutation importance (R² loss) · gradient boosting model",
  "saclim_alt":"x: prediction (£) · y: actual (£) · log scale · sample of 900 customers",
  "saclim_ust":"dashed line = perfect prediction",
  "model": {"M1. BG/NBD + Gamma-Gamma":"BG/NBD + Gamma-Gamma",
            "M3. Iki asamali (sinif x Poisson regresyon)":"Two-stage (classifier × Poisson)",
            "M5. Gradyan artirma (Poisson, ham hedef)":"Gradient boosting (Poisson)",
            "M2. Gradyan artirma (log hedef)":"Gradient boosting (log target)",
            "M4. Ridge (log-log)":"Ridge (log–log)","T1. Son 180 gun taşıma":"Baseline: carry last 180 days",
            "T2. Gunluk ortalama x 183":"Baseline: daily mean × 183","T3. Kisi basi global ortalama":"Baseline: global mean"},
  "segment": {"Sampiyon":"Champion","Sadik":"Loyal","Uykuda":"Dormant","Riskli":"At risk","Yeni / gelisen":"New/growing"},
  "ozellik": {"net_gelir":"net revenue","med_sepet":"median basket","gelir_son180g":"revenue last 180d",
    "t_x_gun":"first-to-last span","std_aralik_gun":"order gap std.","recency_gun":"days since last order",
    "gelir_son90g":"revenue last 90d","siparis_say":"order count","tekrar_ort_deger":"mean repeat value",
    "brut_gelir":"gross revenue","ort_aralik_gun":"mean order gap","ort_adet":"mean quantity","frekans":"frequency",
    "aktif_ay":"active months","ort_sepet":"mean basket","T_gun":"customer age (days)","gunluk_gelir":"daily revenue",
    "iade_orani":"return rate","siparis_son180g":"orders last 180d","siparis_son90g":"orders last 90d",
    "ivme_90_90":"90/90 momentum","ort_urun_ces":"mean product variety","iade_tutar":"return amount","uk_mi":"UK customer"},
  "aria": {"zaman":"Timeline of feature and target windows for train and test",
    "dagilim":"Distribution of target period revenue","lorenz":"Revenue concentration Lorenz curve",
    "mae":"MAE comparison of models","lift":"Cumulative revenue capture curve",
    "kalib":"Calibration by prediction decile","hata":"Error distribution histogram",
    "segment":"Actual versus predicted by segment","ceyrek":"Actual versus predicted by acquisition quarter",
    "onem":"Feature importance","saclim":"Prediction versus actual scatter plot"},
 },
}

def uret(dil):
    T = L[dil]
    def sayi(v, d=0):
        s = f"{v:,.{d}f}"
        return s.replace(",", "§").replace(".", ",").replace("§", ".") if dil == "tr" else s
    def yuzde(v, d=0):
        return (f"%{sayi(v,d)}" if dil == "tr" else f"{sayi(v,d)}%")
    def imzali(v, d=0):
        s = f"{v:+,.{d}f}"
        if dil == "tr": s = s.replace(",", "§").replace(".", ",").replace("§", ".")
        return s

    def wrap(w,h,body,aria):
        return (f'<svg class="grafik" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}" '
                f'xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet">{body}</svg>')
    def txt(x,y_,s,size=11,fill=TXT,anchor="start",weight=400,op=1):
        return (f'<text x="{x:.1f}" y="{y_:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
                f'font-weight="{weight}" opacity="{op}">{s}</text>')
    def ln(x1,y1,x2,y2,c=GRID,w=1,dash=""):
        d=f' stroke-dasharray="{dash}"' if dash else ""
        return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>'
    def rect(x,y_,w,h,c,r=2,op=1):
        return f'<rect x="{x:.1f}" y="{y_:.1f}" width="{max(w,0):.1f}" height="{max(h,0):.1f}" rx="{r}" fill="{c}" opacity="{op}"/>'

    G={}
    # ---------- A. zaman pencereleri
    W=M["pencereler"]; t0=pd.Timestamp("2009-12-01"); t1=pd.Timestamp("2011-12-10")
    span=(t1-t0).days; X0,X1=142,760
    def px(d): return X0+(pd.Timestamp(d)-t0).days/span*(X1-X0)
    rows=[(T["pencere"][0],"egitim_ozellik",AC2,0),(T["pencere"][1],"egitim_hedef",AC3,1),
          (T["pencere"][2],"test_ozellik",AC2,2),(T["pencere"][3],"test_hedef",AC3,3)]
    b=[rect(X0,18,X1-X0,138,PANEL,4,.55)]
    for yr in ["2010-01-01","2010-07-01","2011-01-01","2011-07-01"]:
        b.append(ln(px(yr),18,px(yr),156,GRID,1,"3 3")); b.append(txt(px(yr),172,pd.Timestamp(yr).strftime("%Y-%m"),9,TXT2,"middle"))
    for lab,k,c,i in rows:
        a,z,n=W[k]; yy=30+i*32
        b+= [rect(px(a),yy,px(z)-px(a),20,c,3,.85), txt(X0-8,yy+14,lab,10,TXT,"end",600),
             txt(px(a)+6,yy+14,f"{a} → {z} · {n} {T['gun']}",9.5,KONTRAST,"start",700)]
    b.append(txt(X0,196,T["pencere_not"],10,TXT2))
    G["zaman"]=wrap(790,208,"".join(b),T["aria"]["zaman"])

    # ---------- B. hedef dagilimi
    pos=y[y>0]; neg=int((y<0).sum()); zer=int((y==0).sum())
    lg=np.log10(pos); bins=np.linspace(0,5.5,23); cnt,edg=np.histogram(lg,bins=bins)
    W_,H_=790,250; Lf,R,Tp,B=56,16,22,46; iw=W_-Lf-R; ih=H_-Tp-B; mx=max(cnt.max(),zer)
    b=[]
    for i in range(0,5):
        gy=Tp+ih-ih*(i/4); b.append(ln(Lf,gy,W_-R,gy,GRID)); b.append(txt(Lf-7,gy+3.5,sayi(mx*i/4),9.5,TXT2,"end"))
    bw=iw/(len(cnt)+2.6)
    b.append(rect(Lf+2,Tp+ih-ih*zer/mx,bw*1.8,ih*zer/mx,NOTR1,2,.9))
    b.append(txt(Lf+2+bw*0.9,Tp+ih+14,T["sifir"],9,WARN,"middle",700))
    b.append(txt(Lf+2+bw*0.9,Tp+ih-ih*zer/mx-5,sayi(zer),9.5,WARN,"middle",700))
    for i,c in enumerate(cnt):
        x=Lf+2+bw*2.6+i*bw; b.append(rect(x,Tp+ih-ih*c/mx,bw*0.86,ih*c/mx,AC,2,.92))
    for v in (1,10,100,1000,10000,100000):
        i=(np.log10(v))/5.5*len(cnt); x=Lf+2+bw*2.6+i*bw
        if x<W_-R: b.append(txt(x,Tp+ih+14,sayi(v),9,TXT2,"middle"))
    b.append(txt(Lf,Tp+ih+32,T["dagilim_x"],9.5,TXT2))
    b.append(txt(W_-R,Tp-8,T["dagilim_not"].format(z=sayi(zer),o=sayi(100*zer/len(y)),n=neg),9.5,WARN,"end",600))
    G["dagilim"]=wrap(W_,H_,"".join(b),T["aria"]["dagilim"])

    # ---------- C. konsantrasyon
    srt=np.sort(np.clip(y,0,None))[::-1]; cum=np.cumsum(srt)/srt.sum(); n=len(srt)
    W_,H_=380,280; Lf,R,Tp,B=48,14,18,40; iw=W_-Lf-R; ih=H_-Tp-B
    b=[rect(Lf,Tp,iw,ih,PANEL,4,.5)]
    for f in (0,.25,.5,.75,1):
        b+=[ln(Lf,Tp+ih-ih*f,W_-R,Tp+ih-ih*f,GRID), txt(Lf-6,Tp+ih-ih*f+3.5,yuzde(f*100),9,TXT2,"end")]
    b.append(ln(Lf,Tp+ih,W_-R,Tp,TXT2,1,"4 3"))
    pts=" ".join(f"{Lf+iw*(i+1)/n:.1f},{Tp+ih-ih*cum[i]:.1f}" for i in range(0,n,4))
    b.append(f'<polyline points="{Lf},{Tp+ih} {pts}" fill="none" stroke="{AC}" stroke-width="2.2"/>')
    for q,c in ((.1,AC3),(.2,AC2)):
        i=int(q*n)-1; b+= [ln(Lf+iw*q,Tp,Lf+iw*q,Tp+ih,c,1,"3 3"),
            txt(Lf+iw*q+5,Tp+ih-ih*cum[i]-7,T["lorenz_ust"].format(q=sayi(q*100),v=sayi(cum[i]*100)),9.5,c,"start",700)]
    for f,lb in ((0,"0"),(.25,yuzde(25)),(.5,yuzde(50)),(.75,yuzde(75)),(1,yuzde(100))):
        b.append(txt(Lf+iw*f,Tp+ih+14,lb,9,TXT2,"middle"))
    b.append(txt(Lf,Tp+ih+30,T["lorenz_x"],9,TXT2))
    G["lorenz"]=wrap(W_,H_,"".join(b),T["aria"]["lorenz"])

    # ---------- D. model MAE
    mt=S["metrik"]; order=sorted(mt,key=lambda k:mt[k]["MAE"])
    W_,H_=790,300; Lf,R,Tp,B=210,58,16,36; iw=W_-Lf-R; ih=H_-Tp-B; mx=max(mt[k]["MAE"] for k in order)*1.08
    b=[]
    for f in (0,.25,.5,.75,1):
        gx=Lf+iw*f; b+=[ln(gx,Tp,gx,Tp+ih,GRID), txt(gx,Tp+ih+15,sayi(mx*f),9,TXT2,"middle")]
    bh=ih/len(order)
    for i,k in enumerate(order):
        v=mt[k]["MAE"]; yy=Tp+i*bh+bh*0.18; c=AC if k.startswith("M") else NOTR3
        b+=[rect(Lf,yy,iw*v/mx,bh*0.64,c,3,.95), txt(Lf-9,yy+bh*0.46,T["model"][k],10,TXT if k.startswith("M") else TXT2,"end",700 if i==0 else 500),
            txt(Lf+iw*v/mx+7,yy+bh*0.46,sayi(v),10,TXT,"start",700 if i==0 else 400)]
    b.append(txt(Lf,Tp+ih+30,T["mae_not"],9.5,TXT2))
    G["mae"]=wrap(W_,H_,"".join(b),T["aria"]["mae"])

    # ---------- E. kumulatif yakalama
    lf=S["lift"]; W_,H_=380,300; Lf,R,Tp,B=50,12,18,52; iw=W_-Lf-R; ih=H_-Tp-B
    b=[rect(Lf,Tp,iw,ih,PANEL,4,.5)]
    for f in (0,.25,.5,.75,1):
        b+=[ln(Lf,Tp+ih-ih*f,W_-R,Tp+ih-ih*f,GRID), txt(Lf-6,Tp+ih-ih*f+3.5,yuzde(f*100),9,TXT2,"end")]
    b.append(ln(Lf,Tp+ih,W_-R,Tp,TXT2,1.2,"4 3"))
    for key,c,w in (("ideal",NOTR2,1.6),("temel",NOTR3,1.6),("bgnbd",AC,2.4)):
        v=lf[key]; nn=len(v)-1
        pts=" ".join(f"{Lf+iw*i/nn:.1f},{Tp+ih-ih*v[i]:.1f}" for i in range(0,len(v),4))
        b.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    for f,lb in ((0,"0"),(.5,yuzde(50)),(1,yuzde(100))): b.append(txt(Lf+iw*f,Tp+ih+14,lb,9,TXT2,"middle"))
    for i,(lb,c) in enumerate(zip(T["lift_lg"],[AC,NOTR3,NOTR2,TXT2])):
        yy=Tp+ih+28+i*13; b+=[ln(Lf,yy-3,Lf+16,yy-3,c,2.2), txt(Lf+22,yy,lb,9,TXT2)]
    b.append(txt(Lf,Tp-5,T["lift_ust"],9.5,TXT2))
    G["lift"]=wrap(W_,H_+22,"".join(b),T["aria"]["lift"])

    # ---------- F. kalibrasyon
    d=te.copy(); d["_d"]=pd.qcut(d.tahmin.rank(method="first"),10,labels=False)
    cal=d.groupby("_d").agg(t=("tahmin","mean"),g=("hedef_net_gelir","mean"),
                            a=("alt_p10","mean"),u=("ust_p90","mean")).reset_index()
    W_,H_=790,290; Lf,R,Tp,B=62,16,20,52; iw=W_-Lf-R; ih=H_-Tp-B; mx=max(cal.t.max(),cal.g.max(),cal.u.max())*1.08
    b=[]
    for f in (0,.25,.5,.75,1):
        gy=Tp+ih-ih*f; b+=[ln(Lf,gy,W_-R,gy,GRID), txt(Lf-7,gy+3.5,sayi(mx*f),9,TXT2,"end")]
    bw=iw/10
    for _,r in cal.iterrows():
        x=Lf+r._d*bw
        b+=[rect(x+bw*.14,Tp+ih-ih*r.g/mx,bw*.34,ih*r.g/mx,AC3,2,.9),
            rect(x+bw*.52,Tp+ih-ih*r.t/mx,bw*.34,ih*r.t/mx,AC,2,.9),
            ln(x+bw*.69,Tp+ih-ih*r.a/mx,x+bw*.69,Tp+ih-ih*r.u/mx,AC2,1.6),
            ln(x+bw*.63,Tp+ih-ih*r.u/mx,x+bw*.75,Tp+ih-ih*r.u/mx,AC2,1.6),
            ln(x+bw*.63,Tp+ih-ih*r.a/mx,x+bw*.75,Tp+ih-ih*r.a/mx,AC2,1.6),
            txt(x+bw*.5,Tp+ih+14,f"D{int(r._d)+1}",9,TXT2,"middle")]
    for i,(lb,c) in enumerate(zip(T["kalib_lg"],[AC3,AC,AC2])):
        yy=Tp+ih+32+i*13; b+=[rect(Lf,yy-7,11,8,c,2), txt(Lf+18,yy,lb,9.5,TXT2)]
    b.append(txt(W_-R,Tp+ih+32,T["kalib_not"],9.5,TXT2,"end"))
    G["kalib"]=wrap(W_,H_+10,"".join(b),T["aria"]["kalib"])

    # ---------- G. hata histogrami
    hh=S["hata_hist"]; cnt=np.array(hh["sayi"]); edg=np.array(hh["kenar"])
    W_,H_=380,250; Lf,R,Tp,B=52,14,20,46; iw=W_-Lf-R; ih=H_-Tp-B; mx=cnt.max()
    b=[]
    for f in (0,.5,1):
        gy=Tp+ih-ih*f; b+=[ln(Lf,gy,W_-R,gy,GRID), txt(Lf-6,gy+3.5,sayi(mx*f),9,TXT2,"end")]
    bw=iw/len(cnt)
    for i,c in enumerate(cnt):
        b.append(rect(Lf+i*bw,Tp+ih-ih*c/mx,bw*.88,ih*c/mx,AC if edg[i]>=0 else AC3,1.5,.9))
    z=Lf+iw*(0-edg[0])/(edg[-1]-edg[0]); b.append(ln(z,Tp,z,Tp+ih,TXT,1.2,"3 3"))
    for f,lb in zip((0,.5,1),T["hata_x"]): b.append(txt(Lf+iw*f,Tp+ih+14,lb,9,TXT2,"middle"))
    b+=[txt(Lf,Tp+ih+30,T["hata_alt"],9,TXT2), txt(Lf,Tp-6,T["hata_ust"],9.5,TXT2)]
    G["hata"]=wrap(W_,H_,"".join(b),T["aria"]["hata"])

    # ---------- H/I. segment & ceyrek
    def grup(src, aria, etiketle, w=790, hh_=258):
        ks=list(src.keys()); Lf,R,Tp,B=62,16,22,66; iw=w-Lf-R; ih=hh_-Tp-B
        mx=max(max(v["gercek_ort"],v["tahmin_ort"]) for v in src.values())*1.12; bw=iw/len(ks)
        b=[]
        for f in (0,.5,1):
            gy=Tp+ih-ih*f; b+=[ln(Lf,gy,w-R,gy,GRID), txt(Lf-7,gy+3.5,sayi(mx*f),9,TXT2,"end")]
        for i,k in enumerate(ks):
            v=src[k]; x=Lf+i*bw
            b+=[rect(x+bw*.16,Tp+ih-ih*v["gercek_ort"]/mx,bw*.3,ih*v["gercek_ort"]/mx,AC3,2,.9),
                rect(x+bw*.5,Tp+ih-ih*v["tahmin_ort"]/mx,bw*.3,ih*v["tahmin_ort"]/mx,AC,2,.9),
                txt(x+bw*.5,Tp+ih+15,etiketle(k),9.5,TXT,"middle",600),
                txt(x+bw*.5,Tp+ih+28,T["grup_alt"].format(n=sayi(v["n"]),g=sayi(v["gelir_payi_%"])),8.5,TXT2,"middle"),
                txt(x+bw*.5,Tp+ih+40,T["grup_sapma"].format(s=imzali(v["sapma_%"])),8.5,
                    WARN if abs(v["sapma_%"])>25 else TXT2,"middle",700)]
        for i,(lb,c) in enumerate(zip(T["grup_lg"],[AC3,AC])):
            b+=[rect(Lf+i*200,Tp-14,11,8,c,2), txt(Lf+i*200+18,Tp-7,lb,9.5,TXT2)]
        return wrap(w,hh_,"".join(b),aria)
    G["segment"]=grup(S["segment"],T["aria"]["segment"],lambda k:T["segment"].get(k,k))
    G["ceyrek"]=grup(S["ceyrek"],T["aria"]["ceyrek"],lambda k:k)

    # ---------- J. ozellik onemi
    im=S["onem"]; ks=list(im)[:12]
    W_,H_=380,300; Lf,R,Tp,B=138,42,14,30; iw=W_-Lf-R; ih=H_-Tp-B; mx=max(im[k] for k in ks)*1.1
    b=[]; bh=ih/len(ks)
    for i,k in enumerate(ks):
        v=im[k]; yy=Tp+i*bh+bh*.2
        b+=[rect(Lf,yy,iw*v/mx,bh*.6,AC2,2,.9), txt(Lf-8,yy+bh*.48,T["ozellik"].get(k,k),9.5,TXT,"end"),
            txt(Lf+iw*v/mx+6,yy+bh*.48,f"{v:.3f}".replace(".","," if dil=="tr" else "."),9,TXT2)]
    b.append(txt(Lf-130,H_-8,T["onem_not"],9,TXT2))
    G["onem"]=wrap(W_,H_,"".join(b),T["aria"]["onem"])

    # ---------- K. saclim
    sm=te.sample(900,random_state=3)
    W_,H_=380,300; Lf,R,Tp,B=54,16,18,44; iw=W_-Lf-R; ih=H_-Tp-B
    f=lambda v: np.log10(np.clip(v,0,None)+1)
    mx=4.6; b=[rect(Lf,Tp,iw,ih,PANEL,4,.5)]
    for i in range(5):
        g=i/4*mx; b+=[ln(Lf,Tp+ih-ih*g/mx,W_-R,Tp+ih-ih*g/mx,GRID), ln(Lf+iw*g/mx,Tp,Lf+iw*g/mx,Tp+ih,GRID),
            txt(Lf-6,Tp+ih-ih*g/mx+3.5,sayi(10**g-1),8.5,TXT2,"end"), txt(Lf+iw*g/mx,Tp+ih+13,sayi(10**g-1),8.5,TXT2,"middle")]
    b.append(ln(Lf,Tp+ih,W_-R,Tp,TXT,1.2,"4 3"))
    for _,r in sm.iterrows():
        x=Lf+iw*f(r.tahmin)/mx; yy=Tp+ih-ih*f(r.hedef_net_gelir)/mx
        b.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="2" fill="{AC}" opacity="0.4"/>')
    b+=[txt(Lf,Tp+ih+28,T["saclim_alt"],9,TXT2), txt(W_-R,Tp+10,T["saclim_ust"],8.5,TXT2,"end")]
    G["saclim"]=wrap(W_,H_,"".join(b),T["aria"]["saclim"])
    return G, cal

for dil in ("tr","en"):
    G, cal = uret(dil)
    ad = "grafik.json" if dil == "tr" else "grafik_en.json"
    json.dump(G, open(OUT/ad, "w", encoding="utf-8"), ensure_ascii=False)
    print(dil, "->", ad, len(G), "grafik,", sum(len(v) for v in G.values()), "karakter")
json.dump({"kalib": cal.to_dict("records")}, open(OUT/"kalib.json","w",encoding="utf-8"), ensure_ascii=False, default=float)
