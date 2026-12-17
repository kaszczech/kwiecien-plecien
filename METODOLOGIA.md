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

### 3.2 Przewidywanie dotyczy każdego dnia okna
Przewidywanie reguły to stwierdzenie o **każdym dniu** okna przewidywania, osobno dla każdej
zmiennej (temperatura, opad, pokrywa śnieżna, wiatr, zachmurzenie, burza).
„Łagodna zima” = każdy dzień XII–II ma temperaturę powyżej normy dla tego dnia.

Warunek obejmujący więcej niż jeden dzień (np. „październik ciepło trzyma”) jest oceniany na
**wartości zagregowanej okna** (średnia / suma okresu względem normy tego okresu).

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
- Okres normy: 1991–2020 (standard WMO).
- Anomalie w trzech klasach (tercyle): poniżej normy / w normie / powyżej normy. W okresie normy
  każda klasa zdarza się w ok. 1/3 przypadków. Właściwy punkt odniesienia w ocenie reguł to jednak
  częstość zjawiska w latach bez warunku albo w dniach sąsiednich, liczona na tych samych danych
  (rozdz. 9), a nie stałe 33%.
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
- **Trend klimatyczny**: anomalie liczone względem trendu, aby ocieplenie nie tworzyło
  fałszywych korelacji. Metoda – do ustalenia na etapie danych.

## 5. Otwarte kwestie

- Kalendarz juliański: część przysłów może pochodzić sprzed reformy gregoriańskiej (1582),
  więc daty mogą być przesunięte o ok. 10 dni (od 1700 r. o 11, od 1900 r. o 13). Narzędzie:
  parametr przesunięcia (rozdz. 3.10); zakres przesunięć do analizy – do ustalenia.
- Potwierdzenie kryterium „intensywne opady śniegu” w aktualnym dokumencie IMGW-PIB (rozdz. 6.2).
- Czy zbiór danych zawiera wysokość świeżo spadłego śniegu, czy trzeba liczyć przyrost pokrywy.

## 7. Dane meteorologiczne (2026-11-24)

### 7.1 Źródło
- IMGW-PIB, dane publiczne: dane dobowe ze stacji synoptycznych (`dobowe/synop`, pliki `s_d`
  i `s_d_t`), https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/
- Zakres: **1966–2025** (60 lat; najwcześniejsze publiczne dane synop to 1966). Okres normy
  1991–2020 mieści się w zakresie.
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
  w okresie normy;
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

## 9. Plan oceny reguł – zapisany przed analizą (2026-12-17)

**Status: wersja 1, do akceptacji autora.** Plan powstał, **zanim** policzono jakikolwiek wynik
reguły. Wersję planu wyznacza commit git. Zmiana planu po zobaczeniu wyników jest dozwolona tylko
z wpisem „zmiana po wynikach” (data, powód) w tym rozdziale. Wtedy raportujemy wynik według obu
wersji. Ten sam zakaz dotyczy reguł: reguły nie poprawiamy po zobaczeniu jej wyniku. Dlatego
autor przegląda pozostałe reguły pilotażu przed uruchomieniem oceny (9.10).

### 9.1 Pytania
Dla każdej reguły osobno:
- **P1 (główne): czy przysłowie się sprawdza**, czyli czy mówi o pogodzie więcej niż sam klimat.
- **P2 (opisowo): jak często jest dosłownie prawdziwe**, np. w ilu latach po odwilży na Barbarę
  Boże Narodzenie było mroźne. Wysoka trafność dosłowna może wynikać z samego klimatu (w grudniu
  mróz jest częsty), więc nie jest miarą jakości przysłowia i nie wpływa na werdykt.
- **P3 (dodatkowe): czy dzień święta jest wyjątkowy**, czyli czy ten sam test z innymi dniami
  (sąsiednimi, ±30 dni) daje podobny wynik. Odróżnia to przysłowie o konkretnym dniu od ogólnej
  prawidłowości pory roku albo zwykłej trwałości pogody przez kilka tygodni.

### 9.2 Jednostka obserwacji: rok
- Obserwacją jest **rok na danej stacji**, nie dzień. Dni jednego okna (np. 90 dni zimy) są od
  siebie silnie zależne. Liczenie ich jako niezależnych prób dawałoby sztucznie małe p.
- Zgodnie z 3.2 przewidywanie dotyczy każdego dnia okna. W każdym roku liczymy więc
  **f = udział dni okna, w których przewidywanie się sprawdziło** (0–1; dla okna jednodniowego
  0 lub 1). Testy idą po latach.
- Lata: wszystkie 1966–2025, w których oba okna mieszczą się w danych (zimy: 1966/67–2024/25).
  Rok jest pomijany dla danej reguły, gdy brakuje wartości w oknie warunku albo brakuje ponad 10%
  dni okna przewidywania. Liczbę użytych lat raportujemy przy każdym wyniku.
- Stacje: 44 stacje analizy głównej (7.5).

