# Metodologia – przysłowia pogodowe

Dziennik decyzji metodologicznych. Każda decyzja ma datę i uzasadnienie, żeby analizę dało się
odtworzyć i ocenić.

## 1. Źródło przysłów

- Źródło: pl.wiktionary.org, `Kategoria:Polskie przysłowia`, pobrane przez MediaWiki API
  (`fetch_proverbs.py`). Data pobrania i numery rewizji haseł: `data/pobranie_meta.json`,
  `data/przyslowia_wszystkie.json` (`lastrevid`).
- Wynik: 1064 hasła (tylko przestrzeń główna, bez stron „Aneks:”).

## 2. Selekcja i klasyfikacja (2026-11-23)

Ręczna klasyfikacja wszystkich 1064 haseł (`select_weather_proverbs.py`), przejrzana przez autora
projektu (`data/przeglad.xlsx`), bez poprawek.

| Kategoria  | Liczba | Znaczenie |
|------------|-------:|-----------|
| warunkowe  | 104 | JEŚLI pogoda w terminie A, TO pogoda w terminie B |
| dzien      | 22  | pogoda w konkretnym dniu (dniach), bez warunku |
| od_dnia    | 36  | od danego dnia zmienia się pora roku / pogoda |
| okres      | 16  | cały miesiąc lub okres, bez konkretnego dnia |
| urodzaj    | 27  | pogoda → plony; **odłożone** (nietestowalne danymi pogodowymi) |
| przyroda   | 27  | zwierzęta/rośliny jako znak; **odłożone** (wymaga danych fenologicznych) |
| pominięte  | 832 | bez związku z pogodą; 42 przypadki graniczne mają zapisany powód |

## 3. Reguły (2026-11-23)

### 3.1 Grupowanie wariantów
Warianty przysłowia o **identycznym znaczeniu** (te same terminy, te same zjawiska, ten sam kierunek)
tworzą jedną regułę. Warianty różniące się terminem lub kierunkiem to **osobne reguły**
(np. „Barbara po wodzie → Boże Narodzenie po lodzie” i „Barbara po lodzie → Boże Narodzenie
po wodzie”). Dzięki temu jedna myśl nie liczy się wielokrotnie w statystyce.

Wyjątek (decyzja autora, 2026-11-24): warianty opisujące **to samo zjawisko** różniące się jedynie
zakresem dni lub akcentem mogą zostać połączone, jeśli autor tak zdecyduje; decyzja jest wtedy
zapisana w `uwagi` reguły i w rozdz. 6 (np. zimni ogrodnicy).

### 3.2 Czego dotyczy przewidywanie: każdego dnia czy całego okresu
Przewidywanie reguły to stwierdzenie o **każdym dniu** okna przewidywania, osobno dla każdej
zmiennej (temperatura, opad, pokrywa śnieżna, wiatr, zachmurzenie, burza).

Warunek obejmujący więcej niż jeden dzień (np. „październik ciepło trzyma”) jest oceniany na
**wartości zagregowanej okna** (średnia / suma okresu względem normy tego okresu).

**Zmiana (decyzja autora, 2026-12-17): przewidywanie „cieplej / zimniej niż zwykle” na wiele dni
dotyczy okresu jako całości, nie każdego dnia.** „Łagodna zima” = średnia anomalia temperatury
XII–II w górnym tercylu średnich z tej samej pory w 10 sąsiednich latach; „mroźna zima” – w dolnym
tercylu. Tak samo jak warunek okresu (akapit wyżej). Powód: pierwsze liczenie „ponad połowa dni
zimy powyżej normy” dawało trafienie bardzo rzadko nawet w zimach łagodnych jako całość, bo
w każdej zimie są dni chłodne – a przysłowie mówi o zimie, nie o każdym dniu. Sąsiednie lata
wybierane są tylko spośród lat, w których cała zima mieści się w danych (zima 2025/26 wypada).
Pozostałe przewidywania wielodniowe (Katarzyna – grudzień „taki” jak dzień; Grzegorz – dni od
12 III) są na razie nadal oceniane dzień po dniu. Jest to zmiana po wynikach – oba wyniki w 10.3.

### 3.3 Moc reguły
`moc = 1 / liczba dni okna przewidywania` (liczy się okno, którego dotyczy przewidywanie,
nie okno warunku). Moc służy **wyłącznie do szeregowania** reguł dotyczących tego samego dnia
i tej samej zmiennej; nie jest wagą w obliczeniach.

### 3.4 Remisy i wiele reguł na ten sam dzień
**Żadna reguła nie jest wykluczana.** Wszystkie reguły aktywne dla danego dnia są zachowywane
i raportowane – mogą się wzajemnie wzmacniać albo sobie przeczyć. Sposób łączenia
(np. wybór po mocy) zostanie ustalony później, po przygotowaniu wszystkich reguł.

