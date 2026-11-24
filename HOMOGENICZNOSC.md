# Homogeniczność danych IMGW-PIB (synop, dobowe, 1966–2025)

Raport z badania danych przed oceną przysłów (METODOLOGIA 7.4). Data badania: 2026-11-24.
Wersja danych: `data/imgw_manifest.json` (1882 pliki, 53,8 MB, pobrane 2026-11-24).
Odtworzenie: `python fetch_imgw.py`, potem `python homogenicznosc.py` → `data/homogenicznosc/*.csv`.

**Najważniejsze wnioski**
1. Pliki są technicznie spójne: brak zdublowanych dni, tylko statusy „ ”, „8”, „9”, jeden format
   kolumn przez 60 lat. Od 2024 r. IMGW zmienił zapis „brak zjawiska” – wykryte i obsłużone.
2. **Nazwy stacji w plikach nie pokazują przeniesień.** Jedyne udokumentowane przeniesienia
   z zachowaniem kodu to Elbląg (2013), Resko (2014/2015) i Kołobrzeg (2018) – errata IMGW.
3. **Test statystyczny wykrywa skoki w większości serii temperatury, ale prawie wszystkie są
   małe** (mediana 0,15 °C dla Tśr). Duże skoki (≥ 0,5 °C) w Tśr: tylko Elbląg 2013 (−1,1 °C)
   i Płock 1978 (−0,5 °C).
4. **Wiatr jest mocno niejednorodny** (32 z 61 stacji ma duży skok ≥ 0,5 m/s) – reguły o wietrze
   wymagają szczególnej ostrożności.
5. **Zachmurzenie i wiatr (plik `s_d_t`) są publicznie dostępne tylko do 30.06.2024**, a od
   ok. 2014 r. stacje automatyczne przestają podawać zachmurzenie (w latach 2022–2024 brak
   w ok. 85% dni). Pokrywa śnieżna: braki na ok. 20 stacjach od 2014 r.

---

## 1. Zbiór stacji

67 kodów stacji (`NSP`); 54 mają dane w całym zakresie 1966–2025 (z lukami opisanymi niżej).
Pełna lista: `data/homogenicznosc/inwentarz_stacji.csv`.

| Stacja | Okres | Uwagi |
|---|---|---|
| Bydgoszcz | 1966 – VII 1982 | brak danych publicznych po 1982 |
| Gdańsk-Rębiechowo | 1966 – VII 1982 | koniec dzień przed startem Gdańska-Świbna |
| Gdańsk-Świbno | VIII 1982 – 2025 | **luka III 1992 – XII 2012** = dokładnie okres stacji Gdańsk-Port Północny |
| Gdańsk-Port Północny | 1987 – 2012 | |
| Przemyśl, Szczecinek, Ostrołęka | 1966 – 2000 | zakończone w 2000 r. |
| Piła | X 1970 – 2025 | |
| Kozienice | 1977 – 2025 | |
| Krosno | 1985 – 2025 | |
| Żarnowiec | 1986 – 1991 | |
| Zgorzelec | 2008 – 2010 | |
| Hala Gąsienicowa | 2019 – 2025 | |
| Zamość | 1966 – 2025 | **luka VIII 2000 – II 2015** |
| Resko-Smólsko | 1966 – XI 2025 | **luka I 2015 – X 2018** (okres przenosin), II–III 2023, VIII 2025 |
| Częstochowa | 1966 – 2025 | luka I 1994 – V 1998 |
| Mikołajki | 1966 – 2025 | luka V 1992 – XII 1993 |
| Koło | 1966 – IV 2025 | luka 2021–2022 |
| 21 stacji | | brak 23–24 X 2024 |

Stacje wysokogórskie (Kasprowy Wierch, Śnieżka, Hala Gąsienicowa) są w zbiorze; zgodnie
z decyzją autora żadna stacja nie jest wykluczana (METODOLOGIA 7.2).

## 2. Różnice między plikami

