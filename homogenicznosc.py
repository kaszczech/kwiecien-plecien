"""Badanie homogeniczności dobowych danych synoptycznych IMGW-PIB (METODOLOGIA 7.4, HOMOGENICZNOSC.md).

Część A – pliki i metadane:
  - inwentarz stacji: kod (NSP), nazwy, numery plików, zakres dat, brakujące dni, kompletność,
  - dostępność zmiennych rok po roku (kiedy stacja przestała mierzyć np. zachmurzenie),
  - spójność: duplikaty dni, s_d (STD) vs s_d_t (TEMP), TMIN ≤ STD ≤ TMAX, wartości niemożliwe,
  - sposób zapisu w surowych plikach (kody statusów, miejsca po przecinku) rok po roku.

Część B – homogeniczność względna (serie roczne):
  - Tśr, Tmax, Tmin, suma opadu, dni z pokrywą śnieżną, zachmurzenie, wiatr,
  - seria odniesienia: 5 stacji o najwyższej korelacji przyrostów rok do roku, pokrywających
    ≥ 80% lat stacji badanej; anomalie sąsiadów liczone względem ich średniej z TYCH SAMYCH lat
    co stacja badana (inaczej ocieplenie i różne okresy działania stacji tworzą sztuczne skoki),
  - seria różnic (temperatura, zachmurzenie, wiatr) lub logarytmów ilorazów (opad, dni z pokrywą),
  - test SNHT (Alexandersson 1986) z podziałem binarnym (kolejne skoki w odcinkach ≥ 10 lat),
    wartość krytyczna 95% z symulacji Monte Carlo dla każdej długości odcinka.
  Test względny nie wykrywa zmian wspólnych dla wszystkich stacji – patrz część C.

Część C – zmiany w całej sieci (średnie roczne ze wszystkich stacji).

Wyniki: data/homogenicznosc/*.csv. Uruchomienie:  python homogenicznosc.py
"""
from __future__ import annotations

from calendar import isleap
from pathlib import Path

import numpy as np
import pandas as pd

import imgw

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "homogenicznosc"
ROK_OD, ROK_DO = 1966, 2025
MIN_KOMPLETNOSC_ROKU = 0.9   # rok wchodzi do serii rocznej, jeśli ma ≥ 90% dni z wartością
MIN_LAT_SERII = 20           # stacja testowana, jeśli ma ≥ 20 lat serii rocznej
MIN_POKRYCIE_SASIADA = 0.8   # sąsiad musi mieć dane w ≥ 80% lat stacji badanej
LICZBA_SASIADOW = 5
MIN_SASIADOW_W_ROKU = 2
MIN_ODCINEK = 10             # najkrótszy odcinek przy szukaniu kolejnych skoków (lata)
ALFA = 0.05
SYMULACJE = 20000
ZIARNO = 20261124            # stałe ziarno – wyniki powtarzalne

# zmienna: (plik, pole dobowe, agregat roczny, porównanie, jednostka, próg „duży skok”)
SERIE = {
    "tsr":      ("s_d", "STD", "mean", "roznica", "°C", 0.5),
    "tmax":     ("s_d", "TMAX", "mean", "roznica", "°C", 0.5),
    "tmin":     ("s_d", "TMIN", "mean", "roznica", "°C", 0.5),
    "opad":     ("s_d", "SMDB", "sum", "iloraz", "%", 10.0),
    "dni_pokr": ("s_d", "PKSN", "dni_pokrywy", "iloraz", "%", 20.0),
    "zachm":    ("s_d_t", "NOS", "mean", "roznica", "okt.", 0.5),
    "wiatr":    ("s_d_t", "FWS", "mean", "roznica", "m/s", 0.5),
}
# Zmiany lokalizacji z zachowaniem kodu znane z metadanych IMGW (Opis.txt, errata) – kontrola
# trafności testu: test powinien wskazać skok w pobliżu tych dat.
ZNANE_ZMIANY = {
    "354190160": ("2013-04-01", "Elbląg → Elbląg-Milejewo, inna lokalizacja"),
    "353150210": ("2015-01-01", "Resko → Resko-Smólsko, zmiana lokalizacji"),
    "354150100": ("2018-04-09", "Kołobrzeg → Kołobrzeg-Dźwirzyno, zmiana lokalizacji"),
}