### 3.5 Okna czasowe
- Pory roku meteorologiczne: zima XII–II, wiosna III–V, lato VI–VIII, jesień IX–XI.
- Miesiąc = rzeczywista liczba dni (luty 28/29), rok = 365 dni.
- Święto = jeden dzień (np. Boże Narodzenie = 25 XII).
- Święta ruchome (Wielkanoc) – data liczona osobno dla każdego roku (kalendarz gregoriański).
- Okno przewidywania to **pierwsze wystąpienie** danego okresu zaczynające się w dniu warunku
  lub po nim (np. Michał 29 IX → najbliższa zima XII–II).
- Reguły „od dnia” bez podanego końca: okno trwa **do końca bieżącej pory roku meteorologicznej**.

### 3.6 Słownik pojęć
Każde ludowe określenie („po wodzie”, „słota”, „łagodna zima”) jest przypisane do mierzalnego
zjawiska z uzasadnieniem (`reguly/slownik.toml`). Tam, gdzie to możliwe, używane są definicje
klimatologiczne IMGW (dzień mroźny, przymrozek, dzień z opadem, pokrywa śnieżna).

### 3.7 Norma klimatyczna i anomalie
- **Norma ruchoma (decyzja autora, 2026-12-17):**
  - dla roku R normę liczymy z 10 sąsiednich lat (R−5…R−1 i R+1…R+5), bez samego roku R;
  - na brzegach okresu danych bierzemy 10 najbliższych lat (szczegóły w 9.2);
  - norma ruchoma zastępuje pierwotny plan (stała norma WMO 1991–2020 plus usuwanie trendu),
    bo sama usuwa wpływ zmiany klimatu: każdy rok porównujemy z klimatem jego czasów;
  - norma stała 1991–2020 zostaje jako analiza wrażliwości (9.9).
- **Anomalie w trzech klasach (tercyle):** poniżej normy, w normie, powyżej normy.
  - Granice tercyli wyznaczamy z tych samych 10 lat i z dni ±15 wokół danego dnia roku, czyli
    z ok. 310 wartości. Sam jeden dzień kalendarzowy z 10 lat to za mało.
  - Punktem odniesienia w ocenie reguł nie jest stałe 33%, tylko trafność samego klimatu
    z sąsiednich lat albo dni (rozdz. 9).
- Norma dobowa = **wygładzona krzywa sezonowa** (np. kilka harmonicznych), a nie surowa średnia
  z danego dnia kalendarzowego. Powód: przysłowia typu „dzień” twierdzą, że konkretne dni są
  nietypowe (zimni ogrodnicy). Gdyby norma była liczona osobno dla 12 V, ewentualny chłodny
  epizod wszedłby do normy tego dnia i test stałby się tautologią. Szczegóły – na etapie danych.

### 3.8 Twierdzenia o klimacie
Część przysłów nie mówi o konkretnym roku, tylko o klimacie („kwiecień plecień” = kwiecień jest
zmienniejszy niż inne miesiące). Porównanie z normą samego kwietnia byłoby tautologią, więc są
one testowane raz, na całym zbiorze, przez porównanie okresów (rodzaj `porownanie_okresow`).
Nie dają rekomendacji na konkretne dni i nie biorą udziału w szeregowaniu po mocy.

### 3.9 Lata, w których reguła nie ma sensu
Jeśli okno przewidywania wypadałoby przed oknem warunku (np. Wielkanoc przed 25 III dla
„jakie Zwiastowanie, takie Zmartwychwstanie”), rok jest pomijany dla tej reguły i odnotowany
w raporcie (`rules.py`).

### 3.10 Przesunięcie terminów (parametr, 2026-11-24)
Część przysłów może pochodzić z kalendarza juliańskiego (rozdz. 5), w którym święta wypadały
10–13 dni później niż w gregoriańskim. Dlatego przesunięcie terminów jest **parametrem analizy**
(`rules.py --przesuniecie DNI`, zakres ±30 dni, **domyślnie 0**). Decyzja autora (2026-12-17):
analiza główna zawsze z przesunięciem 0; parametr używamy tylko w razie potrzeby, przede wszystkim
do hipotezy juliańskiej. „Dzień czy dwa przed/po święcie” obsługuje **tolerancja** (3.11), nie
przesunięcie – tolerancja poszerza tylko dzień warunku, a przesunięcie przenosi całe przysłowie
(warunek i przewidywanie). Zakres ±30 to tylko górna granica bezpieczeństwa (dalej zmieniałaby się
pora roku); przesunięcia ponad ±13 dni mogą służyć jako kontrola, czy trafność zależy od dnia święta,
czy tylko od pory roku.
- przesuwane są **wszystkie terminy z kalendarza** (`kalendarz.toml`: święta stałe i ruchome),
  w warunku i w przewidywaniu o tyle samo – zachowany jest odstęp między nimi;
- **nie** są przesuwane granice miesięcy i pór roku („MM-DD”, „MM-koniec”, „koniec_pory_roku”):
  „grudzień” czy „zima” to okresy klimatyczne, a nie dni przysłowia;
