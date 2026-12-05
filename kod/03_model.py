# -*- coding: utf-8 -*-
"""Temel tahmin + BG/NBD-GammaGamma + gradyan artirma; zaman bazli degerlendirme."""
import pandas as pd, numpy as np, json, pathlib, warnings
from scipy.special import gammaln, betaln, hyp2f1, logsumexp
from scipy.optimize import minimize
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
warnings.filterwarnings("ignore")
rng = np.random.default_rng(7)
OUT = pathlib.Path("cikti")
tr = pd.read_pickle(OUT/"egitim.pkl"); te = pd.read_pickle(OUT/"test.pkl")
H = 183  # hedef dönem uzunlugu (gun)

# ---------------------------------------------------------------- BG/NBD
def bgnbd_nll(p, x, t_x, T):
    r,alpha,a,b = np.exp(p)
    A = gammaln(r+x)-gammaln(r)+r*np.log(alpha)+betaln(a,b+x)-betaln(a,b)
    l1 = -(r+x)*np.log(alpha+T)
    with np.errstate(divide="ignore", invalid="ignore"):
        l2 = np.log(a)-np.log(b+x-1)-(r+x)*np.log(alpha+t_x)
    l2 = np.where(x>0, l2, -np.inf)
    ll = A + logsumexp(np.vstack([l1,l2]), axis=0)
    return -ll.sum()

def bgnbd_fit(x,t_x,T):
    best=None
    for s in ([0.5,10,1,2],[1,50,0.8,2.5],[0.2,5,1.5,1.5],[1.5,100,0.5,3]):
        try:
            r = minimize(bgnbd_nll, np.log(s), args=(x,t_x,T), method="Nelder-Mead",
                         options=dict(maxiter=20000, maxfev=20000, xatol=1e-8, fatol=1e-8))
            if best is None or r.fun < best.fun: best = r
        except Exception: pass
    return np.exp(best.x), -best.fun

def bgnbd_expected(par, x, t_x, T, t):
    r,alpha,a,b = par
    pay = (a+b+x-1)/(a-1)
    z = t/(alpha+T+t)
    g = hyp2f1(r+x, b+x, a+b+x-1, z)
    pay = pay*(1 - ((alpha+T)/(alpha+T+t))**(r+x) * g)
    with np.errstate(divide="ignore", invalid="ignore"):
        pen = 1 + np.where(x>0, (a/(b+x-1))*((alpha+T)/(alpha+t_x))**(r+x), 0.0)
    return pay/pen

def bgnbd_palive(par, x, t_x, T):
    r,alpha,a,b = par
    with np.errstate(divide="ignore", invalid="ignore"):
        o = np.where(x>0, (a/(b+x-1))*((alpha+T)/(alpha+t_x))**(r+x), 0.0)
    return 1/(1+o)

# ---------------------------------------------------------------- Gamma-Gamma
def gg_nll(p, x, m):
    pp,q,g = np.exp(p)
    ll = (gammaln(pp*x+q)-gammaln(pp*x)-gammaln(q)+q*np.log(g)
          +(pp*x-1)*np.log(m)+pp*x*np.log(x)-(pp*x+q)*np.log(g+m*x))
    return -ll.sum()

def gg_fit(x,m):
    best=None
    for s in ([6,4,15],[2,3,50],[10,10,100],[1,1,10]):
        try:
            r = minimize(gg_nll, np.log(s), args=(x,m), method="Nelder-Mead",
                         options=dict(maxiter=20000, maxfev=20000))
            if best is None or r.fun<best.fun: best=r
        except Exception: pass
    return np.exp(best.x), -best.fun

def gg_expected(par, x, m):
    pp,q,g = par
    pop = g*pp/(q-1)
    w = pp*x/(pp*x+q-1)
    return np.where(x>0, w*m + (1-w)*pop, pop)

