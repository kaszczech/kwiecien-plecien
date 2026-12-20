"""Prosta skuteczność reguł: w ilu latach przysłowie się sprawdziło (bez statystyki).

Dla każdej reguły, każdej wybranej stacji (data/stacje_wybor.csv) i każdego roku 1966–2025:
  1. okna dat z rules.py (warunek, przewidywanie),
  2. czy warunek był spełniony (reguły bez warunku: każdy rok się liczy),
  3. f = udział dni okna przewidywania, w których przewidywanie się sprawdziło (0–1),
  4. rok „trafiony”, gdy f > 0,5 (sprawdziło się w ponad połowie dni okna; dla okna
     jednodniowego po prostu: sprawdziło się). Wyjątek: przewidywanie „cieplej/zimniej niż
     zwykle” na wiele dni (np. „łagodna zima”) oceniane na okresie jako całości – średnia
     anomalia okresu w tercylu średnich z 10 sąsiednich lat; f = 1 albo 0 (decyzja autora 2026-12-17).
Skuteczność = lata trafione / lata, w których przysłowie „zadziałało” (warunek spełniony).
Ocena statystyczna (METODOLOGIA rozdz. 9) – na później.

Zjawiska (reguly/slownik.toml) liczone na danych dobowych:
  zdarzenie   – próg na wartości dobowej,
  anomalia    – klasa tercylowa anomalii względem normy ruchomej (METODOLOGIA 3.7, 9.2):
                norma roku R = 3 harmoniczne dopasowane do 10 sąsiednich lat (bez R),
                granice tercyli z anomalii tych 10 lat w dniach ±15 wokół danego dnia roku,
  zmiana_wzgledem_poprzedzajacych – średnia anomalia okna minus średnia z N dni przed oknem,
                tercyl takich różnic dla okien tej samej długości w IV–VI w 10 sąsiednich latach,
  porownanie_okresow – rok trafiony, gdy miesiąc z przysłowia ma największe średnie |ΔTśr|.
Warunek na jednym terminie z kalendarza (np. Barbara, z tolerancją) – spełniony, jeśli spełnia
go którykolwiek dzień okna (METODOLOGIA 3.11). Warunek na dłuższym okresie (np. październik) –
średnia anomalia okresu względem tych samych średnich z 10 sąsiednich lat (METODOLOGIA 3.2).

Wyniki: data/skutecznosc/lata.csv (każdy rok – do sprawdzania ręcznego),
        data/skutecznosc/stacje.csv (reguła × stacja), data/skutecznosc/polska.csv.
Uruchomienie:  python skutecznosc.py [--przesuniecie DNI] [--tolerancja-przed DNI] [--tolerancja-po DNI]
"""
from __future__ import annotations

import argparse
import operator
import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

import imgw
import rules

ROOT = Path(__file__).parent
WYJSCIE = ROOT / "data" / "skutecznosc"
POCZATEK, KONIEC = date(1966, 1, 1), date(2025, 12, 31)
LATA = list(range(POCZATEK.year, KONIEC.year + 1))
LICZBA_SASIADOW = 10            # norma ruchoma: 10 sąsiednich lat (±5, na brzegach najbliższe)
HARMONICZNE = 3
DNI_TERCYLI = 15                # granice tercyli z dni ±15 wokół danego dnia roku
MIN_DANYCH_NORMY = 1000         # tyle dni z wartością potrzeba, żeby dopasować normę roku
MAX_BRAKOW = 0.10               # okno przewidywania: rok pomijany, gdy brakuje > 10% dni
PROG_TRAFIENIA = 0.5            # rok trafiony, gdy f > 0,5

OPERATORY = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq}
# wielkość ze słownika -> kolumna danych IMGW
KOLUMNY = {"tsr": "STD", "tmax": "TMAX", "tmin": "TMIN", "opad": "SMDB", "pokrywa": "PKSN",
           "zachmurzenie": "NOS"}
# zmienna grupy -> (wielkość, sposób podziału na klasy)
KLASY_GRUPY = {"temperatura": ("tsr", "tercyle"), "zachmurzenie": ("zachmurzenie", "tercyle"),
               "opad": ("opad", "suchy_mokry")}
PRZECIWNA = {"ponizej": "powyzej", "w_normie": "w_normie", "powyzej": "ponizej"}


