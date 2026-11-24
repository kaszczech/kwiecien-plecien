"""Wczytywanie surowych dobowych danych synoptycznych IMGW-PIB (pobranych przez fetch_imgw.py).

Format (pliki s_d_format.txt i s_d_t_format.txt z serwera IMGW, kopia w data/raw/imgw/):
- CSV bez nagłówka, separator ',', separator dziesiętny '.', kodowanie cp1250,
- kolumny jak w plikach "nagłówek" (s_d_nagłówek.csv, s_d_t_nagłówek.csv),
- po każdej wartości pomiarowej kolumna statusu W<pole>:
    "" = wartość zmierzona, "8" = brak pomiaru, "9" = brak zjawiska.
  Przy statusie "9" wartość oznacza zero zjawiska (np. opad 0 mm), przy "8" – brak danych.

Funkcja wczytaj() zwraca słownik {"s_d": DataFrame, "s_d_t": DataFrame} z kolumnami:
  NSP (kod stacji, tekst), POST (nazwa), data, pola pomiarowe (float, NaN gdy status "8"),
  statusy W<pole> (tekst), plik (ścieżka zip/csv – pochodzenie każdego wiersza).
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
SYNOP_DIR = ROOT / "data" / "raw" / "imgw" / "dobowe" / "synop"
KODOWANIE = "cp1250"

KOLUMNY = {
    "s_d": ("NSP,POST,ROK,MC,DZ,TMAX,WTMAX,TMIN,WTMIN,STD,WSTD,TMNG,WTMNG,SMDB,WSMDB,ROOP,PKSN,WPKSN,"
            "RWSN,WRWSN,USL,WUSL,DESZ,WDESZ,SNEG,WSNEG,DISN,WDISN,GRAD,WGRAD,MGLA,WMGLA,ZMGL,WZMGL,"
            "SADZ,WSADZ,GOLO,WGOLO,ZMNI,WZMNI,ZMWS,WZMWS,ZMET,WZMET,FF10,WFF10,FF15,WFF15,BRZA,WBRZA,"
            "ROSA,WROSA,SZRO,WSZRO,DZPS,WDZPS,DZBL,WDZBL,SGR,IZD,WIZD,IZG,WIZG,AKTN,WAKTN").split(","),
    "s_d_t": ("NSP,POST,ROK,MC,DZ,NOS,WNOS,FWS,WFWS,TEMP,WTEMP,CPW,WCPW,WLGS,WWLGS,PPPS,WPPPS,PPPM,WPPPM,"
              "WODZ,WWODZ,WONO,WWONO").split(","),
}
TEKSTOWE = {"NSP", "POST", "ROK", "MC", "DZ", "ROOP", "SGR"}


def pola_pomiarowe(typ: str) -> list[str]:
    k = KOLUMNY[typ]
    return [c for c in k if c not in TEKSTOWE and not (c.startswith("W") and c[1:] in k)]


def typ_pliku(nazwa: str) -> str:
    nazwa = Path(nazwa).name
    if nazwa.startswith("s_d_t_"):
        return "s_d_t"
    if nazwa.startswith("s_d_"):
        return "s_d"
    raise ValueError(f"Nieznany typ pliku: {nazwa}")


def czytaj_csv(tekst: str, typ: str) -> pd.DataFrame:
    kol = KOLUMNY[typ]
    df = pd.read_csv(io.StringIO(tekst), header=None, dtype=str, keep_default_na=False)
    if df.shape[1] != len(kol):
        raise ValueError(f"{typ}: {df.shape[1]} kolumn zamiast {len(kol)}")
    df.columns = kol
    return df


def wczytaj(katalog: Path = SYNOP_DIR, surowe: bool = False) -> dict[str, pd.DataFrame]:
    """Wczytuje wszystkie zip-y. surowe=True zwraca wartości jako tekst, bez interpretacji statusów."""
    czesci: dict[str, list[pd.DataFrame]] = {"s_d": [], "s_d_t": []}
    for z in sorted(katalog.rglob("*.zip")):
        with zipfile.ZipFile(z) as zf:
            for info in zf.infolist():
                typ = typ_pliku(info.filename)
                df = czytaj_csv(zf.read(info).decode(KODOWANIE), typ)
                df["plik"] = f"{z.relative_to(katalog).as_posix()}/{info.filename}"
                czesci[typ].append(df)
    wynik = {}
    for typ, lista in czesci.items():
        df = pd.concat(lista, ignore_index=True)
        if not surowe:
            df = interpretuj(df, typ)
        wynik[typ] = df
    return wynik


def interpretuj(df: pd.DataFrame, typ: str) -> pd.DataFrame:
    """Zamienia tekst na liczby z uwzględnieniem statusów.

    Status "8" (brak pomiaru) -> NaN. Status "9" (brak zjawiska) -> 0, także gdy pole jest puste:
    do 2023 r. IMGW zapisywał brak zjawiska jako wartość 0 ze statusem "9", od 2024 r. jako puste
    pole ze statusem "9" (zmiana formatu, dobowe/UWAGA!.txt). Bez tej reguły dni bez opadu i bez
    pokrywy z lat 2024–2025 byłyby błędnie brakami danych."""
    df = df.copy()
    df["POST"] = df["POST"].str.strip()
    df["data"] = pd.to_datetime(df["ROK"] + "-" + df["MC"] + "-" + df["DZ"], format="%Y-%m-%d")
    for pole in pola_pomiarowe(typ):
        wartosc = pd.to_numeric(df[pole].str.strip().replace("", np.nan))
        status = df.get("W" + pole)
        if status is not None:
            wartosc = wartosc.mask(status == "8")
            wartosc = wartosc.mask((status == "9") & wartosc.isna(), 0.0)
        df[pole] = wartosc
    return df.drop(columns=["ROK", "MC", "DZ"])