**Dwa typy plików dobowych.** `s_d` – temperatury, opad, śnieg, zjawiska; `s_d_t` – zachmurzenie,
wiatr, wilgotność, ciśnienie, średnia temperatura (`TEMP`). `s_d_t` kończy się na 30.06.2024
(w 2025 r. brak; potwierdza to `dobowe/UWAGA!.txt` IMGW).

**Paczki 5-letnie (1966–2000) i pliki roczne (2001–2025)** mają te same kolumny (64 w `s_d`,
22 w `s_d_t`). Nie ma zdublowanych dni (żaden dzień stacji nie występuje w dwóch plikach).

**Zmiana zapisu w 2024 r.** (`sposob_zapisu.csv`): do 2023 r. „brak zjawiska” = wartość `0`
ze statusem `9`; od 2024 r. = puste pole ze statusem `9`. Pierwsza wersja wczytywania traktowała
puste pole jako brak danych, co dawało w 2024–2025 fałszywie 76% dni z opadem i 90% braków
pokrywy. **Poprawione** w `imgw.py` (status 9 → 0 niezależnie od zapisu). Od 2024 r. nazwy są też
dopełniane spacjami (usuwane przy wczytywaniu).

**Średnia temperatura w dwóch plikach** (`STD` w `s_d`, `TEMP` w `s_d_t`) powinna być identyczna.
- Różnice o 0,1 °C (zaokrąglenie) – setki dni rocznie do 1985 r., potem pojedyncze.
- **636 dni z różnicą > 0,15 °C**, z czego 522 to **Kołobrzeg 2015–2017** (różnice do 2,3 °C) –
  okres przed przeniesieniem stacji (2018); prawdopodobnie dane z dwóch lokalizacji. Pozostałe:
  pojedyncze dni (Krosno, Sulejów, Olsztyn, Racibórz 2014–2017, Tarnów i Przemyśl 1996–2001).
- Do analizy używamy `STD` z `s_d` (plik pełny do 2025 r.); lista dni spornych:
  `kontrole_wartosci.csv`.

**Kontrole wartości** (`kontrole_wartosci.csv`):
- STD poza zakresem TMIN–TMAX (±0,5 °C): 1 dzień – Sandomierz 29.09.2016 (STD 10,4 °C przy
  TMIN 13,8 °C; `TEMP` = 17,1 °C) – błąd w `STD`.
- Opad > 200 mm/dobę: 1 dzień – Kasprowy Wierch (możliwy w Tatrach, do weryfikacji).
- TMIN > TMAX, ujemny opad lub pokrywa, temperatury poza ±40 °C: brak.

## 3. Nazwy, kody i przeniesienia stacji

- **Nazwy w plikach są niespójne**: Resko i Elbląg mają obecną nazwę (Resko-Smólsko,
  Elbląg-Milejewo) także w danych z 1966 r., a Katowice, Wrocław, Poznań, Łódź, Warszawa
  i Kołobrzeg mają nazwę zależną od pliku. Nazwy nie mogą służyć do wykrywania przeniesień.
- Kod stacji (`NSP`) i numer pliku są stałe przez cały okres dla każdej stacji.
- Udokumentowane przez IMGW (`Opis.txt`, errata) zmiany lokalizacji z zachowaniem kodu:
  **Elbląg → Elbląg-Milejewo (do 31.03.2013)**, **Resko → Resko-Smólsko (do 31.12.2014)**,
  **Kołobrzeg → Kołobrzeg-Dźwirzyno (do 8.04.2018)**. Zmiany nazw bez przeniesienia (od 2019 r.):
  Katowice-Muchowiec, Łódź-Lublinek, Poznań-Ławica, Warszawa-Okęcie, Wrocław-Strachowice.
- `lista_zmian.txt` IMGW to rejestr podmienionych plików, nie zawiera historii stacji.
  Oficjalne metadane stacji są według IMGW dostępne w Wydziale Inspekcji Sieci
  Hydrologiczno-Meteorologicznej – **do pozyskania**, jeśli będzie potrzebna pełna historia.

## 4. Dostępność zmiennych (`dostepnosc_zmiennych.csv`)