def sasiedzi(rok: int, lata: list[int] | None = None) -> list[int]:
    """10 najbliższych lat z danych, bez samego roku (wewnątrz okresu: 5 przed i 5 po).
    'lata' – lata do wyboru, gdy nie każdy rok wchodzi w grę (np. zima 2025/26 wychodzi poza dane)."""
    lata = LATA if lata is None else lata
    return sorted(sorted((r for r in lata if r != rok), key=lambda r: (abs(r - rok), r))[:LICZBA_SASIADOW])


def dzien_roku(indeks: pd.DatetimeIndex) -> np.ndarray:
    """Dzień roku 1–365; 29 II dostaje numer 28 II."""
    d = indeks.day_of_year.to_numpy()
    return d - ((indeks.is_leap_year) & (d > 59)).astype(int)


# ------------------------------------------------------------------ dane jednej stacji

class Stacja:
    def __init__(self, nsp: str, nazwa: str, s_d: pd.DataFrame, s_d_t: pd.DataFrame):
        self.nsp, self.nazwa = nsp, nazwa
        idx = pd.date_range(POCZATEK, KONIEC, freq="D")
        d = s_d[s_d["NSP"] == nsp].set_index("data")
        t = s_d_t[s_d_t["NSP"] == nsp].set_index("data")
        self.dane = pd.DataFrame(index=idx)
        for wielkosc, kol in KOLUMNY.items():
            zrodlo = t if kol == "NOS" else d
            self.dane[wielkosc] = zrodlo[kol].reindex(idx)
        # Pokrywa śnieżna to obserwacja poranna: śnieg, który spadł w dniu D, widać w pokrywie
        # z rana D+1. Świeży śnieg dnia D = pokrywa(D+1) − pokrywa(D). Założenie do potwierdzenia
        # (doba obserwacyjna IMGW, METODOLOGIA 9.10).
        self.dane["snieg_swiezy"] = self.dane["pokrywa"].shift(-1) - self.dane["pokrywa"]
        self.dane["dtsr"] = self.dane["tsr"].diff().abs()
        self.doy = dzien_roku(idx)
        self.rok = idx.year.to_numpy()
        self._anomalie: dict[str, pd.Series] = {}
        self._tercyle: dict[str, dict[int, tuple[np.ndarray, np.ndarray]]] = {}
        self._klasy: dict[str, pd.Series] = {}
        self.roznice: dict[tuple, pd.Series] = {}   # cache dla zmiana_wzgledem_poprzedzajacych

    # --- norma ruchoma i anomalie
    def anomalie(self, wielkosc: str) -> pd.Series:
        if wielkosc not in self._anomalie:
            self._licz_anomalie(wielkosc)
        return self._anomalie[wielkosc]

    def _licz_anomalie(self, wielkosc: str) -> None:
        x = self.dane[wielkosc].to_numpy(dtype=float)
        kat = 2 * np.pi * self.doy / 365.0
        X = np.column_stack([np.ones_like(kat)] + [f(k * kat) for k in range(1, HARMONICZNE + 1)
                                                   for f in (np.cos, np.sin)])
        anom = np.full_like(x, np.nan)
        for r in LATA:
            uczace = np.isin(self.rok, sasiedzi(r)) & ~np.isnan(x)
            if uczace.sum() < MIN_DANYCH_NORMY:
                continue
            wsp, *_ = np.linalg.lstsq(X[uczace], x[uczace], rcond=None)
            w_roku = self.rok == r
            anom[w_roku] = x[w_roku] - X[w_roku] @ wsp
        self._anomalie[wielkosc] = pd.Series(anom, index=self.dane.index)

    def tercyle(self, wielkosc: str, rok: int) -> tuple[np.ndarray, np.ndarray]:
        """Granice tercyli anomalii dla każdego dnia roku 1–365 (indeks 0–364) w roku 'rok'."""
        cache = self._tercyle.setdefault(wielkosc, {})
        if rok not in cache:
            a = self.anomalie(wielkosc)
            bez_29 = ~((a.index.month == 2) & (a.index.day == 29))
            a = a[bez_29]
            tab = pd.DataFrame({"rok": a.index.year, "doy": self.doy[bez_29], "a": a.to_numpy()})
            macierz = tab.pivot(index="rok", columns="doy", values="a").reindex(index=sasiedzi(rok),
                                                                               columns=range(1, 366))
            m = macierz.to_numpy()
            okna = np.concatenate([np.roll(m, s, axis=1) for s in range(-DNI_TERCYLI, DNI_TERCYLI + 1)])
            with np.errstate(all="ignore"), warnings.catch_warnings():
                # dni bez żadnych danych w 10 sąsiednich latach (np. zachmurzenie po 2014 r.) -> NaN
                warnings.simplefilter("ignore", RuntimeWarning)
                q = np.nanquantile(okna, [1 / 3, 2 / 3], axis=0)
            cache[rok] = (q[0], q[1])
        return cache[rok]

    def klasy_dzienne(self, wielkosc: str, od: date, do: date) -> pd.Series:
        """Klasa tercylowa anomalii każdego dnia okna (NaN przy braku danych)."""
        if wielkosc not in self._klasy:
            a = self.anomalie(wielkosc).to_numpy()
            q1, q2 = np.full_like(a, np.nan), np.full_like(a, np.nan)
            for r in LATA:
                w_roku = self.rok == r
                g1, g2 = self.tercyle(wielkosc, r)
                q1[w_roku], q2[w_roku] = g1[self.doy[w_roku] - 1], g2[self.doy[w_roku] - 1]
            klasy = np.where(a < q1, "ponizej", np.where(a > q2, "powyzej", "w_normie")).astype(object)
            klasy[np.isnan(a) | np.isnan(q1)] = np.nan
            self._klasy[wielkosc] = pd.Series(klasy, index=self.dane.index, dtype=object)
        return self._klasy[wielkosc].loc[pd.Timestamp(od):pd.Timestamp(do)]


