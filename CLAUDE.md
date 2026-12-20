# Kontekst projektu – przysłowia pogodowe (repo `kwiecien-plecien`)

Plik dla osoby lub asystenta, który zaczyna pracę bez znajomości historii projektu (np. na innym
komputerze). Claude Code wczytuje go automatycznie. **Stan na 2026-12-20.**
Aktualizuj sekcje „Gdzie jesteśmy” i „Otwarte decyzje” po każdym większym etapie.

## O co chodzi

Sprawdzamy, czy polskie przysłowia pogodowe zgadzają się z danymi pomiarowymi IMGW. Przysłowia
z Wikisłownika są zamieniane na formalne reguły (warunek → przewidywanie), a reguły oceniane na
danych dobowych 1966–2025, osobno dla każdej stacji i osobno dla całej Polski.

To poważna analiza naukowa: wyniki mają być odtwarzalne i bez błędów.

Gdzie czego szukać:
- `README.md` – instalacja, uruchamianie, struktura plików;
- `METODOLOGIA.md` – wszystkie decyzje z datą i uzasadnieniem (najważniejszy dokument);
- `HOMOGENICZNOSC.md` – jakość danych IMGW;
- `reguly/*.toml` – terminy, słownik zjawisk, reguły.

## Zasady pracy (ustalone z autorem)

**Merytoryka**
- Każdą decyzję zapisuj w `METODOLOGIA.md`: data, powód, odrzucone warianty. Decyzje o interpretacji
  przysłów podejmuje autor; asystent proponuje i pyta, a nie rozstrzyga po cichu.
- Każdą zmianę liczenia sprawdź niezależnie na surowych danych (`testy/sprawdz_poznan.py`).
- Reguły nie poprawiamy dlatego, że wynik się nie podoba. Zmianę sposobu liczenia po zobaczeniu
  wyników oznacz jako „zmiana po wynikach” i podaj oba wyniki (METODOLOGIA 9 i 10.3).
- Sama skuteczność nie mówi, czy przysłowie działa: trzeba ją porównać z tym, co daje sam klimat.

**Git**
- Nie commituj propozycji, które są jeszcze w dyskusji – dopiero po akceptacji autora.
- Nie pushuj bez wyraźnej prośby autora. Praca idzie na gałęzi `main`.
- Repo jest **publiczne**: żadnych danych prywatnych ani haseł. Surowe dane IMGW (`data/raw/`)
  zostają poza repo.

**Komunikacja**
- Po polsku, prosto, na przykładach z liczbami. Pierwsza wersja planu statystycznego została
  odrzucona m.in. dlatego, że była niezrozumiała.
- Kolejność ustalona przez autora: najpierw działające liczenie prostej skuteczności, statystyka później.

## Gdzie jesteśmy

| Etap | Stan |
|---|---|
| 1064 przysłowia pobrane, 232 pogodowe sklasyfikowane | gotowe |
| Reguły: pilotaż 10 reguł = 22 z 178 przysłów (bez odłożonych kategorii urodzaj i przyroda) | gotowe, częściowo przejrzane |
| Dane IMGW 1966–2025, homogeniczność, wybór 44 z 67 stacji | gotowe |
| Norma ruchoma (10 sąsiednich lat) i prosta skuteczność (`skutecznosc.py`) | gotowe |
| Ocena statystyczna (METODOLOGIA 9) | plan w wersji 2, **odłożona**, nic nie zaimplementowane |
| Pozostałe 156 przysłów jako reguły | do zrobienia |

### Wyniki prostej skuteczności, cała Polska (44 stacje)

| Reguła | Lata ocenione | Trafione | Skuteczność | Min–max po stacjach |
|---|---:|---:|---:|---|
| `barbara_odwilz__boze_narodzenie_mroz` | 1629 | 494 | 30,3% | 13–52% |
| `barbara_mroz__boze_narodzenie_odwilz` | 537 | 291 | 54,2% | 33–80% (tylko 3–22 lat na stację) |
| `katarzyna__grudzien_taki_sam` | 2640 | 428 | 16,2% | 7–27% |
| `michal_deszcz__zima_lagodna` | 1090 | 355 | 32,6% | 23–44% |
| `pazdziernik_cieply__zima_mrozna` | 981 | 377 | 38,4% | 26–52% |
| `zwiastowanie__wielkanoc_taki_sam` | 2595 | 950 | 36,6% | 22–46% |
| `dorota_snieg` | 2570 | 6 | 0,2% | 0–7% |
| `zimni_ogrodnicy` | 2639 | 965 | 36,6% | 28–43% |
| `grzegorz_koniec_zimy` | 2640 | 2640 | 100% | 100% |
| `kwiecien_plecien` | 2640 | 271 | 10,3% | 2–18% |