- pora roku dla „koniec_pory_roku” wynika z daty **nieprzesuniętej** (Grzegorz −13 dni = 27 II,
  ale okno nadal trwa do końca wiosny, 31 V);
- przesunięty termin może przejść przez Nowy Rok (Boże Narodzenie +10 = 4 I).

Wynik główny raportujemy dla przesunięcia 0. Inne przesunięcia służą analizie wrażliwości: czy
trafność przysłowia zależy od dokładnego dnia. Uwaga: przeszukanie wielu przesunięć i wybór
najlepszego to wielokrotne testowanie – raportujemy cały profil (trafność dla każdego przesunięcia),
nie tylko maksimum, a ewentualny wybór najlepszego przesunięcia wymaga korekty istotności.

### 3.11 Tolerancja okna warunku (parametr, 2026-11-24)
Nie zawsze wiadomo, czy przysłowie mówi dokładnie o dniu święta, czy o „okolicy” (np. dzień
św. Barbary i dzień po nim). Dlatego okno warunku można rozszerzyć parametrami
`--tolerancja-przed DNI` i `--tolerancja-po DNI` (0–7, domyślnie 0):
- rozszerzane są tylko te końce okna warunku, które są terminami z kalendarza (Barbara po=1
  → 4–5 XII); warunki-miesiące (październik) i okna przewidywania – **nie**;
- najpierw stosowane jest przesunięcie (3.10), potem tolerancja;
- warunek progowy lub tercylowy jest **spełniony, jeśli spełnia go którykolwiek dzień** okna
  z tolerancją. To jest równoważne „bierzemy najlepiej pasujący dzień”: najlepiej pasujący dzień
  spełnia warunek wtedy i tylko wtedy, gdy spełnia go którykolwiek dzień;
- to wyjątek od zasady agregacji z 3.2: tolerancja wyraża niepewność, **który** dzień jest
  właściwy, a nie twierdzenie o całym okresie;
- warunki „jaki X, taki Y” (grupa, stan dowolny) **nie podlegają tolerancji** – zawsze tylko dzień
  święta (decyzja autora, 2026-11-24). Powód: nie ma czego dopasować, a wybór „najlepiej pasującego
  dnia” musiałby patrzeć na wynik przewidywania, co zawyżałoby trafność. Odrzucona alternatywa:
  stan warunku = wartość zagregowana z okna z tolerancją;
- lata, w których okno przewidywania zaczyna się w oknie warunku z tolerancją lub przed nim,
  są pomijane (3.9). (Zwiastowanie to reguła „jaki X, taki Y”, więc tolerancja go nie zmienia.)

Wpływ na ocenę: szerszy warunek jest spełniony w większej liczbie lat. Miara (9.3) porównuje
lata z warunkiem i bez niego, więc samo poszerzenie okna nie zawyża wyniku. Zawyżałby go dopiero
wybór tej tolerancji, przy której wynik wychodzi najlepiej. Jak przy przesunięciu: wynik główny dla tolerancji 0, inne wartości jako profil
wrażliwości, bez wybierania najlepszej bez korekty na wielokrotne testowanie.

## 4. Implementacja reguł

- `reguly/kalendarz.toml` – terminy ze źródłem daty,
- `reguly/slownik.toml` – zjawiska mierzalne + ludowe określenia z uzasadnieniem i pewnością,
- `reguly/reguly.toml` – reguły,
- `rules.py` – walidacja (m.in. czy każdy wariant istnieje w źródle i ma zgodną kategorię,
  czy każde ludowe określenie faktycznie występuje w tekście wariantu, czy wariant nie jest
  w dwóch regułach), liczba dni i moc, eksport do `data/reguly_przeglad.xlsx`.
- **Trend klimatyczny**: rozwiązany normą ruchomą (3.7, 9.2) – ocieplenie nie tworzy fałszywych
  korelacji, bo każdy rok porównujemy z sąsiednimi latami.

## 5. Otwarte kwestie

- Kalendarz juliański: część przysłów może pochodzić sprzed reformy gregoriańskiej (1582),
  więc daty mogą być przesunięte o ok. 10 dni (od 1700 r. o 11, od 1900 r. o 13). Narzędzie:
  parametr przesunięcia (rozdz. 3.10); zakres przesunięć do analizy – do ustalenia.
- Potwierdzenie kryterium „intensywne opady śniegu” w aktualnym dokumencie IMGW-PIB (rozdz. 6.2).
- Świeżo spadły śnieg: pliki dobowe synop nie mają takiej kolumny, więc liczymy przyrost pokrywy
  (10.1). Do potwierdzenia zostaje doba obserwacyjna (9.10).
- Katarzyna: czy grudzień „taki jak dzień św. Katarzyny” oceniać dzień po dniu (teraz), czy jako
  cały miesiąc, tak jak zimę (3.2). Przy ocenie miesiąca trzeba ustalić klasę opadu: dzień ma dwie
  klasy (suchy / z opadem), a miesiąc wymagałby porównania sumy opadu z innymi grudniami.