def klasa_wartosci(wartosc: float, odniesienie: list[float]) -> str | None:
    """Klasa tercylowa wartości względem wartości odniesienia (np. średnich z 10 sąsiednich lat)."""
    odn = [v for v in odniesienie if not np.isnan(v)]
    if np.isnan(wartosc) or len(odn) < LICZBA_SASIADOW // 2:
        return None
    q1, q2 = np.quantile(odn, [1 / 3, 2 / 3])
    return "ponizej" if wartosc < q1 else "powyzej" if wartosc > q2 else "w_normie"


# ------------------------------------------------------------------ zjawiska

class Ocena:
    def __init__(self, kal: rules.Kalendarz, slownik: dict):
        self.kal, self.slownik = kal, slownik
        self._okna_lat: dict[tuple, dict[int, tuple[date, date] | None]] = {}

    def zjawisko_dzienne(self, st: Stacja, klucz: str, od: date, do: date) -> pd.Series:
        """1.0 / 0.0 dla każdego dnia okna, NaN przy braku danych."""
        z = self.slownik["zjawisko"][klucz]
        if z["rodzaj"] == "zdarzenie":
            x = st.dane[z["wielkosc"]].loc[pd.Timestamp(od):pd.Timestamp(do)]
            return OPERATORY[z["operator"]](x, z["prog"]).astype(float).where(x.notna())
        if z["rodzaj"] == "anomalia":
            k = st.klasy_dzienne(z["wielkosc"], od, do)
            return (k == z["klasa"]).astype(float).where(k.notna())
        raise ValueError(f"zjawisko {klucz!r} ({z['rodzaj']}) nie jest oceniane dzień po dniu")

    def okno_w_roku(self, okno: dict, od: date, rok: int) -> tuple[date, date] | None:
        """To samo okno kalendarzowe, zaczynające się w roku 'rok' (np. zima XII 1980 – II 1981)."""
        return self.kal.okno(okno, date(rok, od.month, 1))

    def srednia_anomalia(self, st: Stacja, wielkosc: str, od: date, do: date) -> float:
        a = st.anomalie(wielkosc).loc[pd.Timestamp(od):pd.Timestamp(do)]
        return float(a.mean()) if a.notna().mean() >= 1 - MAX_BRAKOW else np.nan

    def klasa_okresu(self, st: Stacja, wielkosc: str, okno: dict, od: date, do: date) -> tuple[str | None, str]:
        """Okres jako całość (METODOLOGIA 3.2, decyzja autora 2026-12-17 dla przewidywań):
        średnia anomalia okresu, klasa tercylowa względem średnich z tego samego okresu
        w 10 sąsiednich latach (tylko lata, w których okres mieści się w danych)."""
        wartosc = self.srednia_anomalia(st, wielkosc, od, do)
        klucz = (okno["od"], okno["do"], od.month)
        if klucz not in self._okna_lat:
            self._okna_lat[klucz] = {r: self.okno_w_roku(okno, od, r) for r in LATA}
        okna = self._okna_lat[klucz]
        dostepne = [r for r, o in okna.items() if o and POCZATEK <= o[0] and o[1] <= KONIEC]
        odn = [self.srednia_anomalia(st, wielkosc, *okna[r]) for r in sasiedzi(od.year, dostepne)]
        k = klasa_wartosci(wartosc, odn)
        return k, f"średnia anomalia {wartosc:+.2f} → {k}"

    def warunek(self, st: Stacja, war: dict, okno: tuple[date, date]) -> tuple[bool | None, str, dict]:
        """(spełniony?, opis do kontroli, klasy grupy)."""
        od, do = okno
        if "grupa" in war:
            if od != do:
                raise ValueError("warunek grupy na wielu dniach – nieobsługiwany")
            klasy = {zm: self.klasa_grupy(st, zm, od, do).iloc[0]
                     for zm in self.slownik["grupa"][war["grupa"]]["zmienne"]}
            klasy = {zm: k for zm, k in klasy.items() if isinstance(k, str)}
            opis = ", ".join(f"{zm}={k}" for zm, k in klasy.items()) or "brak danych"
            return (True if klasy else None), opis, klasy
        z = self.slownik["zjawisko"][war["zjawisko"]]
        termin = self.kal.czy_przesuwany(war["okno"]["od"]) and self.kal.czy_przesuwany(war["okno"]["do"])
        if termin or z["rodzaj"] == "zdarzenie":
            dni = self.zjawisko_dzienne(st, war["zjawisko"], od, do)
            wart = st.dane[z["wielkosc"]].loc[pd.Timestamp(od):pd.Timestamp(do)]
            opis = " ".join(f"{d:%m-%d}:{v:g}" for d, v in wart.items())
            if (dni == 1).any():
                return True, opis, {}
            return (None if dni.isna().any() else False), opis, {}
        if z["rodzaj"] == "anomalia":
            k, opis = self.klasa_okresu(st, z["wielkosc"], war["okno"], od, do)
            return (None if k is None else k == z["klasa"]), opis, {}
        raise ValueError(f"warunek z rodzajem {z['rodzaj']!r} – nieobsługiwany")

    def klasa_grupy(self, st: Stacja, zmienna: str, od: date, do: date) -> pd.Series:
        wielkosc, sposob = KLASY_GRUPY[zmienna]
        if sposob == "tercyle":
            return st.klasy_dzienne(wielkosc, od, do)
        x = st.dane[wielkosc].loc[pd.Timestamp(od):pd.Timestamp(do)]
        return pd.Series(np.where(x >= 0.1, "z_opadem", "suchy"), index=x.index, dtype=object).where(x.notna())

    def przewidywanie(self, st: Stacja, pr: dict, okno: tuple[date, date], klasy_war: dict) -> tuple[float | None, str]:
        """(f = udział dni, w których przewidywanie się sprawdziło; opis)."""
        od, do = okno
        if "grupa" in pr:
            udzialy = {}
            for zm, k_war in klasy_war.items():
                k = self.klasa_grupy(st, zm, od, do)
                if k.isna().mean() > MAX_BRAKOW:
                    continue
                cel = k_war if pr["relacja"] == "taki_sam" else PRZECIWNA.get(k_war)
                udzialy[zm] = float((k[k.notna()] == cel).mean())
            if not udzialy:
                return None, "brak danych"
            return float(np.mean(list(udzialy.values()))), ", ".join(f"{z}={u:.2f}" for z, u in udzialy.items())
        z = self.slownik["zjawisko"][pr["zjawisko"]]
        if z["rodzaj"] == "zmiana_wzgledem_poprzedzajacych":
            return self.zmiana(st, z, od, do)
        if z["rodzaj"] == "porownanie_okresow":
            return self.porownanie(st, z, od, do)
        if z["rodzaj"] == "anomalia" and od != do:
            # np. „łagodna zima”: zima jako całość cieplejsza niż zwykle, nie dzień po dniu
            k, opis = self.klasa_okresu(st, z["wielkosc"], pr["okno"], od, do)
            return (None if k is None else float(k == z["klasa"])), opis
        dni =self.zjawisko_dzienne(st, pr["zjawisko"], od, do)
        if dni.isna().mean() > MAX_BRAKOW:
            return None, f"braki {dni.isna().sum()}/{len(dni)} dni"
        return float(dni.mean()), f"{int(dni.sum())}/{int(dni.notna().sum())} dni"

    def zmiana(self, st: Stacja, z: dict, od: date, do: date) -> tuple[float | None, str]:
        n_okna = (do - od).days + 1
        n_przed = z["dni_odniesienia"]
        klucz = (z["wielkosc"], n_okna, n_przed)
        if klucz not in st.roznice:
            a = st.anomalie(z["wielkosc"])
            # wartość w dniu s = średnia z okna s..s+n−1 minus średnia z n_przed dni przed s
            okno = a.rolling(n_okna, min_periods=n_okna).mean().shift(-(n_okna - 1))
            przed = a.rolling(n_przed, min_periods=int(np.ceil(n_przed * (1 - MAX_BRAKOW)))).mean().shift(1)
            st.roznice[klucz] = okno - przed
        roznice = st.roznice[klucz]
        wartosc = float(roznice.loc[pd.Timestamp(od)])
        # Odniesienie: wszystkie okna tej samej długości mieszczące się w IV–VI, 10 sąsiednich lat.
        odn = pd.concat([roznice.loc[pd.Timestamp(r, 4, 1):pd.Timestamp(r, 6, 30) - pd.Timedelta(days=n_okna - 1)]
                         for r in sasiedzi(od.year)]).dropna().to_numpy()
        if np.isnan(wartosc) or not len(odn):
            return None, "brak danych"
        q = np.quantile(odn, [1 / 3, 2 / 3])
        k = "ponizej" if wartosc < q[0] else "powyzej" if wartosc > q[1] else "w_normie"
        return float(k == z["klasa"]), f"zmiana {wartosc:+.2f} °C (tercyle {q[0]:+.2f}/{q[1]:+.2f}) → {k}"

    def porownanie(self, st: Stacja, z: dict, od: date, do: date) -> tuple[float | None, str]:
        x = st.dane[z["wielkosc"]].loc[pd.Timestamp(od.year, 1, 1):pd.Timestamp(od.year, 12, 31)]
        if x.isna().mean() > MAX_BRAKOW:
            return None, "brak danych"
        miesiace = x.groupby(x.index.month).mean()
        mies = od.month
        if od.month != do.month or od.day != 1:
            raise ValueError("porownanie_okresow obsługuje tylko pełny miesiąc")
        ranking = int((miesiace > miesiace[mies]).sum()) + 1
        return float(ranking == 1), f"miejsce {ranking}/12 (śr. {miesiace[mies]:.2f}, max {miesiace.max():.2f} w m. {miesiace.idxmax()})"