def clv_bgnbd(d, par_b=None, par_g=None, fit=True):
    x  = d["frekans"].to_numpy(float); t_x = d["t_x_gun"].to_numpy(float); T = d["T_gun"].to_numpy(float)
    if fit: par_b,_ = bgnbd_fit(x,t_x,T)
    mask = (x>0) & d["tekrar_ort_deger"].notna().to_numpy() & (d["tekrar_ort_deger"].to_numpy()>0)
    if fit: par_g,_ = gg_fit(x[mask], d["tekrar_ort_deger"].to_numpy(float)[mask])
    m = d["tekrar_ort_deger"].fillna(d["ort_sepet"]).clip(lower=0.01).to_numpy(float)
    ey = bgnbd_expected(par_b, x, t_x, T, H)
    em = gg_expected(par_g, np.where(mask, x, 0), m)
    return ey*em, ey, em, bgnbd_palive(par_b,x,t_x,T), par_b, par_g

# ---------------------------------------------------------------- Ozellik matrisi
DROP = ["ilk_satis","son_satis","pencere_bitis","ulke","edinim_ceyrek","hedef_net_gelir","aktif_oldu"]
FEAT = [c for c in te.columns if c not in DROP]
print("Ozellik sayisi:", len(FEAT)); print(FEAT)
Xtr, ytr = tr[FEAT].astype(float), tr["hedef_net_gelir"].to_numpy(float)
Xte, yte = te[FEAT].astype(float), te["hedef_net_gelir"].to_numpy(float)

# ---------------------------------------------------------------- Modeller
pred = {}
pred["T1. Son 180 gun taşıma"]      = te["gelir_son180g"].to_numpy(float)
pred["T2. Gunluk ortalama x 183"]   = (te["gunluk_gelir"]*H).to_numpy(float)
pred["T3. Kisi basi global ortalama"] = np.full(len(te), ytr.mean())

clv, ey, em, palive, par_b, par_g = clv_bgnbd(te)
pred["M1. BG/NBD + Gamma-Gamma"] = clv
print("\nBG/NBD par (r,alpha,a,b) =", np.round(par_b,4), " Gamma-Gamma (p,q,gamma) =", np.round(par_g,3))
te["beklenen_islem"]=ey; te["beklenen_sepet"]=em; te["p_canli"]=palive

ytr_log = np.log1p(np.clip(ytr,0,None))
gb = HistGradientBoostingRegressor(loss="squared_error", max_iter=400, learning_rate=0.05,
        max_leaf_nodes=15, min_samples_leaf=25, l2_regularization=1.0, random_state=7)
gb.fit(Xtr, ytr_log)
pred["M2. Gradyan artirma (log hedef)"] = np.expm1(gb.predict(Xte)).clip(0,None)

clf = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
        min_samples_leaf=25, l2_regularization=1.0, random_state=7)
clf.fit(Xtr, tr["aktif_oldu"])
p_act = clf.predict_proba(Xte)[:,1]
akt = tr["aktif_oldu"].to_numpy().astype(bool)
reg = HistGradientBoostingRegressor(loss="poisson", max_iter=400, learning_rate=0.05, max_leaf_nodes=15,
        min_samples_leaf=20, l2_regularization=1.0, random_state=7)
reg.fit(Xtr[akt], np.clip(ytr[akt],0,None))
pred["M3. Iki asamali (sinif x Poisson regresyon)"] = p_act*reg.predict(Xte).clip(0,None)
te["p_aktif"]=p_act

gbp = HistGradientBoostingRegressor(loss="poisson", max_iter=500, learning_rate=0.05,
        max_leaf_nodes=15, min_samples_leaf=25, l2_regularization=1.0, random_state=7)
gbp.fit(Xtr, np.clip(ytr,0,None))
pred["M5. Gradyan artirma (Poisson, ham hedef)"] = gbp.predict(Xte).clip(0,None)

rid = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                    Ridge(alpha=10.0)).fit(np.log1p(np.clip(Xtr,0,None)), ytr_log)
pred["M4. Ridge (log-log)"] = np.expm1(rid.predict(np.log1p(np.clip(Xte,0,None)))).clip(0,None)