def zakresy(lata: list[int]) -> str:
    """[1992, 1993, 1994, 2001] -> '1992–1994, 2001'"""
    if not lata:
        return ""
    wynik, start, prev = [], lata[0], lata[0]
    for r in lata[1:] + [None]:
        if r is not None and r == prev + 1:
            prev = r
            continue
        wynik.append(str(start) if start == prev else f"{start}–{prev}")
        if r is not None:
            start = prev = r
    return ", ".join(wynik)


# ------------------------------------------------------------------ część A

def numer_z_pliku(sciezka: str) -> str:
    zip_ = sciezka.split("/")[-2]           # np. 1966_1970/1966_1970_100_s.zip -> 1966_1970_100_s.zip
    return zip_.removesuffix("_s.zip").split("_")[-1]


def inwentarz(s: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    wiersze = []
    for nsp, g in s.groupby("NSP"):
        gt = t[t["NSP"] == nsp]
        dni = pd.date_range(g["data"].min(), g["data"].max())
        nazwy = g.groupby("POST")["data"].agg(["min", "max"]).sort_values("min")
        w = {
            "NSP": nsp,
            "nazwy_w_plikach": " | ".join(f"{n} ({r['min'].year}–{r['max'].year})" for n, r in nazwy.iterrows()),
            "numer_pliku": " | ".join(sorted({numer_z_pliku(p) for p in g["plik"]})),
            "od": g["data"].min().date(), "do": g["data"].max().date(),
            "dni_w_zakresie": len(dni), "brakujace_dni": len(dni) - g["data"].nunique(),
            "lat": g["data"].dt.year.nunique(),
        }
        for p in ("STD", "TMAX", "TMIN", "TMNG", "SMDB", "PKSN"):
            w[f"kompl_{p}"] = round(g[p].notna().mean(), 4)
        for p in ("NOS", "FWS"):
            w[f"kompl_{p}"] = round(gt[p].notna().mean(), 4) if len(gt) else 0.0
        w["s_d_t_do"] = gt["data"].max().date() if len(gt) else None
        wiersze.append(w)
    return pd.DataFrame(wiersze)


def dostepnosc(s: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    """Dla każdej stacji i zmiennej: lata z kompletnością < 90% (w zakresie działania stacji)."""
    wiersze = []
    for typ, df, pola in (("s_d", s, ["STD", "TMAX", "TMIN", "TMNG", "SMDB", "PKSN"]), ("s_d_t", t, ["NOS", "FWS"])):
        d = df.assign(rok=df["data"].dt.year)
        for pole in pola:
            kompl = d.groupby(["NSP", "rok"])[pole].apply(lambda x: x.notna().mean()).unstack("rok")
            for nsp, wiersz in kompl.iterrows():
                lata = wiersz.dropna()
                slabe = [int(r) for r, v in lata.items() if v < MIN_KOMPLETNOSC_ROKU]
                wiersze.append({"NSP": nsp, "zmienna": pole, "lat_w_pliku": len(lata),
                                "lat_ponizej_90proc": len(slabe), "ktore": zakresy(slabe)})
    return pd.DataFrame(wiersze)


def spojnosc(s: pd.DataFrame, t: pd.DataFrame, surowe_s: pd.DataFrame) -> dict[str, pd.DataFrame]:
    wynik = {}
    wynik["duplikaty_dni"] = s[s.duplicated(["NSP", "data"], keep=False)][["NSP", "POST", "data", "plik"]]

    m = s[["NSP", "POST", "data", "STD", "TMAX", "TMIN"]].merge(t[["NSP", "data", "TEMP"]], on=["NSP", "data"])
    m["STD_minus_TEMP"] = (m["STD"] - m["TEMP"]).round(2)
    bledy = []
    for nazwa, maska in {
        "|STD−TEMP| > 0.15 °C": m["STD_minus_TEMP"].abs() > 0.15,
    }.items():
        bledy.append(m[maska].assign(kontrola=nazwa))
    for nazwa, maska in {
        "TMIN > TMAX": s["TMIN"] > s["TMAX"],
        "STD < TMIN − 0.5 °C": s["STD"] < s["TMIN"] - 0.5,
        "STD > TMAX + 0.5 °C": s["STD"] > s["TMAX"] + 0.5,
        "opad < 0": s["SMDB"] < 0,
        "opad > 200 mm/dobę": s["SMDB"] > 200,
        "pokrywa < 0": s["PKSN"] < 0,
        "TMAX > 40 °C": s["TMAX"] > 40,
        "TMIN < −40 °C": s["TMIN"] < -40,
    }.items():
        bledy.append(s.loc[maska, ["NSP", "POST", "data", "STD", "TMAX", "TMIN", "SMDB", "PKSN"]].assign(kontrola=nazwa))
    wynik["kontrole_wartosci"] = pd.concat(bledy, ignore_index=True)

    sr = surowe_s.assign(rok=surowe_s["ROK"].astype(int))
    zapis = []
    for rok, g in sr.groupby("rok"):
        w = {"rok": rok}
        for pole in ("SMDB", "PKSN"):
            st = g["W" + pole]
            w[f"{pole}: wartość 0 + status 9"] = int(((g[pole].str.strip().isin(["0", ".0", "0.0"])) & (st == "9")).sum())
            w[f"{pole}: puste + status 9"] = int(((g[pole].str.strip() == "") & (st == "9")).sum())
            w[f"{pole}: status 8"] = int((st == "8").sum())
        v = g["STD"].str.strip()
        v = v[v != ""]
        w["STD: miejsca po przecinku"] = " ".join(map(str, sorted({len(x.split(".")[1]) if "." in x else 0 for x in v})))
        w["STD: zapis bez zera (.5)"] = int(v.str.match(r"^-?\.").sum())
        zapis.append(w)
    wynik["sposob_zapisu"] = pd.DataFrame(zapis)
    return wynik


# ------------------------------------------------------------------ część B

def serie_roczne(s: pd.DataFrame, t: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """{zmienna: DataFrame lata × stacje}; rok z kompletnością < 90% = NaN, suma skalowana do roku."""
    wynik = {}
    for nazwa, (plik, pole, agregat, *_r) in SERIE.items():
        df = (s if plik == "s_d" else t)[["NSP", "data", pole]].copy()
        df["rok"] = df["data"].dt.year
        df = df[(df["rok"] >= ROK_OD) & (df["rok"] <= ROK_DO)]
        if agregat == "dni_pokrywy":
            df["v"] = (df[pole] >= 1).astype(float).where(df[pole].notna())
            agregat = "sum"
        else:
            df["v"] = df[pole].astype(float)
        g = df.groupby(["rok", "NSP"])["v"]
        liczba = g.count()
        dni = np.array([366 if isleap(r) else 365 for r in liczba.index.get_level_values("rok")])
        kompl = liczba / dni
        wart = g.agg(agregat).astype(float)
        if agregat == "sum":
            wart = wart / kompl.where(kompl > 0)
        wart = wart.where(kompl >= MIN_KOMPLETNOSC_ROKU)
        wynik[nazwa] = wart.unstack("NSP").reindex(range(ROK_OD, ROK_DO + 1))
    return wynik


def snht(x: np.ndarray) -> tuple[float, int]:
    """SNHT dla jednego skoku: max_k [k·m1² + (n−k)·m2²] na standaryzowanym x.
    Zwraca (T_max, indeks pierwszego elementu po skoku)."""
    z = (x - x.mean()) / x.std(ddof=1)
    n = len(z)
    c = np.cumsum(z)
    k = np.arange(1, n)
    T = k * (c[:-1] / k) ** 2 + (n - k) * ((c[-1] - c[:-1]) / (n - k)) ** 2
    i = int(np.argmax(T))
    return float(T[i]), i + 1


class Krytyczne:
    """Wartości krytyczne SNHT (1−ALFA) z symulacji Monte Carlo szumu białego, z pamięcią."""

    def __init__(self) -> None:
        self.rng = np.random.default_rng(ZIARNO)
        self.cache: dict[int, float] = {}

    def __call__(self, n: int) -> float:
        if n not in self.cache:
            sym = self.rng.standard_normal((SYMULACJE, n))
            z = (sym - sym.mean(1, keepdims=True)) / sym.std(1, ddof=1, keepdims=True)
            c = np.cumsum(z, axis=1)
            k = np.arange(1, n)
            T = k * (c[:, :-1] / k) ** 2 + (n - k) * ((c[:, -1:] - c[:, :-1]) / (n - k)) ** 2
            self.cache[n] = float(np.quantile(T.max(axis=1), 1 - ALFA))
        return self.cache[n]


def skoki(d: pd.Series, kryt: Krytyczne) -> list[dict]:
    """Podział binarny: SNHT na całości, przy istotnym skoku – osobno na obu częściach."""
    if len(d) < 2 * MIN_ODCINEK:
        return []
    T, i = snht(d.values)
    Tk = kryt(len(d))
    if T <= Tk or i < MIN_ODCINEK // 2 or len(d) - i < MIN_ODCINEK // 2:
        return []
    przed, po = d.iloc[:i], d.iloc[i:]
    wynik = [{"rok_zmiany": int(d.index[i]), "T": round(T, 2), "T_kryt_95": round(Tk, 2),
              "odcinek": f"{d.index[0]}–{d.index[-1]}", "skok_surowy": float(po.mean() - przed.mean())}]
    return wynik + skoki(przed, kryt) + skoki(po, kryt)


def seria_roznic(tab: pd.DataFrame, nsp: str, rodzaj: str, korel: pd.DataFrame) -> tuple[pd.Series, list[str], float]:
    x = tab[nsp].dropna()
    lata = x.index
    pokrycie = tab.loc[lata].notna().mean()
    kandydaci = [c for c in tab.columns if c != nsp and pokrycie[c] >= MIN_POKRYCIE_SASIADA]
    r = korel.loc[kandydaci, nsp].dropna().sort_values(ascending=False)
    sasiedzi = list(r.index[:LICZBA_SASIADOW])
    if len(sasiedzi) < 3:
        return pd.Series(dtype=float), sasiedzi, float("nan")
    sas = tab.loc[lata, sasiedzi]
    if rodzaj == "iloraz":
        anom_sas = sas / sas.mean()
        anom_x = x / x.mean()
    else:
        anom_sas = sas - sas.mean()
        anom_x = x - x.mean()
    ref = anom_sas.mean(axis=1).where(anom_sas.notna().sum(axis=1) >= MIN_SASIADOW_W_ROKU)
    if rodzaj == "iloraz":
        q = anom_x / ref
        d = np.log(q.where(q > 0))
    else:
        d = anom_x - ref
    return d.dropna(), sasiedzi, float(r.iloc[:LICZBA_SASIADOW].mean())


def test_wzgledny(serie: dict[str, pd.DataFrame], nazwy: pd.Series) -> pd.DataFrame:
    kryt = Krytyczne()
    wyniki = []
    for nazwa, tab in serie.items():
        _, _, _, rodzaj, jedn, prog_duzy = SERIE[nazwa]
        korel = tab.diff().corr(min_periods=MIN_LAT_SERII)
        for nsp in tab.columns:
            if tab[nsp].notna().sum() < MIN_LAT_SERII:
                continue
            d, sasiedzi, r_sr = seria_roznic(tab, nsp, rodzaj, korel)
            if len(d) < MIN_LAT_SERII:
                continue
            znalezione = sorted(skoki(d, kryt), key=lambda w: w["rok_zmiany"])
            baza = {"zmienna": nazwa, "NSP": nsp, "NAZWA": nazwy.get(nsp), "lat": len(d),
                    "lata": f"{d.index.min()}–{d.index.max()}", "sasiedzi": " ".join(nazwy.get(x, x) for x in sasiedzi),
                    "korelacja_sasiadow": round(r_sr, 3), "odch_std_roznic": round(float(d.std()), 3),
                    "jednostka": jedn}
            if not znalezione:
                wyniki.append({**baza, "skokow": 0})
            for w in znalezione:
                skok = np.expm1(w.pop("skok_surowy")) * 100 if rodzaj == "iloraz" else w.pop("skok_surowy")
                wyniki.append({**baza, "skokow": len(znalezione), **w, "skok": round(float(skok), 3),
                               "wielkosc": "duży" if abs(skok) >= prog_duzy else
                                           ("umiarkowany" if abs(skok) >= prog_duzy / 2 else "mały")})
    df = pd.DataFrame(wyniki)
    df["znana_zmiana_IMGW"] = df["NSP"].map({k: f"{v[0]}: {v[1]}" for k, v in ZNANE_ZMIANY.items()})
    return df


# ------------------------------------------------------------------ część C

def zmiany_sieci(s: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    df = s.assign(rok=s["data"].dt.year,
                  std_minus_polowa=s["STD"] - (s["TMAX"] + s["TMIN"]) / 2,
                  dzien_z_opadem=(s["SMDB"] >= 0.1).astype(float).where(s["SMDB"].notna()),
                  opad_slad=(s["SMDB"] == 0).astype(float).where(s["SMDB"].notna()))
    tt = t.assign(rok=t["data"].dt.year)
    g, gt = df.groupby("rok"), tt.groupby("rok")
    return pd.DataFrame({
        "stacji": g["NSP"].nunique(),
        "STD_minus_(TMAX+TMIN)/2": g["std_minus_polowa"].mean().round(3),
        "brak_STD": g["STD"].apply(lambda x: x.isna().mean()).round(4),
        "brak_TMNG": g["TMNG"].apply(lambda x: x.isna().mean()).round(4),
        "brak_SMDB": g["SMDB"].apply(lambda x: x.isna().mean()).round(4),
        "brak_PKSN": g["PKSN"].apply(lambda x: x.isna().mean()).round(4),
        "udzial_dni_z_opadem": g["dzien_z_opadem"].mean().round(4),
        "stacji_s_d_t": gt["NSP"].nunique(),
        "brak_NOS": gt["NOS"].apply(lambda x: x.isna().mean()).round(4),
        "brak_FWS": gt["FWS"].apply(lambda x: x.isna().mean()).round(4),
        "zachm_sr": gt["NOS"].mean().round(3),
        "wiatr_sr": gt["FWS"].mean().round(3),
    }).reset_index()


# ------------------------------------------------------------------ main

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("Wczytywanie surowych plików…")
    surowe = imgw.wczytaj(surowe=True)
    s = imgw.interpretuj(surowe["s_d"], "s_d")
    t = imgw.interpretuj(surowe["s_d_t"], "s_d_t")
    print(f"  s_d: {len(s)} wierszy, s_d_t: {len(t)} wierszy, stacji: {s['NSP'].nunique()}")
    nazwy = s.sort_values("data").groupby("NSP")["POST"].last()

    inwentarz(s, t).to_csv(OUT / "inwentarz_stacji.csv", index=False, encoding="utf-8")
    dostepnosc(s, t).to_csv(OUT / "dostepnosc_zmiennych.csv", index=False, encoding="utf-8")
    for nazwa, df in spojnosc(s, t, surowe["s_d"]).items():
        df.to_csv(OUT / f"{nazwa}.csv", index=False, encoding="utf-8")
    zmiany_sieci(s, t).to_csv(OUT / "siec_roczne.csv", index=False, encoding="utf-8")

    test = test_wzgledny(serie_roczne(s, t), nazwy)
    test.to_csv(OUT / "test_snht.csv", index=False, encoding="utf-8")
    stacje = test.groupby(["zmienna", "NSP"])["skokow"].first().reset_index()
    print(stacje.groupby("zmienna")["skokow"].agg(stacji="size", z_jednym_lub_wiecej=lambda x: (x > 0).sum(),
                                                   skokow_razem="sum").to_string())
    print(f"Zapisano wyniki w {OUT}")


if __name__ == "__main__":
    main()