# ------------------------------------------------------------------ reguły

def ocen(reguly: list[dict], stacje: list[Stacja], ocena: Ocena) -> pd.DataFrame:
    kal = ocena.kal
    wiersze = []
    for st in stacje:
        print(f"  {st.nazwa}")
        for r in reguly:
            for nr, pr in enumerate(r["przewidywanie"], start=1):
                for rok in LATA:
                    w = {"regula": r["id"], "przewidywanie": nr, "NSP": st.nsp, "stacja": st.nazwa, "rok": rok}
                    war = r.get("warunek")
                    okno_w = kal.okno_warunku(war, date(rok, 1, 1)) if war else None
                    if war and okno_w is None:
                        continue
                    okno_p = (kal.okno(pr["okno"], okno_w[1], scisle_po=True) if war
                              else kal.okno(pr["okno"], date(rok, 1, 1)))
                    if okno_p is None:
                        continue  # np. Wielkanoc przed Zwiastowaniem (METODOLOGIA 3.9)
                    if okno_p[1] > KONIEC or (okno_w or okno_p)[0] < POCZATEK:
                        continue  # okno poza danymi
                    w["przewidywanie_od"], w["przewidywanie_do"] = okno_p
                    klasy = {}
                    if war:
                        w["warunek_od"], w["warunek_do"] = okno_w
                        spel, opis, klasy = ocena.warunek(st, war, okno_w)
                        w["warunek"], w["warunek_opis"] = spel, opis
                        if not spel:
                            wiersze.append(w)
                            continue
                    f, opis = ocena.przewidywanie(st, pr, okno_p, klasy)
                    w["f"], w["przewidywanie_opis"] = f, opis
                    w["trafiony"] = None if f is None else f > PROG_TRAFIENIA
                    wiersze.append(w)
    kol = ["regula", "przewidywanie", "NSP", "stacja", "rok", "warunek_od", "warunek_do", "warunek",
           "warunek_opis", "przewidywanie_od", "przewidywanie_do", "f", "trafiony", "przewidywanie_opis"]
    return pd.DataFrame(wiersze).reindex(columns=kol)