- Grzegorz: propozycja testu terminu przejścia przez 0 °C (9.7).

## 7. Dane meteorologiczne (2026-11-24)

### 7.1 Źródło
- IMGW-PIB, dane publiczne: dane dobowe ze stacji synoptycznych (`dobowe/synop`, pliki `s_d`
  i `s_d_t`), https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/
- Zakres: **1966–2025** (60 lat; najwcześniejsze publiczne dane synop to 1966). Norma ruchoma
  (3.7) potrzebuje 10 lat wokół każdego roku, co ten zakres zapewnia; norma stała 1991–2020
  (analiza wrażliwości) też się w nim mieści.
- Rozważone i odrzucone jako źródło główne: E-OBS (siatka – wygładza pojedyncze dni), ECA&D
  (dostęp do polskich stacji zależy od zgody IMGW), ERA5 (reanaliza, nie pomiar – ewentualnie
  do kontroli), IMGW `klimat` (dłuższy, od 1951, ale bez części zmiennych i z obserwatorów
  niezawodowych).
- Licencja: na razie źródło podawane jako „IMGW-PIB” (decyzja autora); dokładne warunki
  korzystania do sprawdzenia przed publikacją wyników.

### 7.2 Jedna stacja = jedna analiza
Każda reguła jest oceniana **osobno dla każdej stacji** –
jak prognoza dla regionu. Dzięki temu można zbadać regionalność: reguła może nie działać
w skali kraju, a działać dobrze na konkretnej stacji. Uwaga na wielokrotne testowanie: przy
~70 stacjach część wyników „dobrych” pojawi się przypadkiem – ocena regionalności musi to
uwzględniać (korekta istotności, spójność przestrzenna sąsiednich stacji). Pierwotnie (2026-11-24)
zakładano analizę wszystkich stacji; po badaniu homogeniczności analiza główna obejmuje
wybrane stacje (7.5).

### 7.3 Przechowywanie
Surowe pliki zip – `data/raw/imgw/` (poza repozytorium, `.gitignore`). Do repozytorium trafia
skrypt pobierania i manifest (adres, rozmiar, SHA-256, data modyfikacji na serwerze, data
pobrania). IMGW poprawia dane i podmienia pliki (`lista_zmian.txt`), więc manifest pozwala
stwierdzić, na jakiej wersji danych powstały wyniki.

### 7.4 Homogeniczność
Do zbadania dla każdej stacji: zmiany kodu i nazwy stacji, przeniesienia (metadane IMGW,
`Opis.txt`), różnice między plikami (`s_d` / `s_d_t`, paczki 5-letnie / roczne, zmiany formatu),
luki i nagłe skoki w seriach. Wyniki – rozdz. 8.

### 7.5 Wybór stacji do analizy głównej (decyzja autora, 2026-12-17)
Na razie analizujemy tylko stacje o pełnej, jednorodnej serii w zwykłych warunkach
(`wybor_stacji.py` → `data/stacje_wybor.csv`, każda stacja z decyzją i powodem). Stacja odpada, gdy:
1. **nie ma pełnego okresu** 1966-01-01 – 2025-12-31; dopuszczalne są tylko 2 brakujące dni
   (awaria całej sieci 23–24 X 2024). Odpadają m.in. Częstochowa, Zamość, Mikołajki, Koło,
   Gdańsk-Świbno, Krosno, Kozienice, Piła i stacje zamknięte przed 2025 r.;
2. **była przeniesiona wg IMGW**: Elbląg (2013), Kołobrzeg (2018), Resko (2014/15);
3. **ma duży skok średniej temperatury** (Tśr ≥ 0,5 °C w SNHT) – prawdopodobne
   nieudokumentowane przeniesienie: Płock (1978);
4. **jest stacją szczytową**: Kasprowy Wierch, Śnieżka. Zakopane i stacje pogórza zostają.

Stacje nadmorskie (Świnoujście, Ustka, Łeba, Hel) **zostają** – autor rozważał ich wyłączenie,
ale zdecydował je zachować. Wynik: **44 z 67 stacji**.

Zostające zastrzeżenia (`test_snht.csv`): duże skoki Tmax lub Tmin na stacjach wybranych
(Lesko, Lublin, Racibórz, Terespol – Tmax 1973–81; Wrocław, Łódź – Tmin 2010/2015), skoki
w opadzie i dniach z pokrywą śnieżną, niepełna pokrywa śnieżna na części stacji (np. Lębork 73%
dni). Reguły korzystające z tych zmiennych wymagają analizy wrażliwości. Stacje odrzucone mogą
wrócić w analizie uzupełniającej (np. odcinki przed/po przeniesieniu).

## 8. Homogeniczność – wyniki (2026-11-24)

Pełny raport: `HOMOGENICZNOSC.md` (skrypt `homogenicznosc.py`, wyniki `data/homogenicznosc/`).
Skrót:
- pliki technicznie spójne; zmiana zapisu „brak zjawiska” od 2024 r. obsłużona w `imgw.py`;
- nazwy stacji w plikach nie pokazują przeniesień; udokumentowane przeniesienia: Elbląg 2013,
  Resko 2014/15, Kołobrzeg 2018;
