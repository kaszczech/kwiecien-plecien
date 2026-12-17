"""Wybór stacji do analizy głównej (METODOLOGIA 7.5, decyzja autora 2026-12-17).

Kryteria (stacja odpada, jeśli spełnia którekolwiek z kryteriów 2–4):
  1. pełny okres: dane od 1966-01-01 do 2025-12-31 i nie więcej niż MAX_BRAKUJACYCH_DNI
     brakujących dni (dopuszczona tylko awaria całej sieci 23–24 X 2024),
  2. udokumentowane przez IMGW przeniesienie stacji (homogenicznosc.ZNANE_ZMIANY),
  3. duży skok średniej temperatury (Tśr, ≥ 0,5 °C) w teście SNHT – prawdopodobne
     nieudokumentowane przeniesienie (test_snht.csv),
  4. stacja szczytowa (wysokogórska) – skrajne warunki.
Stacje nadmorskie zostają (decyzja autora).

Wejście: data/homogenicznosc/inwentarz_stacji.csv, test_snht.csv (z homogenicznosc.py).
Wyjście: data/stacje_wybor.csv – wszystkie stacje z decyzją i powodem.
Uruchomienie:  python wybor_stacji.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from homogenicznosc import ZNANE_ZMIANY

ROOT = Path(__file__).parent
HOMOG = ROOT / "data" / "homogenicznosc"
WYJSCIE = ROOT / "data" / "stacje_wybor.csv"

OKRES_OD, OKRES_DO = "1966-01-01", "2025-12-31"
MAX_BRAKUJACYCH_DNI = 2
ZMIENNA_SKOKU = "tsr"
# Stacje szczytowe: obserwatoria na szczytach gór, warunki nieporównywalne z resztą sieci.
# Zakopane i stacje pogórza zostają (decyzja autora: „tylko szczyty”).
STACJE_SZCZYTOWE = {
    "349190650": "Kasprowy Wierch – szczyt w Tatrach",
    "350150510": "Śnieżka – szczyt w Karkonoszach",
}


def wybierz() -> pd.DataFrame:
    inw = pd.read_csv(HOMOG / "inwentarz_stacji.csv", dtype={"NSP": str})
    snht = pd.read_csv(HOMOG / "test_snht.csv", dtype={"NSP": str})
    duze = snht[(snht["zmienna"] == ZMIENNA_SKOKU) & (snht["wielkosc"] == "duży")]
    skok = (duze.assign(opis=lambda d: d["rok_zmiany"].astype(int).astype(str) + " ("
                        + d["skok"].map(lambda x: f"{x:+.2f}") + " °C)")
            .groupby("NSP")["opis"].agg(", ".join))

    wiersze = []
    for r in inw.itertuples(index=False):
        powody = []
        if r.od != OKRES_OD or r.do != OKRES_DO or r.brakujace_dni > MAX_BRAKUJACYCH_DNI:
            powody.append(f"niepełny okres ({r.od} – {r.do}, brakujących dni: {r.brakujace_dni})")
        if r.NSP in ZNANE_ZMIANY:
            data, opis = ZNANE_ZMIANY[r.NSP]
            powody.append(f"przeniesienie wg IMGW {data}: {opis}")
        if r.NSP in skok.index:
            powody.append(f"duży skok Tśr w SNHT: {skok[r.NSP]}")
        if r.NSP in STACJE_SZCZYTOWE:
            powody.append(f"stacja szczytowa: {STACJE_SZCZYTOWE[r.NSP]}")
        wiersze.append({
            "NSP": r.NSP,
            "nazwa": r.nazwy_w_plikach.split(" (")[0],
            "nazwy_w_plikach": r.nazwy_w_plikach,
            "wybrana": not powody,
            "powod_odrzucenia": "; ".join(powody),
        })
    return pd.DataFrame(wiersze)


def main() -> None:
    df = wybierz()
    df.to_csv(WYJSCIE, index=False, encoding="utf-8")
    print(f"Stacji: {len(df)}, wybranych: {int(df['wybrana'].sum())}  → {WYJSCIE.relative_to(ROOT)}")
    for r in df[~df["wybrana"]].itertuples(index=False):
        print(f"  odpada {r.nazwa}: {r.powod_odrzucenia}")


if __name__ == "__main__":
    main()