def podsumuj(lata: pd.DataFrame, po: list[str]) -> pd.DataFrame:
    def agreguj(g: pd.DataFrame) -> pd.Series:
        ocenione = g[g["trafiony"].notna()]
        n = len(ocenione)
        trafione = int(ocenione["trafiony"].astype(bool).sum())
        return pd.Series({
            "lata_w_danych": len(g),
            "lata_z_warunkiem": int((g["warunek"] == True).sum()) if g["warunek"].notna().any() else len(g),
            "lata_ocenione": n,
            "lata_trafione": trafione,
            "skutecznosc_proc": round(100 * trafione / n, 1) if n else np.nan,
            "sredni_udzial_dni_proc": round(100 * ocenione["f"].mean(), 1) if n else np.nan,
        })
    return lata.groupby(po, sort=False).apply(agreguj, include_groups=False).reset_index()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--przesuniecie", type=int, default=0, metavar="DNI")
    p.add_argument("--tolerancja-przed", type=int, default=0, metavar="DNI")
    p.add_argument("--tolerancja-po", type=int, default=0, metavar="DNI")
    p.add_argument("--stacje", nargs="*", metavar="NAZWA", help="tylko te stacje (np. do testów)")
    p.add_argument("--reguly", nargs="*", metavar="ID", help="tylko te reguły")
    args = p.parse_args()

    kal, slownik, reguly, przyslowia = rules.wczytaj(args.przesuniecie, args.tolerancja_przed, args.tolerancja_po)
    bledy = rules.waliduj(kal, slownik, reguly, przyslowia)
    if bledy:
        raise SystemExit("Błędy walidacji reguł – uruchom rules.py")
    if args.reguly:
        reguly = [r for r in reguly if r["id"] in args.reguly]

    wybor = pd.read_csv(ROOT / "data" / "stacje_wybor.csv", dtype={"NSP": str})
    wybor = wybor[wybor["wybrana"]]
    if args.stacje:
        wybor = wybor[wybor["nazwa"].isin([s.upper() for s in args.stacje])]
    print(f"Wczytywanie danych IMGW ({len(wybor)} stacji)…")
    dane = imgw.wczytaj()
    stacje = [Stacja(r.NSP, r.nazwa, dane["s_d"], dane["s_d_t"]) for r in wybor.itertuples()]

    print("Liczenie:")
    lata = ocen(reguly, stacje, Ocena(kal, slownik))
    stacje_tab = podsumuj(lata, ["regula", "przewidywanie", "NSP", "stacja"])
    polska = podsumuj(lata, ["regula", "przewidywanie"])

    WYJSCIE.mkdir(parents=True, exist_ok=True)
    sufiks = "" if kal.parametry_domyslne else f"_p{kal.przesuniecie}_tp{kal.tolerancja_przed}_tpo{kal.tolerancja_po}"
    if args.stacje or args.reguly:
        sufiks += "_wybrane"  # przebieg częściowy nie nadpisuje pełnych wyników
    for nazwa, df in (("lata", lata), ("stacje", stacje_tab), ("polska", polska)):
        df.to_csv(WYJSCIE / f"{nazwa}{sufiks}.csv", index=False, encoding="utf-8")
    pd.set_option("display.width", 200)
    print("\nCała Polska (wszystkie wybrane stacje razem):")
    print(polska.to_string(index=False))
    print(f"\nZapisano data/skutecznosc/*{sufiks}.csv")


if __name__ == "__main__":
    main()