- skoki temperatury na większości stacji, ale prawie wszystkie małe (mediana 0,15 °C);
  duże w Tśr tylko Elbląg 2013 i Płock 1978; wiatr mocno niejednorodny;
- zachmurzenie i wiatr publicznie tylko do VI 2024, zachmurzenie zanika od ok. 2014 r.
  (automatyzacja);
- Tśr z pliku `s_d` (`STD`) jest zmienną podstawową (pełny zakres do 2025 r.).
Sposób uwzględnienia skoków: stacje z przeniesieniem lub dużym skokiem Tśr są wyłączone
z analizy głównej (7.5). Postępowanie z pozostałymi skokami (Tmax/Tmin, opad, pokrywa) –
propozycja w `HOMOGENICZNOSC.md` rozdz. 8, **do decyzji autora**.

## 6. Decyzje z przeglądu pilotażu (2026-11-24)

### 6.1 Zimni ogrodnicy – jedna reguła, „załamanie pogody”
Trzy reguły (12–14 V chłodniej, 12–15 V chłodniej, 12–14 V przymrozek) połączone w jedną
`zimni_ogrodnicy`, okno 12–15 V. Przysłowie twierdzi, że następuje **załamanie pogody**:
- miara: średnia anomalia Tśr w oknie (względem wygładzonej normy sezonowej) minus średnia
  anomalia z 7 dni przed oknem (5–11 V);
- „załamanie” = dolny tercyl rozkładu tej różnicy dla wszystkich okien 4-dniowych w IV–VI
  w 10 sąsiednich latach (norma ruchoma, 3.7; pierwotnie: w okresie normy 1991–2020);
- punkt odniesienia: losowe okno 4-dniowe spełnia warunek w ok. 1/3 przypadków, więc przysłowie
  jest prawdziwe, jeśli 12–15 V spełnia go istotnie częściej;
- przymrozek nie jest warunkiem – raportowany dodatkowo, opisowo.

Uzasadnienie: porównanie z poprzedzającym tygodniem mierzy to, o czym mówi tradycja (nagły powrót
zimna), a nie samo „chłodno jak na maj”; dodatkowo odporne na błąd normy w danym roku.

### 6.2 Św. Dorota – intensywne opady śniegu
„Śniega nad płoty” = mocne opady śniegu 6 II, a nie grubość pokrywy (dosłowny sens, > 1 m, na nizinach
nie występuje). Definicja: przyrost pokrywy ≥ 15 cm w ciągu doby – kryterium ostrzeżenia IMGW-PIB
„intensywne opady śniegu”, stopień 1, sezon zimowy (15–20 cm / 24 h; 10–15 cm / 12 h).
Próg wzięty ze standardu zewnętrznego, a nie dobrany do danych. Analiza wrażliwości: 10 cm.
Źródło kryterium: „Klasyfikacja stopni groźnych zjawisk meteorologiczno-hydrologicznych”
(kopia: powiatprudnicki.pl/download/attachment/29592/…, bez daty) – **do potwierdzenia** na imgw.pl.

### 6.3 Kwiecień plecień – zostaje jako test klimatyczny
Rozważano usunięcie reguły jako trudnej do sprawdzenia. Decyzja: zostaje w obecnej formie
(rozdz. 3.8) – jednorazowy test, czy zmienność temperatury z dnia na dzień (|ΔTśr|) jest w kwietniu
największa ze wszystkich miesięcy. Nie daje prognoz na konkretne dni.

## 9. Plan oceny reguł – zapisany przed analizą

**Status: wersja 2 (2026-12-17), niezaakceptowana i odłożona.** Autor zdecydował, że najpierw ma
powstać działające liczenie prostej skuteczności (rozdz. 10), a ocena statystyczna później.
Skutek: wyniki prostej skuteczności poznaliśmy **przed** akceptacją planu. Plan powstał przed nimi
(commit `fc0fff2`), ale każda jego dalsza zmiana jest już zmianą po wynikach i tak ją oznaczamy.

Autor odrzucił wersję 1 (commit `a0fa513`) z trzech powodów:
- była niezrozumiała;
- za mało w niej było wyników poszczególnych stacji;
- autor chce inaczej rozwiązać problem zmiany klimatu.

Zasady pozostają bez zmian:
- plan powstaje, zanim policzymy jakikolwiek wynik reguły;
- plan można zmienić po zobaczeniu wyników tylko z wpisem „zmiana po wynikach” (data, powód),
  a wtedy raportujemy wyniki według obu wersji;
- reguły nie poprawiamy po zobaczeniu jej wyniku.

### 9.1 Idea
Sprawdzamy, czy przysłowie trafia **częściej niż ktoś, kto zna tylko klimat** z sąsiednich lat.

