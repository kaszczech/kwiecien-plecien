"""Pobiera dobowe dane synoptyczne IMGW-PIB (1966–2025) razem z plikami opisowymi.

Źródło: https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/
Pliki trafiają do data/raw/imgw/ (lustrzana struktura katalogów serwera, poza repozytorium).
Manifest data/imgw_manifest.json (w repozytorium) zapisuje dla każdego pliku: adres, rozmiar,
SHA-256, nagłówek Last-Modified serwera i czas pobrania – IMGW podmienia poprawione pliki,
więc manifest ustala, na której wersji danych powstały wyniki (METODOLOGIA 7.3).

Uruchomienie:
  python fetch_imgw.py              pobiera brakujące pliki (można przerwać i wznowić)
  python fetch_imgw.py --odswiez    pobiera wszystko od nowa i zgłasza pliki zmienione na serwerze
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
RAW_DIR = ROOT / "data" / "raw" / "imgw"
MANIFEST = ROOT / "data" / "imgw_manifest.json"

BASE = "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/"
SYNOP = "dobowe/synop/"
ROK_OD, ROK_DO = 1966, 2025

# Pliki opisowe: format, nagłówki, uwagi, lista zmian, wykaz stacji, mapa zawartości.
OPISOWE = [
    "Opis.txt",
    "UWAGA!.txt",
    "lista_zmian.txt",
    "wykaz_stacji.csv",
    "mapa_zawartosci_synop.pdf",
    "dobowe/UWAGA!.txt",
    SYNOP + "s_d_format.txt",
    SYNOP + "s_d_nagłówek.csv",
    SYNOP + "s_d_t_format.txt",
    SYNOP + "s_d_t_nagłówek.csv",
]

USER_AGENT = "przyslowia-pogodowe-research/0.1 (python-urllib)"
PAUZA = 0.3  # s między żądaniami – nie obciążamy serwera
PROBY = 4


def url(sciezka: str) -> str:
    return BASE + urllib.parse.quote(sciezka)


def pobierz(sciezka: str) -> tuple[bytes, str | None]:
    blad: Exception | None = None
    for proba in range(PROBY):
        try:
            req = urllib.request.Request(url(sciezka), headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as odp:
                return odp.read(), odp.headers.get("Last-Modified")
        except (urllib.error.URLError, TimeoutError) as e:
            blad = e
            time.sleep(2 ** proba * 2)
    raise RuntimeError(f"Nie udało się pobrać {sciezka}: {blad}")


def lista_katalogu(sciezka: str) -> list[str]:
    html = pobierz(sciezka)[0].decode("utf-8", "replace")
    nazwy = re.findall(r'href="([^"?/][^"?]*)"', html)
    return [urllib.parse.unquote(n) for n in nazwy]


def katalogi_lat() -> list[str]:
    wynik = []
    for nazwa in lista_katalogu(SYNOP):
        if not nazwa.endswith("/"):
            continue
        lata = [int(x) for x in nazwa.rstrip("/").split("_")]
        od, do = lata[0], lata[-1]
        if od <= ROK_DO and do >= ROK_OD:
            wynik.append(SYNOP + nazwa)
    return wynik


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--odswiez", action="store_true", help="pobierz ponownie wszystkie pliki")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    pliki: dict[str, dict] = manifest.get("pliki", {})

    katalogi = katalogi_lat()
    print(f"Katalogi lat: {katalogi[0]} … {katalogi[-1]} ({len(katalogi)})")
    do_pobrania = list(OPISOWE)
    for k in katalogi:
        zipy = [k + n for n in lista_katalogu(k) if n.endswith(".zip")]
        print(f"  {k}: {len(zipy)} plików zip")
        do_pobrania += zipy
        time.sleep(PAUZA)

    nowe = zmienione = pominiete = 0
    for i, sciezka in enumerate(do_pobrania, start=1):
        cel = RAW_DIR / sciezka
        wpis = pliki.get(sciezka)
        if (not args.odswiez and wpis and cel.exists()
                and hashlib.sha256(cel.read_bytes()).hexdigest() == wpis["sha256"]):
            pominiete += 1
            continue
        dane, last_modified = pobierz(sciezka)
        sha = hashlib.sha256(dane).hexdigest()
        if wpis and wpis["sha256"] != sha:
            zmienione += 1
            print(f"ZMIENIONY NA SERWERZE: {sciezka} (Last-Modified {wpis['last_modified']} -> {last_modified})")
        elif not wpis:
            nowe += 1
        cel.parent.mkdir(parents=True, exist_ok=True)
        cel.write_bytes(dane)
        pliki[sciezka] = {
            "url": url(sciezka),
            "rozmiar": len(dane),
            "sha256": sha,
            "last_modified": last_modified,
            "pobrano_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        if i % 100 == 0:
            print(f"  {i}/{len(do_pobrania)}")
            zapisz(manifest, pliki)  # zapis pośredni – przerwane pobieranie można wznowić
        time.sleep(PAUZA)

    nieobecne = sorted(set(pliki) - set(do_pobrania))
    if nieobecne:
        print(f"UWAGA: {len(nieobecne)} plików z manifestu nie ma już na serwerze, np. {nieobecne[:3]}")
    zapisz(manifest, pliki)
    rozmiar = sum(p["rozmiar"] for p in pliki.values())
    print(f"Gotowe: {len(do_pobrania)} plików ({rozmiar / 1e6:.1f} MB); nowe {nowe}, zmienione {zmienione}, "
          f"bez zmian {pominiete}. Manifest: {MANIFEST}")


def zapisz(manifest: dict, pliki: dict[str, dict]) -> None:
    manifest.update({
        "zrodlo": "IMGW-PIB, dane publiczne, dane meteorologiczne dobowe – synop",
        "baza_url": BASE,
        "zakres_lat": [ROK_OD, ROK_DO],
        "ostatnie_pobranie_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pliki": dict(sorted(pliki.items())),
    })
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
