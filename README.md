# Przysłowia pogodowe

Czy polskie przysłowia pogodowe sprawdzają się w rzeczywistych danych meteorologicznych?
Projekt zamienia przysłowia na formalne, sprawdzalne reguły i porównuje je z danymi
z ostatnich dziesięcioleci.

Wszystkie decyzje metodologiczne (klasyfikacja, interpretacja ludowych określeń, okna czasowe,
norma klimatyczna) są opisane w [METODOLOGIA.md](METODOLOGIA.md).

## Etapy

| Etap | Stan |
|------|------|
| 1. Pobranie przysłów z Wikisłownika | gotowe (1064 hasła) |
| 2. Wybór i klasyfikacja przysłów pogodowych | gotowe (232, przejrzane) |
| 3. Formalizacja reguł | pilotaż: 10 reguł / 22 przysłowia |
| 4. Dane meteorologiczne (IMGW-PIB synop, 1966–2025) | pobrane, homogeniczność zbadana ([HOMOGENICZNOSC.md](HOMOGENICZNOSC.md)), wybrane 44 stacje |
| 4a. Plan oceny reguł (przed analizą) | zapisany, do akceptacji (METODOLOGIA rozdz. 9) |
| 4b. Norma klimatyczna i anomalie | do zrobienia |
| 5. Weryfikacja reguł | do zrobienia |

## Struktura

```
fetch_proverbs.py            pobiera Kategoria:Polskie przysłowia (MediaWiki API)
select_weather_proverbs.py   ręczna klasyfikacja + walidacja względem źródła
export_review.py             arkusz do przeglądu klasyfikacji (data/przeglad.xlsx)
rules.py                     walidacja reguł, liczba dni, moc, eksport do przeglądu
reguly/kalendarz.toml        terminy (święta) ze źródłem daty
reguly/slownik.toml          mierzalne zjawiska + ludowe określenia z uzasadnieniem
reguly/reguly.toml           reguły
fetch_imgw.py                pobiera dane dobowe synop IMGW-PIB do data/raw/imgw/ (poza repo)
imgw.py                      wczytywanie danych IMGW (statusy, zmiany formatu)
homogenicznosc.py            badanie homogeniczności → data/homogenicznosc/
wybor_stacji.py              wybór stacji do analizy głównej → data/stacje_wybor.csv
data/                        pobrane dane, wyniki klasyfikacji, arkusze przeglądu,
                             imgw_manifest.json (wersja danych IMGW: adresy, SHA-256, daty)
```

## Uruchomienie

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe rules.py
```

Opcje `rules.py`:
- `--rok 2024`: konkretne daty okien każdej reguły w danym roku,
- `--przesuniecie -2`: wszystkie terminy przysłów (święta) 2 dni wcześniej (zakres ±30),
  bez zmiany granic miesięcy i pór roku – patrz METODOLOGIA 3.10,
- `--tolerancja-przed 0 --tolerancja-po 1`: warunek sprawdzany w dniu święta i dzień po nim;
  wystarczy, że pasuje którykolwiek dzień (zakres 0–7) – patrz METODOLOGIA 3.11.

Pełne odtworzenie od zera (kolejno): `fetch_proverbs.py` → `select_weather_proverbs.py` →
`export_review.py` → `rules.py`. Uwaga: `fetch_proverbs.py` pobiera aktualny stan Wikisłownika,
który mógł się zmienić od daty zapisanej w `data/pobranie_meta.json`.

Dane meteorologiczne: `python fetch_imgw.py` (ok. 54 MB, kilkanaście minut), potem
`python homogenicznosc.py` i `python wybor_stacji.py`. Wersję danych użytą w analizie zapisuje `data/imgw_manifest.json`.

## Licencja danych

Teksty przysłów pochodzą z [Wikisłownika](https://pl.wiktionary.org/wiki/Kategoria:Polskie_przys%C5%82owia)
i są dostępne na licencji [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.pl).
Każde hasło w `data/` ma link do źródła i numer rewizji (`lastrevid`).

Dane meteorologiczne: **Źródłem danych jest Instytut Meteorologii i Gospodarki Wodnej –
Państwowy Instytut Badawczy (IMGW-PIB)**, https://danepubliczne.imgw.pl/. Dane zostały
przetworzone. Dokładne warunki korzystania – do sprawdzenia przed publikacją wyników.