Przykład z **wymyślonymi liczbami**: „Barbara po wodzie, Boże Narodzenie po lodzie”, jedna stacja.
- W 20 z 59 lat na Barbarę była odwilż. W 9 z tych 20 lat Boże Narodzenie było mroźne, więc
  **przysłowie trafiło w 45%**.
- Ile trafiałby ktoś, kto zna tylko klimat? Dla każdego z tych 20 lat bierzemy 10 sąsiednich lat
  (5 wcześniej, 5 później) i liczymy, jak często Boże Narodzenie było w nich mroźne. Średnio
  wychodzi np. **30%**.
- **Przewaga przysłowia = 45% − 30% = +15 punktów procentowych.**
  - Przy 30% przysłowie nic nie wnosi, choć „sprawdzało się” co trzeci raz.
  - Poniżej 30% przysłowie myli się częściej niż przewidywanie na podstawie samego klimatu.

### 9.2 Klimat z sąsiednich lat (norma ruchoma) – decyzja autora
- Dla roku R „klimat” to **10 sąsiednich lat: R−5…R−1 i R+1…R+5**. Sam rok R jest pominięty,
  żeby jego pogoda nie wpływała na oczekiwanie wobec niego samego.
- Na brzegach okresu danych bierzemy **10 najbliższych lat**, np. dla 2025 r. lata 2015–2024,
  a dla 1966 r. lata 1967–1976.
- Każdy rok porównujemy z klimatem „swoich czasów”. Ocieplenie, np. coraz rzadszy mróz w Boże
  Narodzenie, nie udaje więc działania przysłowia i nie zaciera go.
- Ta sama norma ruchoma wyznacza klasy „poniżej / w normie / powyżej normy” (3.7).

### 9.3 Jak liczymy trafność i oczekiwanie
- **Jeden rok to jedna obserwacja.** Dni jednego roku nie są od siebie niezależne (pogoda trwa),
  więc nie liczymy ich jako osobnych prób.
- **Reguły warunkowe:** liczymy tylko lata, w których warunek był spełniony.
  - Trafność w roku = udział dni okna przewidywania, w których przewidywanie się sprawdziło;
    dla „łagodnej / mroźnej zimy” – 1 albo 0: czy zima jako całość była w odpowiednim tercylu (3.2).
  - Oczekiwanie = ten sam udział, średnio w 10 sąsiednich latach.
- **„Jaki X, taki Y”** (Katarzyna, Zwiastowanie):
  - trafność = udział dni okna przewidywania w tej samej klasie co dzień warunku;
  - oczekiwanie = szansa takiej zgodności, gdyby dzień warunku i okno nie miały ze sobą związku,
    liczona z częstości klas w 10 sąsiednich latach;
  - klasy: temperatura i zachmurzenie – tercyle; opad – dzień suchy (< 0,1 mm) albo dzień
    z opadem. Tercyle opadu dobowego nie istnieją, bo w ponad 1/3 dni opad wynosi 0.
    Zachmurzenie liczymy tylko w latach, w których są dane (zanika od ok. 2014 r.);
  - wynik główny = średnia ze zmiennych; każdą zmienną raportujemy też osobno.
- **Reguły „dzień”** (Dorota, zimni ogrodnicy):
  - trafność = udział lat, w których zjawisko wystąpiło w terminie przysłowia;
  - oczekiwanie = częstość zjawiska w **dniach sąsiednich** (±30 dni, bez samego terminu)
    w tych samych latach, bo przysłowie twierdzi, że ten dzień różni się od dni wokół;
  - wyjątek: dla zimnych ogrodników odniesieniem są okna 4-dniowe IV–VI (6.1).
- **Braki danych:** rok pomijamy, gdy brakuje warunku albo ponad 10% dni okna przewidywania.
  Liczbę użytych lat podajemy przy każdym wyniku.

### 9.4 Czy to nie przypadek
Przy ok. 60 latach przewaga kilku punktów może wyjść przez przypadek. Sprawdzamy to tak:
1. Losujemy tyle samo „udawanych” lat z warunkiem. W regułach „dzień” losujemy zamiast tego
   udawany termin spośród dni sąsiednich.
2. Liczymy przewagę dla tego losowania.
3. Powtarzamy kroki 1–2 10 000 razy.

**Szansa przypadku (p)** to odsetek losowań, które dały przewagę równie dużą jak prawdziwa
(w dowolnym kierunku, bo przysłowie może też mylić się systematycznie). Przewagę uznajemy za
**nieprzypadkową**, gdy p < 0,05 po poprawce z 9.5.

### 9.5 Każda stacja osobno i cała Polska osobno – decyzja autora
- **Każda z 44 stacji ma własny wynik i własny werdykt** (przewaga, p, liczba lat).
  - Wyniki pokazujemy na mapie i z niej odczytujemy regiony, w których przysłowie działa lepiej.
    Przysłowie może być typowo regionalne.