„Lata” to stacjo-lata (stacja × rok). Stacje nie są niezależne, bo pogoda jest podobna w całym kraju.

Jak to czytać (wstępnie, **bez testów istotności**):
- Zjawiska oparte na tercylach (łagodna i mroźna zima, załamanie u zimnych ogrodników) z samego
  przypadku wychodzą w ok. 1/3 lat. Michał jest więc na poziomie przypadku, a październik
  i zimni ogrodnicy trochę nad nim.
- Grzegorz ma 100%, bo test jest za łatwy: wiosną i tak robi się ciepło.
- Kwiecień nie jest najzmienniejszym miesiącem; w Poznaniu najczęściej wygrywają styczeń i grudzień.

## Otwarte decyzje autora

1. **Katarzyna:** czy grudzień oceniać jako całość (jak zimę), czy nadal dzień po dniu (teraz: ponad
   połowa dni). Trudność: opad ma dla dnia dwie klasy (suchy / z opadem), a dla miesiąca trzeba by
   porównać sumę opadu z innymi grudniami.
2. **Grzegorz:** propozycja zamiany na test terminu trwałego przejścia temperatury przez 0 °C
   (METODOLOGIA 9.7).
3. **Przegląd reguł pilotażu:** autor przejrzał zimnych ogrodników, Dorotę i kwiecień. Zostają:
   Barbara ×2, Katarzyna, Michał, październik, Zwiastowanie, Grzegorz.
4. **Plan oceny statystycznej** (METODOLOGIA 9): wersja 2 niezaakceptowana, do powrotu później.
5. **Skoki Tmax/Tmin, opadu i pokrywy** na wybranych stacjach (HOMOGENICZNOSC.md rozdz. 8).

## Do wyjaśnienia w źródłach

- Doba obserwacyjna IMGW: czy opad i pokrywa pod datą D dotyczą dnia D, czy okresu od rana D do
  rana D+1. Teraz zakładamy, że pokrywa to obserwacja poranna (świeży śnieg D = pokrywa D+1 − D).
- Kryterium „intensywne opady śniegu” (15 cm / 24 h) w aktualnym dokumencie na imgw.pl.
- Warunki korzystania z danych IMGW przed publikacją wyników.

## Proponowane następne kroki

1. Decyzja o Katarzynie, potem przegląd pozostałych reguł pilotażu.
2. Formalizacja kolejnych przysłów w `reguly/reguly.toml` (najpierw warunkowe – jest ich 104).
3. Dopiero potem statystyka z rozdziału 9 METODOLOGII.

## Pułapki techniczne

- Dane wczytuj tylko przez `imgw.wczytaj()`. Status „9” znaczy brak zjawiska, czyli 0 (od 2024 r.
  pole jest puste), a „8” znaczy brak pomiaru, czyli NaN. Surowe pliki mają kodowanie cp1250.
- Temperatura średnia to `STD` z pliku `s_d`. `TEMP` z `s_d_t` kończy się w VI 2024. Zachmurzenie
  (`NOS`) zanika od ok. 2014 r., więc Katarzyna i Zwiastowanie mają potem mniej zmiennych.
- Konsola Windows psuje polskie znaki: uruchamiaj `python -X utf8 skrypt.py`.
- `skutecznosc.py` z opcją `--stacje` lub `--reguly` zapisuje pliki z końcówką `_wybrane` i nie
  nadpisuje pełnych wyników. Nie commituj tych plików.
- `rules.py` przy każdym uruchomieniu zapisuje od nowa `data/reguly_przeglad.xlsx`, więc git może
  pokazać zmianę, choć treść jest ta sama. Ręczne uwagi w arkuszach przeglądu są przenoszone.
- `fetch_imgw.py` zapisuje `data/imgw_manifest.json` (m.in. daty pobrania). Napis „ZMIENIONY NA
  SERWERZE” znaczy, że IMGW poprawiło dane i wyniki mogą się różnić od zapisanych w repo.
- `rules.py` sprawdza okna dla lat 1951–2025, a `skutecznosc.py` liczy lata 1966–2025.
- Zima 2025/26 wykracza poza dane, dlatego reguły o zimie mają 59 lat, a nie 60.