### 9.3 Reguły warunkowe („jeśli A, to B”)
- **Miara: D = średnie f w latach, w których warunek był spełniony, minus średnie f w pozostałych
  latach.** D > 0 oznacza, że przysłowie ma rację, bo warunek zwiększa szansę przewidywanej
  pogody. Punkt odniesienia to lata bez warunku z tej samej stacji, czyli klimat liczony na tych
  samych danych.
- **Reguły „jaki X, taki Y”** (grupa, np. Katarzyna, Zwiastowanie):
  - dla każdej zmiennej grupy wyznaczamy klasę w dniu warunku i w każdym dniu okna przewidywania;
  - f = udział dni okna z tą samą klasą co dzień warunku;
  - miara = średnie f minus zgodność oczekiwana przy braku związku, liczona z częstości klas
    (jak w kappa Cohena);
  - wynik główny = średnia z dostępnych zmiennych grupy; każda zmienna osobno raportujemy
    dodatkowo.
- **Klasy zmiennych w regułach „jaki X, taki Y”:**
  - temperatura: tercyle anomalii;
  - zachmurzenie: tercyle anomalii, tylko lata z danymi (zanika od ok. 2014 r., rozdz. 8);
  - opad dobowy: **dwie klasy, dzień suchy (< 0,1 mm) i dzień z opadem**. Tercyle opadu
    dobowego nie istnieją, bo w ponad 1/3 dni opad wynosi 0.
- **Istotność: test permutacyjny.** Stan warunku przetasowujemy między latami (10 000 razy)
  **wewnątrz dekad** (1966–75, 1976–85, …, 2016–25). Tasowanie wewnątrz dekad zachowuje trend
  klimatyczny. Gdy i warunek, i przewidywanie zmieniają się razem z ociepleniem (np. odwilż na
  Barbarę i w Boże Narodzenie jest częstsza po 2000 r.), sam trend nie tworzy wtedy fałszywego
  związku. To konieczne dla zjawisk progowych (dzień mroźny, Tśr > 0 °C), których nie liczymy
  względem trendu tak jak anomalii.
- **Test dwustronny, α = 0,05.** Wynik przeciwny do przysłowia też jest wynikiem.

### 9.4 Reguły „dzień” (bez warunku)
Przysłowie twierdzi, że w danym terminie zjawisko jest częstsze, niż zwykle bywa o tej porze roku.
- **Miara:** udział lat ze zjawiskiem w terminie przysłowia minus częstość odniesienia p₀.
- **p₀** to częstość zjawiska w oknach tej samej długości z okresu odniesienia, na tej samej
  stacji i w tych samych latach. Okresem odniesienia jest ±30 dni wokół terminu, bez samego
  terminu, chyba że słownik definiuje własny okres odniesienia. Tak jest dla
  `zalamanie_temperatury` (zimni ogrodnicy, 6.1), gdzie są to okna 4-dniowe w IV–VI.
- **Istotność:** dwustronny test dwumianowy (k lat ze zjawiskiem z n lat, wobec p₀). Niepewność
  samego p₀ jest pomijalna, bo p₀ pochodzi z kilkudziesięciu okien w każdym z ok. 60 lat.
- **Zjawiska rzadkie** (np. Dorota: ≥ 15 cm świeżego śniegu w ciągu doby) mają bardzo małą moc
  testu na pojedynczej stacji. Wtedy rozstrzyga głównie wynik krajowy (9.6) i ocena mocy (9.8).

### 9.5 Reguły „od dnia” i twierdzenia o klimacie
- **„Od dnia” (Grzegorz) – propozycja, do decyzji autora przy przeglądzie tej reguły.**
  - Dosłowna wersja reguły („każdy dzień 12 III – 31 V ma Tśr > 0 °C”) jest testem samego
    klimatu: wiosną cieplej, więc „po” dniu zawsze wypada lepiej niż „przed”.
  - Proponujemy więc test **terminu przejścia**. W każdym roku wyznaczamy dzień trwałego przejścia
    Tśr przez 0 °C: pierwszy dzień, od którego 5-dniowa średnia krocząca nie spada już do 0 °C
    lub niżej aż do 31 V. To standardowy początek przedwiośnia termicznego.
  - Miara: mediana odstępu tego dnia od 12 III, z 95% przedziałem ufności (bootstrap po latach).
  - **Potwierdzone**, jeśli cały przedział mieści się w ±7 dniach od 12 III (test równoważności).
    **Obalone**, jeśli cały przedział leży poza ±7 dniami.
  - Margines ±7 dni wybrano z góry: odpowiada maksymalnej tolerancji (3.11).
  - Dosłowny udział dni z Tśr > 0 °C raportujemy jako P2.