| Zmienna | Problem |
|---|---|
| Tśr, Tmax, Tmin, opad | kompletne (brak lat < 90% dni) |
| Temperatura przy gruncie | brak na Kasprowym Wierchu i Śnieżce |
| Pokrywa śnieżna | 21 stacji z latami < 90%, prawie zawsze od 2014 r. (automatyzacja); Lębork od 2010 |
| Zachmurzenie | od 2014 r. coraz więcej braków; 2022–2024: brak w ok. 85% dni (53 stacje z latami < 90%) |
| Wiatr | luki 1992–1995 (kilkanaście stacji), poza tym kompletny do VI 2024 |
| Zachmurzenie, wiatr | **brak po 30.06.2024** |

Skutek dla reguł: reguły z zachmurzeniem (grupa `pogoda_ogolna`: Katarzyna, Zwiastowanie) będą
na większości stacji testowane na latach 1966–2013/2020, nie do 2025 r.

## 5. Test statystyczny homogeniczności

**Metoda** (`homogenicznosc.py`, część B):
- serie roczne każdej stacji (rok liczony, jeśli ma ≥ 90% dni z wartością);
- seria odniesienia: 5 stacji o najwyższej korelacji przyrostów rok do roku, mających dane
  w ≥ 80% lat stacji badanej; anomalie liczone względem średnich z tych samych lat;
- seria różnic (temperatura, zachmurzenie, wiatr) lub logarytmów ilorazów (opad, dni z pokrywą)
  – wspólna pogoda i trend klimatyczny się znoszą, zostają zmiany na stacji;
- test SNHT (Alexandersson 1986) z podziałem binarnym (kolejne skoki w odcinkach ≥ 10 lat),
  wartości krytyczne 95% z 20 000 symulacji Monte Carlo.

**Sprawdzenie metody:**
- dane sztuczne: fałszywe alarmy 4–5% (zgodnie z założonym poziomem 5%); skok o 1 odch. std.
  wykrywany w 87% przypadków, ale rok skoku trafiony ±2 lata tylko w ok. 53% – **daty skoków są
  przybliżone**;
- znane przeniesienia: **Elbląg 2013 wykryty wyraźnie** (Tśr −1,1 °C, Tmax −1,7 °C,
  wiatr +1,05 m/s), **Kołobrzeg 2018 wykryty** (Tmax −0,38 °C, wiatr +1,74 m/s);
  **Resko 2015 nie wykryty w Tśr** – albo przeniesienie nie zmieniło temperatury, albo
  wykrycie utrudnia luka 2015–2018.

**Wyniki** (`test_snht.csv`; wielkość: duży ≥ 0,5 °C / 0,5 okt. / 0,5 m/s / 10% opadu /
20% dni z pokrywą, umiarkowany ≥ połowa tego progu):

| Zmienna | Stacji | Bez skoku | Ze skokiem dużym | Skoków: duże / umiark. / małe | Mediana \|skoku\| |
|---|---:|---:|---:|---|---:|
| Tśr | 62 | 11 | 2 | 2 / 14 / 75 | 0,15 °C |
| Tmax | 62 | 14 | 7 | 7 / 14 / 65 | 0,18 °C |
| Tmin | 62 | 15 | 3 | 3 / 29 / 48 | 0,24 °C |
| Opad (suma roczna) | 62 | 42 | 17 | 21 / 4 / 0 | 11,6% |
| Dni z pokrywą | 61 | 42 | 11 | 12 / 9 / 0 | 23,2% |
| Zachmurzenie | 61 | 14 | 2 | 3 / 17 / 71 | 0,14 okt. |
| Wiatr | 61 | 3 | 32 | 45 / 56 / 27 | 0,42 m/s |

Dlaczego tak dużo skoków temperatury: sąsiednie stacje są bardzo zgodne (mediana korelacji 0,987,
odch. std. serii różnic 0,13 °C), więc test wykrywa już przesunięcia rzędu 0,1–0,2 °C (wymiana
osłony lub czujnika, zmiana otoczenia). To typowe dla długich serii stacyjnych. Dla przysłów
takie skoki są małe: anomalie dobowe temperatury mają rozrzut kilku °C.