- **Cała Polska ma osobny wynik:** przewagę uśrednioną po stacjach.
  - W losowaniu z 9.4 bierzemy te same lata dla wszystkich stacji naraz. Łagodna zima jest
    zwykle łagodna w całym kraju, więc 44 stacje nie są 44 niezależnymi świadkami.
- **Przy czytaniu mapy pamiętamy o przypadku.** Przy 44 stacjach i progu 5% średnio około
  2 stacji na regułę wyjdzie „dobrych” przez przypadek. Dlatego:
  - werdykty stacji liczymy z poprawką na liczbę stacji (Benjamini–Hochberg, FDR 5%, osobno
    dla każdej reguły);
  - region jest wiarygodny, gdy przysłowie działa na kilku sąsiednich stacjach, a nie na jednej;
  - przy każdej stacji podajemy też, czy przewaga wystąpiła w obu połowach okresu
    (1966–1995 i 1996–2025). To informacja, nie warunek werdyktu.
- Wyniki krajowe poprawiamy (Benjamini–Hochberg) na wszystkie reguły razem.

### 9.6 Werdykty
Werdykt wystawiamy osobno dla każdej stacji i dla całej Polski:
- **działa** – przewaga dodatnia i nieprzypadkowa;
- **odwrotnie** – przewaga ujemna i nieprzypadkowa;
- **brak dowodów** – przewaga mogła wyjść przypadkiem.
  - To nie znaczy, że przysłowie jest fałszywe.
  - Podajemy przedział, w którym prawdopodobnie leży prawdziwa przewaga (np. „od −5 do
    +12 punktów”). Widać z niego, jak dużą przewagę dane wykluczają.

Dodatkowo raportujemy (bez wpływu na werdykt):
- trafność dosłowną, czyli jak często przysłowie się po prostu sprawdziło;
- czy dzień święta wypada lepiej niż terminy przesunięte o ±1…30 dni (3.10).

### 9.7 Reguły „od dnia” i twierdzenia o klimacie
- **Grzegorz – propozycja, do decyzji autora przy przeglądzie tej reguły.**
  - Dosłowna wersja („każdy dzień od 12 III do 31 V ma Tśr > 0 °C”) wychodzi trafna tylko
    dlatego, że wiosną robi się cieplej.
  - Proponujemy sprawdzać **termin przejścia**. W każdym roku wyznaczamy dzień trwałego
    przejścia Tśr przez 0 °C: pierwszy dzień, od którego 5-dniowa średnia krocząca nie spada
    już do 0 °C lub niżej aż do 31 V.
  - Werdykt na podstawie typowego (mediana) dnia przejścia:
    - **działa**, jeśli z pewnością 95% wypada w ciągu ±7 dni od 12 III;
    - **nie działa**, jeśli z pewnością 95% wypada dalej;
    - **nierozstrzygnięte** w pozostałych przypadkach.
- **Kwiecień plecień** (3.8, 6.3):
  - miara: średnia zmiana Tśr z dnia na dzień w każdym miesiącu;
  - **działa**, jeśli kwiecień ma największą zmianę w ≥ 95% losowań lat (bootstrap);
  - **nie działa**, jeśli w ≤ 5% losowań.

### 9.8 Siła testu
Przed liczeniem na prawdziwych danych sprawdzamy symulacją, jak dużą przewagę test w ogóle może
wykryć przy danej liczbie lat. Reguły z bardzo słabym testem oznaczamy w raporcie. Przykład to
Dorota: ≥ 15 cm świeżego śniegu w ciągu doby zdarza się rzadko.

### 9.9 Analizy wrażliwości
Raportujemy je obok wyniku głównego. Nie zmieniają werdyktu.
- tolerancja okna warunku (3.11) i przesunięcie terminów (3.10);
- próg 10 cm dla Doroty (6.2);
- norma ruchoma z ±7 lat zamiast ±5 oraz klasyczna norma stała 1991–2020, żeby sprawdzić,
  czy wynik zależy od sposobu liczenia klimatu;
- wyniki bez lat ±2 wokół dużych skoków Tmax, Tmin, opadu i pokrywy (7.5);
- przymrozek w dniach zimnych ogrodników (opisowo, 6.1).

### 9.10 Kolejność prac
1. Akceptacja tego planu przez autora.
2. Przegląd pozostałych reguł pilotażu przez autora: Barbara ×2, Katarzyna, Michał,
   październik, Zwiastowanie, Grzegorz (w tym propozycja z 9.7).
3. Norma ruchoma i anomalie (3.7).
4. **Test kodu na danych sztucznych**, tak jak przy SNHT: wstawiony znany efekt musi zostać
   wykryty, a dane bez efektu mają dawać ok. 5% fałszywych alarmów.
5. Ocena siły testów (9.8).
6. Dopiero wtedy ocena reguł na prawdziwych danych.

**Do ustalenia przed krokiem 6: doba obserwacyjna IMGW.**
- Nie wiadomo, czy opad i pokrywa śnieżna zapisane pod datą D dotyczą dnia D, czy np. okresu
  od rana D do rana D+1.