# Belirsizlik: kuantil gradyan artirma
qm={}
for q in (0.05,0.1,0.5,0.9,0.95):
    mq = HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=400, learning_rate=0.05,
            max_leaf_nodes=15, min_samples_leaf=25, random_state=7).fit(Xtr, ytr_log)
    qm[q]=np.expm1(mq.predict(Xte)).clip(0,None)
te["alt_p10"],te["orta_p50"],te["ust_p90"] = qm[0.1],qm[0.5],qm[0.9]
te["alt_p05"],te["ust_p95"]=qm[0.05],qm[0.95]
kapsama  = float(((yte>=qm[0.1])&(yte<=qm[0.9])).mean())
kapsama90= float(((yte>=qm[0.05])&(yte<=qm[0.95])).mean())
ort_genislik = float(np.median(qm[0.9]-qm[0.1]))
print("nominal 80 aralik -> ampirik kapsama {:.1f} | nominal 90 -> {:.1f} | medyan genislik {:.0f} GBP".format(100*kapsama,100*kapsama90,ort_genislik))

# ---------------------------------------------------------------- Metrikler
def metrik(y,p):
    e=p-y; akt=y>0
    d=pd.DataFrame({"y":y,"p":p}).sort_values("p",ascending=False)
    n=len(d); t10=d.head(max(1,int(.1*n))).y.sum()/d.y.sum(); t20=d.head(max(1,int(.2*n))).y.sum()/d.y.sum()
    # desil bazli en iyi mumkun
    o=np.sort(y)[::-1]; ideal10=o[:max(1,int(.1*n))].sum()/y.sum()
    return {"MAE":float(np.abs(e).mean()),"RMSE":float(np.sqrt((e**2).mean())),
            "MedAE":float(np.median(np.abs(e))),"MAE_aktif":float(np.abs(e[akt]).mean()),
            "MAE_pasif":float(np.abs(e[~akt]).mean()),
            "Spearman":float(spearmanr(y,p).statistic),
            "ust10_yakalama":float(t10),"ust20_yakalama":float(t20),
            "ust10_tavan":float(ideal10),
            "toplam_sapma_%":float(100*(p.sum()-y.sum())/y.sum())}
tab = pd.DataFrame({k:metrik(yte,v) for k,v in pred.items()}).T
tab = tab.sort_values("MAE")
print("\n=== TEST DONEMI (2011-06-10 -> 2011-12-09, 183 gun, n=%d) ===" % len(te))
print(tab.round(3).to_string())

# kirpilmis (%99) degerlendirme
cut = np.quantile(yte,0.99); keep = yte<=cut
tab99 = pd.DataFrame({k:metrik(yte[keep],v[keep]) for k,v in pred.items()}).T.sort_values("MAE")
print("\n=== yuzde 99 kirpilmis (n={}) ===".format(int(keep.sum())))
print(tab99.round(3).to_string())

# ---------------------------------------------------------------- Segmentler
best_name = tab.index[0]; best = pred[best_name]
te["tahmin"] = best; te["hata"] = best - yte
print("\nEn iyi MAE:", best_name)

def rfm_seg(r):
    if r.siparis_say>=5 and r.recency_gun<=60: return "Sampiyon"
    if r.siparis_say>=3 and r.recency_gun<=120: return "Sadik"
    if r.siparis_say>=3 and r.recency_gun>120: return "Riskli"
    if r.siparis_say<=2 and r.recency_gun<=90: return "Yeni / gelisen"
    return "Uykuda"
te["segment"] = te.apply(rfm_seg, axis=1)
te["deger_dilimi"] = pd.qcut(te["net_gelir"].rank(method="first"), 5,
                             labels=["D1 (en düşük)","D2","D3","D4","D5 (en yüksek)"])
te["ulke_grubu"] = np.where(te.uk_mi==1,"Birleşik Krallık","Yurt dışı")

