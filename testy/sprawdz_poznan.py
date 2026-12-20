"""Niezależne sprawdzenie wyników skutecznosc.py na surowych danych jednej stacji (Poznań).

Wszystko (norma ruchoma, sąsiednie lata, tercyle, warunki) jest tu policzone od nowa, celowo BEZ
importowania skutecznosc.py, i porównane rok po roku z data/skutecznosc/lata.csv.
Sprawdzane jest wszystkie 10 reguł pilotażu. Po dodaniu nowej reguły dopisz ją do REGULY.

Uruchamiać po każdej zmianie w skutecznosc.py (i po pełnym przebiegu skutecznosc.py).
Uruchomienie:  python testy/sprawdz_poznan.py     (kod wyjścia 1, gdy są różnice)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import imgw  # noqa: E402

NSP = "352160330"  # Poznań
LATA = range(1966, 2026)

lata = pd.read_csv(ROOT / "data/skutecznosc/lata.csv", dtype={"NSP": str})
lata = lata[lata["NSP"] == NSP]
dane = imgw.wczytaj()
dni = pd.date_range("1966-01-01", "2025-12-31")
s = dane["s_d"][dane["s_d"]["NSP"] == NSP].set_index("data").reindex(dni)
zachm = dane["s_d_t"][dane["s_d_t"]["NSP"] == NSP].set_index("data")["NOS"].reindex(dni).astype(float)
tsr = s["STD"].astype(float)
rok = s.index.year


def najblizsze(r: int, kandydaci) -> list[int]:
    return sorted((k for k in kandydaci if k != r), key=lambda k: (abs(k - r), k))[:10]


# --- norma ruchoma: 3 harmoniczne z 10 sąsiednich lat, równania normalne (skutecznosc.py: lstsq)
doy = np.array([pd.Timestamp(2001, d.month, 28 if (d.month, d.day) == (2, 29) else d.day).day_of_year
                for d in s.index])
kat = 2 * np.pi * doy / 365
X = np.column_stack([np.ones(len(kat))] + [f(k * kat) for k in (1, 2, 3) for f in (np.cos, np.sin)])


def licz_anomalie(x: pd.Series) -> pd.Series:
    wynik = pd.Series(np.nan, index=x.index)
    for r in LATA:
        m = np.isin(rok, najblizsze(r, LATA)) & x.notna().to_numpy()
        if m.sum() >= 1000:
            wsp = np.linalg.solve(X[m].T @ X[m], X[m].T @ x.to_numpy()[m])
            wynik[rok == r] = x[rok == r] - X[rok == r] @ wsp
    return wynik


anomalia = licz_anomalie(tsr)
anomalia_zachm = licz_anomalie(zachm)


def srednia(od, do) -> float:
    a = anomalia[od:do]
    return a.mean() if a.notna().mean() >= 0.9 else np.nan


def klasa(r: int, okresy: dict[int, float]) -> str:
    q1, q2 = np.quantile([okresy[k] for k in najblizsze(r, okresy)], [1 / 3, 2 / 3])
    return "ponizej" if okresy[r] < q1 else "powyzej" if okresy[r] > q2 else "w_normie"


zimy = {r: srednia(f"{r}-12-01", pd.Timestamp(r + 1, 3, 1) - pd.Timedelta(days=1)) for r in range(1966, 2025)}
pazdzierniki = {r: srednia(f"{r}-10-01", f"{r}-10-31") for r in LATA}
zmiennosc = tsr.diff().abs().groupby([rok, s.index.month]).mean()


def dz(kol: str, r: int, md: str) -> float:
    return s.loc[pd.Timestamp(f"{r}-{md}"), kol]


def wielkanoc(r: int) -> pd.Timestamp:
    """Algorytm Gaussa (rules.py używa innego zapisu computus)."""
    a, b, c = r % 19, r % 4, r % 7
    k = r // 100
    m = (15 - (13 + 8 * k) // 25 + k - k // 4) % 30
    n = (4 + k - k // 4) % 7
    d = (19 * a + m) % 30
    e = (2 * b + 4 * c + 6 * d + n) % 7
    dzien = 22 + d + e
    if (d == 29 and e == 6) or (d == 28 and e == 6 and (11 * m + 11) % 30 < 19):
        dzien -= 7
    return pd.Timestamp(r, 3, 1) + pd.Timedelta(days=dzien - 1)


nie_29_ii = ~((s.index.month == 2) & (s.index.day == 29))


def klasa_dnia(a: pd.Series, d: pd.Timestamp) -> str | None:
    """Tercyl dnia: anomalie 10 sąsiednich lat w dniach ±15 (kołowo w obrębie roku)."""
    nr = doy[s.index.get_loc(d)]
    odl = np.abs(doy - nr)
    odn = a[np.isin(rok, najblizsze(d.year, LATA)) & nie_29_ii & (np.minimum(odl, 365 - odl) <= 15)].dropna()
    if np.isnan(a[d]) or odn.empty:
        return None
    q1, q2 = np.quantile(odn, [1 / 3, 2 / 3])
    return "ponizej" if a[d] < q1 else "powyzej" if a[d] > q2 else "w_normie"


def klasa_opadu(d: pd.Timestamp) -> str | None:
    x = s.loc[d, "SMDB"]
    return None if np.isnan(x) else "z_opadem" if x >= 0.1 else "suchy"


def taki_sam(dzien: pd.Timestamp, okno: pd.DatetimeIndex) -> bool:
    """Średni (po zmiennych) udział dni okna w tej samej klasie co 'dzien' > 0,5."""
    udzialy = []
    for kl in (lambda d: klasa_dnia(anomalia, d), lambda d: klasa_dnia(anomalia_zachm, d), klasa_opadu):
        wzor, klasy = kl(dzien), [kl(d) for d in okno]
        znane = [k for k in klasy if k is not None]
        if wzor is not None and len(klasy) - len(znane) <= 0.1 * len(klasy):
            udzialy.append(np.mean([k == wzor for k in znane]))
    return bool(np.mean(udzialy) > 0.5)


def zalamanie(r: int) -> bool:
    """12–15 V: średnia anomalia okna minus średnia z 7 dni przed, w dolnym tercylu okien IV–VI."""
    def roznica(d: pd.Timestamp) -> float:
        i = s.index.get_loc(d)
        return anomalia.iloc[i:i + 4].mean(skipna=False) - anomalia.iloc[i - 7:i].mean(skipna=False)
    odn = [roznica(d) for k in najblizsze(r, LATA) for d in pd.date_range(f"{k}-04-01", f"{k}-06-27")]
    return roznica(pd.Timestamp(r, 5, 12)) < np.nanquantile(odn, 1 / 3)


# lata, w których Wielkanoc wypada po Zwiastowaniu
po_zwiastowaniu = [r for r in LATA if wielkanoc(r) > pd.Timestamp(r, 3, 25)]

# reguła -> (lata, warunek(r) lub None, trafienie(r))
REGULY = {
    "barbara_odwilz__boze_narodzenie_mroz":
        (LATA, lambda r: dz("STD", r, "12-04") > 0, lambda r: dz("TMAX", r, "12-25") < 0),
    "barbara_mroz__boze_narodzenie_odwilz":
        (LATA, lambda r: dz("TMAX", r, "12-04") < 0, lambda r: dz("STD", r, "12-25") > 0),
    "michal_deszcz__zima_lagodna":
        (zimy, lambda r: dz("SMDB", r, "09-29") >= 0.1, lambda r: klasa(r, zimy) == "powyzej"),
    "pazdziernik_cieply__zima_mrozna":
        (zimy, lambda r: klasa(r, pazdzierniki) == "powyzej", lambda r: klasa(r, zimy) == "ponizej"),
    "katarzyna__grudzien_taki_sam":
        (LATA, lambda r: True,
         lambda r: taki_sam(pd.Timestamp(r, 11, 25), pd.date_range(f"{r}-12-01", f"{r}-12-31"))),
    "zwiastowanie__wielkanoc_taki_sam":
        (po_zwiastowaniu, lambda r: True,
         lambda r: taki_sam(pd.Timestamp(r, 3, 25), pd.DatetimeIndex([wielkanoc(r)]))),
    "zimni_ogrodnicy":
        (LATA, None, zalamanie),
    "dorota_snieg":
        (LATA, None, lambda r: dz("PKSN", r, "02-07") - dz("PKSN", r, "02-06") >= 15),
    "grzegorz_koniec_zimy":
        (LATA, None, lambda r: (tsr[f"{r}-03-12":f"{r}-05-31"] > 0).mean() > 0.5),
    "kwiecien_plecien":
        (LATA, None, lambda r: zmiennosc[r].idxmax() == 4),
}

blad = False
for regula, (okres, warunek, trafienie) in REGULY.items():
    wyniki = lata[lata["regula"] == regula].set_index("rok")
    roznice, n_war, n_traf = [], 0, 0
    if set(wyniki.index) != set(okres):
        roznice.append(f"inny zestaw lat: {sorted(set(wyniki.index) ^ set(okres))}")
    for r in sorted(set(wyniki.index) & set(okres)):
        w = wyniki.loc[r]
        war = True if warunek is None else bool(warunek(r))
        if warunek is not None and str(w["warunek"]) != str(war):
            roznice.append(r)
            continue
        if war:
            traf = bool(trafienie(r))
            n_war, n_traf = n_war + 1, n_traf + traf
            if str(w["trafiony"]) != str(traf):
                roznice.append(r)
    blad |= bool(roznice)
    print(f"{'RÓŻNICE' if roznice else 'OK':8}{regula:40} lata {n_war:3}  trafione {n_traf:3}  {roznice or ''}")
sys.exit(1 if blad else 0)