- Pobrana dokumentacja (`Opis.txt`, `s_d_format.txt`) tego nie podaje.
- Od tego zależy, który wiersz danych odpowiada dniu święta (np. Dorota).

## 10. Prosta skuteczność (2026-12-17)

Decyzja autora: najpierw najprostsza miara, bez statystyki – „na 40 lat zgadzało się 20, więc 50%”.
Skrypt `skutecznosc.py`, wyniki `data/skutecznosc/`.

### 10.1 Jak liczymy
- Skuteczność = lata trafione / lata, w których warunek był spełniony (reguły bez warunku: wszystkie
  lata). Osobno dla każdej z 44 stacji; „cała Polska” = suma po stacjach.
- Przewidywanie na jeden dzień: trafione, gdy zjawisko wystąpiło tego dnia.
- Przewidywanie „łagodna / mroźna zima”: średnia anomalia całej zimy w górnym / dolnym tercylu (3.2).
- Pozostałe przewidywania na wiele dni (Katarzyna, Grzegorz): rok trafiony, gdy sprawdziło się
  w ponad połowie dni okna.
- „Jaki X, taki Y”: udział zgodnych dni liczony osobno dla temperatury, zachmurzenia i opadu,
  potem średnia z dostępnych zmiennych; rok trafiony, gdy średnia > 0,5. Dla jednego dnia (Wielkanoc)
  oznacza to zgodność większości zmiennych.
- Zimni ogrodnicy: definicja z 6.1. Kwiecień: rok trafiony, gdy kwiecień ma największą średnią
  zmianę Tśr z dnia na dzień spośród 12 miesięcy.
- Świeży śnieg dnia D = pokrywa(D+1) − pokrywa(D); założenie, że pokrywa to obserwacja poranna.
- Norma: 3 harmoniczne dopasowane do 10 sąsiednich lat; tercyle z dni ±15 (3.7). 29 II jest
  traktowany jak 28 II.
- Rok pomijamy, gdy brakuje danych warunku albo ponad 10% dni okna przewidywania, oraz gdy okno
  wychodzi poza dane (zima 2025/26).

### 10.2 Wyniki – cała Polska (44 stacje, przesunięcie 0, tolerancja 0)

| Reguła | Lata ocenione | Trafione | Skuteczność |
|---|---:|---:|---:|
| Barbara po wodzie → Boże Narodzenie po lodzie | 1629 | 494 | 30,3% |
| Barbara po lodzie → Boże Narodzenie po wodzie | 537 | 291 | 54,2% |
| Katarzyna → cały grudzień taki | 2640 | 428 | 16,2% |
| Deszcz na Michała → łagodna zima | 1090 | 355 | 32,6% |
| Ciepły październik → mroźna zima | 981 | 377 | 38,4% |
| Jakie Zwiastowanie, taka Wielkanoc | 2595 | 950 | 36,6% |
| Dorota – śnieg ≥ 15 cm | 2570 | 6 | 0,2% |
| Zimni ogrodnicy | 2639 | 965 | 36,6% |
| Grzegorz – koniec zimy | 2640 | 2640 | 100% |
| Kwiecień plecień | 2640 | 271 | 10,3% |

**To nie jest ocena, czy przysłowie działa.** Skuteczności nie porównano jeszcze z tym, co daje sam
klimat. Zjawiska tercylowe wypadają z definicji w ok. 1/3 lat, a 100% Grzegorza wynika z nadejścia
wiosny. Lata są stacjo-latami, a stacje nie są od siebie niezależne. Na pojedynczych stacjach liczba
lat bywa bardzo mała (Barbara po lodzie: od 3 do 22).

### 10.3 Zmiany po wynikach
- **2026-12-17, ocena zimy jako całości (3.2).** Pierwsza wersja: rok trafiony, gdy ponad połowa dni
  zimy była w odpowiednim tercylu. Wynik: Michał 219/1090 = 20,1%, październik 189/981 = 19,3%.
  Po zmianie: 32,6% i 38,4%. Powód: przysłowie mówi o zimie jako całości. Poziom przypadku też jest
  inny (teraz ok. 1/3), więc wzrost nie oznacza, że przysłowia „działają lepiej”.

### 10.4 Sprawdzenie
- `testy/sprawdz_poznan.py` liczy wszystko od nowa na surowych danych Poznania, bez kodu
  `skutecznosc.py`: wszystkie 10 reguł, 0 różnic rok po roku (2026-12-20). Test sprawdza poprawność
  liczenia na jednej stacji, a nie słuszność przyjętych definicji.
- Norma ruchoma w Poznaniu: klasy dzienne 34 / 34 / 32%, stabilne w dekadach; średnia anomalia
  w dekadach od −0,17 do +0,15 °C (brak trendu). Średnie anomalie miesięcy sięgają ±0,32 °C
  (np. VIII +0,31, IX −0,32), bo 3 harmoniczne nie oddają dokładnie przebiegu rocznego – do rozważenia.