def ozet(g):
    y=g.hedef_net_gelir.to_numpy(); p=g.tahmin.to_numpy()
    return pd.Series({"n":len(g),"gercek_ort":y.mean(),"tahmin_ort":p.mean(),
                      "MAE":np.abs(p-y).mean(),"sapma":(p-y).mean(),
                      "sapma_%":100*(p.sum()-y.sum())/y.sum() if y.sum()!=0 else np.nan,
                      "aktif_%":100*(y>0).mean(),"gelir_payi_%":100*y.sum()/te.hedef_net_gelir.sum()})
seg_tab   = te.groupby("segment").apply(ozet).sort_values("gelir_payi_%",ascending=False)
dil_tab   = te.groupby("deger_dilimi",observed=True).apply(ozet)
ced_tab   = te.groupby("edinim_ceyrek").apply(ozet)
ulke_tab  = te.groupby("ulke_grubu").apply(ozet)
top_ulke  = te[te.uk_mi==0].groupby("ulke").apply(ozet).sort_values("n",ascending=False).head(8)
print("\n--- SEGMENT ---\n", seg_tab.round(1).to_string())
print("\n--- DEGER DILIMI ---\n", dil_tab.round(1).to_string())
print("\n--- EDINIM CEYREGI (kanal vekili) ---\n", ced_tab.round(1).to_string())
print("\n--- ULKE ---\n", ulke_tab.round(1).to_string())

# hata dagilimi
hist_y,hist_x = np.histogram(np.clip(te.hata,-3000,3000), bins=30)
# ozellik onemi (permutasyon, iki asamali regresor icin GB log model)
from sklearn.inspection import permutation_importance
pi = permutation_importance(gb, Xte, np.log1p(np.clip(yte,0,None)), n_repeats=8, random_state=7, scoring="r2")
imp = pd.Series(pi.importances_mean, index=FEAT).sort_values(ascending=False)
print("\n--- OZELLIK ONEMI (ilk 12) ---\n", imp.head(12).round(4).to_string())

# kumulatif yakalama egrisi (en iyi model + ideal + rastgele)
def egri(y,p):
    d=pd.DataFrame({"y":y,"p":p}).sort_values("p",ascending=False)
    return np.concatenate([[0],np.cumsum(d.y.values)/d.y.sum()])
lift = {"model":egri(yte,best).tolist(),"ideal":egri(yte,yte).tolist(),
        "bgnbd":egri(yte,pred["M1. BG/NBD + Gamma-Gamma"]).tolist(),
        "temel":egri(yte,te.gelir_son180g.to_numpy(float)).tolist()}

json.dump({"metrik":tab.to_dict("index"),"metrik99":tab99.to_dict("index"),
  "en_iyi":best_name,"kapsama80":kapsama,"kapsama90":kapsama90,"aralik_medyan_genislik":ort_genislik,"n_test":int(len(te)),"n_egitim":int(len(tr)),
  "par_bgnbd":dict(zip(["r","alpha","a","b"],par_b.tolist())),
  "par_gg":dict(zip(["p","q","gamma"],par_g.tolist())),
  "segment":seg_tab.to_dict("index"),"dilim":{str(k):v for k,v in dil_tab.to_dict("index").items()},
  "ceyrek":ced_tab.to_dict("index"),"ulke":ulke_tab.to_dict("index"),
  "top_ulke":top_ulke.to_dict("index"),"onem":imp.head(14).to_dict(),
  "hata_hist":{"sayi":hist_y.tolist(),"kenar":hist_x.tolist()},"lift":lift,
  "hedef_ozet":{k:float(v) for k,v in te.hedef_net_gelir.describe(percentiles=[.5,.9,.99]).items()},
  "egitim_aktif_%":float(100*tr.aktif_oldu.mean()),"test_aktif_%":float(100*te.aktif_oldu.mean()),
  "toplam_gercek":float(yte.sum()),"toplam_tahmin":float(best.sum()),
  "ust10_pay":float(100*np.sort(yte)[::-1][:int(.1*len(yte))].sum()/yte.sum()),
 }, open(OUT/"sonuc.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
te.to_pickle(OUT/"test_tahmin.pkl")
print("\nOK")