- **Twierdzenia o klimacie (kwiecień plecień, 3.8, 6.3):**
  - miara: średnie |ΔTśr| w każdym miesiącu, na każdej stacji;
  - niepewność: bootstrap po latach, w którym liczymy, jak często kwiecień ma największą
    wartość;
  - **potwierdzone**, gdy kwiecień jest największy w ≥ 95% prób; **obalone**, gdy w ≤ 5% prób.

### 9.6 Cała Polska, regiony i wiele testów
- **Wynik krajowy reguły** to średnia miary z 44 stacji.
  - Istotność liczymy, permutując lub losując lata **wspólnie dla wszystkich stacji** (ta sama
    permutacja lub próba bootstrap lat na każdej stacji).
  - Zachowuje to zależność między stacjami: łagodna zima jest łagodna w całym kraju.
    Traktowanie 44 stacji jako niezależnych prób zawyżałoby istotność.
- **Korekta na wiele testów** metodą Benjaminiego–Hochberga (FDR 5%):
  - wyniki krajowe: jedna korekta dla wszystkich reguł razem;
  - wyniki stacyjne: osobna korekta dla każdej reguły, na 44 stacjach.
- **Wynik regionalny** („nie działa w kraju, ale działa w regionie”) wymaga łącznie:
  - istotności po korekcie na co najmniej jednej stacji;
  - tego samego kierunku na co najmniej 2 z 3 najbliższych stacji z analizy;
  - tego samego kierunku w obu połowach okresu (1966–1995 i 1996–2025).
  Pojedyncza istotna stacja bez potwierdzenia u sąsiadów jest traktowana jako prawdopodobny
  przypadek (przy 44 stacjach kilka „dobrych” wyników pojawi się losowo).

### 9.7 Werdykt
Każda reguła dostaje jeden werdykt:
- **potwierdzona**: wynik krajowy istotny po korekcie, w kierunku przysłowia;
- **odwrotna**: wynik krajowy istotny po korekcie, w kierunku przeciwnym;
- **regionalna**: wynik krajowy nieistotny, ale spełnione kryteria regionalne z 9.6;
- **brak dowodów**: nic z powyższych.
  - Raportujemy 95% przedział ufności miary, więc widać, jak duże efekty dane wykluczają
    (np. „efekt większy niż +10 punktów procentowych wykluczony”).
  - „Brak dowodów” nie znaczy „przysłowie fałszywe”, bo przy ok. 60 latach słabe efekty są
    niewykrywalne.
- Reguły „od dnia” i twierdzenia o klimacie dostają werdykt według kryteriów z 9.5:
  potwierdzona, obalona albo nierozstrzygnięta.

Przy każdym werdykcie raportujemy też: liczbę lat, wielkość efektu z przedziałem ufności,
trafność dosłowną (P2) i miejsce dnia święta wśród dni sąsiednich (P3).

### 9.8 Moc testu
- Przed uruchomieniem na prawdziwych danych liczymy symulacyjnie dla każdej reguły **najmniejszy
  wykrywalny efekt** (moc 80%, α = 0,05). Symulacja używa rzeczywistej liczby lat i rzeczywistej
  częstości warunku lub zjawiska.
- Reguły, dla których ten efekt jest bardzo duży, oznaczamy w raporcie jako „test słaby”.
  Werdykt „brak dowodów” znaczy dla nich niewiele.

### 9.9 Analizy wrażliwości
Analizy wrażliwości raportujemy obok wyniku głównego. Nie zmieniają werdyktu.
- tolerancja okna warunku (3.11) i profil przesunięć (3.10);
- próg 10 cm zamiast 15 cm (Dorota, 6.2);
- wyniki bez lat ±2 wokół dużych skoków Tmax, Tmin, opadu i pokrywy na stacjach wybranych (7.5);
- tylko okres normy 1991–2020;
- przymrozek w dniach zimnych ogrodników (opisowo, 6.1).

### 9.10 Kolejność prac i kontrole
1. Akceptacja tego planu przez autora.
2. Przegląd pozostałych reguł pilotażu przez autora: Barbara ×2, Katarzyna, Michał,
   październik, Zwiastowanie, Grzegorz (w tym propozycja z 9.5).
3. Norma klimatyczna i anomalie (3.7): wygładzona krzywa sezonowa, usunięcie trendu, tercyle.
   Szczegóły ustalamy bez liczenia wyników reguł.
4. **Walidacja kodu na danych syntetycznych**, tak jak przy SNHT: wstrzyknięty znany efekt musi
   zostać wykryty, a dane bez efektu mają dawać ok. 5% fałszywych alarmów.
5. Ocena mocy (9.8).
6. Dopiero wtedy ocena reguł na prawdziwych danych.

Do ustalenia przed krokiem 6: **doba obserwacyjna IMGW**, czyli czy opad i pokrywa śnieżna
z datą D dotyczą dnia D, czy np. okresu od rana D do rana D+1. Pobrana dokumentacja (`Opis.txt`,
`s_d_format.txt`) tego nie podaje. Od tego zależy, który wiersz danych odpowiada dniu święta
(np. Dorota).