**Duże skoki:**
- Tśr: Elbląg-Milejewo 2013 (−1,09 °C), Płock 1978 (−0,52 °C).
- Tmax: Elbląg 2013 (−1,68), Lesko 1981 (−0,75), Lublin-Radawiec 1973 (−0,67), Płock 1978 (−0,56),
  Racibórz 1979 (−0,52), Terespol 1974 (+0,51), Śnieżka 2018 (−0,50 °C).
- Tmin: Łódź 2015 (−0,68), Ostrołęka 1988 (−0,55), Wrocław 2010 (+0,54 °C).
- Opad: 21 skoków 10–20%, m.in. Płock 2015 (−20%), Lębork 2013 (+20%), Gdańsk-Świbno 2013 (−19%,
  po luce 1992–2012), Tarnów 2018 (−16%).
- Dni z pokrywą: skupienie w latach 2014–2020 na stacjach górskich (Kasprowy +54%, Zakopane +41%,
  Śnieżka +31%, Lesko +34%) – zbiega się z automatyzacją; prawdopodobnie zmiana sposobu pomiaru
  pokrywy, do weryfikacji.
- Zachmurzenie: Sulejów 1974 (−1,16 okt.), Kętrzyn 1994 (+0,74) i 2010 (−0,73).
- Wiatr: 45 skoków ≥ 0,5 m/s, największe Kołobrzeg 2018 (+1,74), Śnieżka 2004/2009 (±1,6),
  Racibórz 1982 (+1,46), Ustka 1998 (+1,31) – wymiana lub przeniesienie wiatromierzy.

Pełna lista ze stacjami odniesienia: `data/homogenicznosc/test_snht.csv`.

## 6. Zmiany w całej sieci (`siec_roczne.csv`)

Test względny nie wykryje zmiany wprowadzonej jednocześnie na wszystkich stacjach. Średnie
ogólnokrajowe nie pokazują wyraźnego skoku w różnicy STD − (TMAX+TMIN)/2 (−0,08 do −0,27 °C,
zmienność z roku na rok) ani w udziale dni z opadem (37–55%). Średnia prędkość wiatru spada z ok.
3,5 m/s (1966–1995) do ok. 3,1–3,3 m/s (1996–2003) – może to być zmiana sieci albo rzeczywiste
osłabienie wiatru; bez niezależnego źródła (np. reanaliza ERA5) nie da się tego rozstrzygnąć.

## 7. Ograniczenia

- SNHT zakłada niezależne lata; autokorelacja serii zawyża liczbę wykryć.
- Wiele testów (62 stacje × 7 zmiennych × kolejne odcinki) – przy poziomie 5% część małych
  skoków to fałszywe alarmy.
- Stacje odniesienia też mogą mieć skoki; średnia z 5 stacji to łagodzi, ale nie usuwa.
- Serie roczne nie wykryją zmian sezonowych (np. tylko zimowych) ani zmian w rozkładzie dni
  (np. w liczbie dni ze słabym opadem) – do rozważenia na etapie analizy reguł.

## 8. Propozycja postępowania (do decyzji autora)

1. **Nie poprawiamy danych dobowych** (homogenizacja danych dobowych to osobny, duży problem
   i wprowadzałaby własne założenia).
2. **Duże skoki uwzględniamy w normie**: model normy stacji (krzywa sezonowa + trend) dostaje
   dodatkowy schodek w dacie dużego skoku, więc anomalie są liczone względem jednorodnego
   odcinka. Małe skoki pomijamy (są małe wobec rozrzutu anomalii dobowych).
3. **Analiza wrażliwości**: wyniki powtórzone bez odcinków z dużymi skokami (np. ±2 lata od skoku).
4. **Wiatr i zachmurzenie**: wyniki reguł opartych na tych zmiennych oznaczane jako mniej pewne;
   dla zachmurzenia raportowany faktyczny zakres lat na każdej stacji.
5. Lata bez danych (luki, `s_d_t` po VI 2024) – rok pomijany dla danej reguły i stacji,
   z odnotowaniem w raporcie (jak w METODOLOGIA 3.9).
