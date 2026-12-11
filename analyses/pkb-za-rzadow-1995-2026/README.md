# skala. / 001 — Realny wzrost PKB za poszczególnych rządów

**Wersja badania 1.1, 11.12.2026.** Obliczenia po weryfikacji dat gabinetów i ręcznej kontroli transkrypcji danych. Wyniki opisowe i eksploracyjne, bez identyfikacji przyczynowej.

## Pytanie
Jak szybko rosła polska gospodarka w okresach funkcjonowania kolejnych gabinetów? Jak wyglądało to w porównaniu z UE i światem? Czy długość funkcjonowania gabinetu wiąże się z tempem wzrostu?

## Dane i audyt
- Polska: Eurostat/FRED, CLVMNACSCAB1GQPL; UE-27 (stały skład 2020, obejmuje Polskę również przed akcesją): CLVMNACSCAB1GQEU272020. 127 obserwacji kwartalnych I kw. 1995–III kw. 2026, PKB realny, wyrównany sezonowo, w mln PLN/EUR, wielkości łańcuchowe z rokiem odniesienia 2010. Wersja źródłowa z 13.11.2026. Kontrola ręczna obu tabel FRED z plikami CSV: nie zauważono rozbieżności. Nie udało się uzyskać niezależnego eksportu maszynowego z API. GUS (30.11.2026) i Eurostat (7.12.2026) opublikowały nowsze komunikaty; dynamiki w III kw. 2026 na poziomie zaokrąglenia odpowiadają użytej wersji (PL 0,8% kw/kw i 3,6% r/r; UE 0,5% kw/kw). Nie potwierdzono identyczności całych szeregów po rewizjach, dlatego analiza odnosi się do wskazanej wersji danych.
- Świat: roczne dynamiki WDI NY.GDP.MKTP.KD.ZG, pośrednio Groundfact, snapshot 09.08.2026. Dane 1994–2025. Ręczna kontrola tabeli Groundfact, bez pełnego niezależnego eksportu WDI. Indeks z kumulacji 1+g/100; baza arbitralna. WDI CC BY 4.0, Eurostat dopuszcza ponowne wykorzystanie z podaniem źródła (z wyjątkami dotyczącymi cudzych praw).
- Daty: akty powołania i archiwum Prezydenta RP; dodatkowo zestawienie ZPE. Skorygowano początek rządu Oleksego na 07.03.1995 (akt podpisany 06.03, obowiązujący od 07.03, M.P. 1995 nr 13 poz. 161). Pozostałe granice zgodne z datami aktów/komunikatów powołania lub zestawieniem premierów; linki w `sources.csv` i `data/government_sources.csv`. Daty z dokładnością do dnia, a nie godziny. Rząd Tuska III pozostaje w trakcie według KPRM w grudniu 2026. 

## Metoda
Gabinet od daty powołania do daty powołania następnego, różnica dni bez podwójnego liczenia dnia przejścia. Okres pełnienia obowiązków po dymisji przypisany ustępującemu gabinetowi; rekonstrukcje nie stanowią nowych gabinetów. Wszystkie 16 gabinetów o dostępnych danych, począwszy od Oleksego. Dla wcześniejszych nie mamy pełnego porównywalnego szeregu w wybranym zbiorze.

Obserwacje kwartalne, będące przepływami za cały kwartał, reprezentujemy przez umowne punkty w środku kwartałów (zaokrąglenie w dół do dnia). Interpolacja logarytmu poziomu pomiędzy punktami, bez ekstrapolacji. To umowna reprezentacja tempa produkcji, nie zaobserwowany dzienny PKB. Dla świata analogicznie środki lat; alternatywa z początkiem następnego roku. Rozdzielczość roczna szczególnie ogranicza porównania w krótkich okresach i podczas kryzysów.

CAGR = 100 × [(PKB_koniec/PKB_start)^(365,2425/dni) − 1]. Łączny wzrost = 100 × (PKB_koniec/PKB_start − 1). Różnica względem benchmarku to różnica CAGR w pkt proc., nie iloraz wzrostu, nie efekt polityki. Oba benchmarki obejmują Polskę. Porównujemy te same daty. Ostatni dostępny punkt PL i UE: 16.08.2026, środek III kwartału; dla świata 02.07.2025, środek 2025 r. Dla obecnego gabinetu porównanie światowe tylko na tym krótszym wspólnym okresie; główny wynik światowy pusty. W polu end bieżącego gabinetu zapisano koniec pomiaru, nie koniec urzędowania.

Główna próba: 13 zakończonych gabinetów >=180 dni; roboczy próg ustalony przed obliczeniami, nie granica statystycznej wiarygodności. Krótsze gabinety i trwający pokazano osobno. Alternatywy: wszystkie 15 zakończonych, progi od 0 do 730 dni, wykluczenia poszczególnych obserwacji; alternatywa końców kwartałów (Oleksy wypada z powodu braku wcześniejszych danych). Pearson i Spearman, korelacja częściowa przez reszty regresji OLS kontrolującej rok środka okresu i/lub wzrost benchmarku. Bez założenia niezależności obserwacji jako podstawy do wnioskowania.

## Wyniki
Ranking główny: Oleksy 8,14%, Marcinkiewicz 7,72%, Kaczyński 5,81%; najniższe Tusk II 1,87% i Morawiecki II 2,41%. Tusk III 3,80% (977 dni pomiaru). Tusk I awansuje z 10. na 2. miejsce według różnicy względem UE (+3,88 pkt proc.). Wszystkie 13 głównych gabinetów miało wzrost wyższy od UE. Wyniki dokładne w `results/benchmark_results.csv`.

Korelacja liczby dni i CAGR: −0,744 (13 gabinetów), −0,334 (15 gabinetów). Dla różnicy PL–UE odpowiednio −0,458 i −0,084, dla PL–świat −0,590 i −0,133. Korelacje częściowe i kontrola trendu w `results/benchmark_correlations.csv`. Zależność opisowa wrażliwa na próbę i benchmark, nie pozwala wnioskować o skuteczności gabinetów.

## Testy odporności
- Połówki: dokładny środek przedziału w dniach (także połowa dnia); osobny CAGR każdej połowy. 8/13 szybszy wzrost w drugiej połowie; średnia nieważona różnica +0,79 pkt proc. (PL–UE +0,24; PL–świat +0,76). Nie potwierdza systematycznego zwalniania w trakcie gabinetu. Test znaków jedynie opisowy.
- Przesunięcia obu końców o ±91, ±183, ±365 dni, bez zmiany długości i ekstrapolacji. Próba dostępna i wspólna dla wszystkich przesunięć. Nie identyfikują efektu polityki, mogą obejmować okresy następcy.
- Symulacja 100 000 permutacji kolejności rzeczywistych 15 długości, ten sam okres 07.03.1995–13.12.2023, to samo obserwowane PKB. Ziarno 20261211. Dla każdej permutacji analogiczne CAGR i korelacje. Udział równie lub silniej ujemnych r warunkowy względem tego modelu, nie ogólna wartość p (kolejność nie musi być wymienna, hipotezy eksploracyjne, brak korekty wielokrotnych testów). Wyniki po korekcie daty: `results/permutation_summary.csv` i `results/permutation_samples.npz`. W próbie 13: 0,117% dla PL; 4,775% PL–UE, 2,174% PL–świat. W próbie 15 wyniki dużo mniej nietypowe. Symulacja nie stanowi dowodu przyczynowości ani rozstrzygającego testu hipotezy.

## Zgodność polityczna prezydenta i rządu

Czy tempo wzrostu PKB różniło się w zależności od tego, czy prezydent i rząd reprezentowali ten sam obóz polityczny? Kohabitację definiujemy operacyjnie jako okres, w którym głowa państwa oraz obóz kierujący rządem mają różne zaplecza polityczne. Klasyfikacja dotyczy pochodzenia i poparcia politycznego, a nie formalnego członkostwa w partii, jakości współpracy ani liczby wet.

Przecięcie dat urzędowania prezydentów i gabinetów daje 22 przedziały. Sąsiednie przedziały o tym samym statusie łączymy w 12 epizodów: 5 zgodności, 6 kohabitacji i 1 okres przejściowy. Zakres: 07.03.1995–16.08.2026 (koniec pomiaru, nie koniec kadencji). Okres 10.04–06.08.2010 (118 dni) traktujemy osobno, gdy obowiązki prezydenta wykonywali kolejno Bronisław Komorowski, Bogdan Borusewicz i Grzegorz Schetyna. W klasyfikacji głównej pomijamy go w porównaniu obu grup. Oba gabinety Marka Belki zaliczamy do obozu SLD ze względu na ich zaplecze polityczne; dodatkowy wariant wyłącza je. Karola Nawrockiego przypisujemy do obozu PiS jako kandydata niezależnego popieranego przez PiS. Kody PO i PiS obejmują odpowiednie zaplecza koalicyjne. Zmiany klasyfikacji przy zmianie prezydenta nie wymagają zmiany gabinetu.

Zachowujemy interpolację logarytmiczną kwartalnego realnego PKB z badania podstawowego. Dla każdej grupy sumujemy logarytmy zmian poziomu PKB w należących do niej przedziałach i przeliczamy wynik na rok według łącznej liczby dni: 100 × (exp(365,2425 × suma zmian logarytmicznych / suma dni) − 1). To geometryczne tempo wzrostu ważone czasem, nie średnia arytmetyczna CAGR gabinetów. UE-27 (stały skład) stanowi punkt odniesienia; odejmujemy jej analogiczny CAGR od CAGR Polski.

| Układ | Dni | Polska | UE | PL minus UE (pkt proc.) |
|---|---:|---:|---:|---:|
| Ten sam obóz | 7 619 | 3,94% | 1,75% | +2,19 |
| Różne obozy | 3 748 | 3,81% | 1,38% | +2,43 |

Różnica wzrostu Polski wynosi +0,13 pkt proc. dla zgodności, a różnica względem UE −0,24 pkt proc. W wariancie od 31.10.1997 przewaga nad UE wynosi odpowiednio 2,13 i 2,10 pkt proc. Przy wyłączeniu kolejno jednego epizodu różnica CAGR Polski (zgodność minus kohabitacja) mieści się między −0,18 a +0,48 pkt proc.; po odjęciu tempa UE między −1,28 a +0,29 pkt proc. Kierunek różnicy nie jest odporny na dobór epizodów. Sprawdzamy również wyłączenie trwającego gabinetu, epizodów krótszych niż 180 dni, gabinetów Belki, przypisanie okresu przejściowego do zgodności i alternatywne kotwiczenie kwartalnych danych na wspólnym zakresie. Pełne wyniki: `results/cohabitation_summary.csv`.

Nie identyfikujemy wpływu zgodności politycznej na wzrost. Mała liczba epizodów, ich nierówne długości, koniunktura i zmiany instytucjonalne (w tym wejście w życie Konstytucji w 1997 r.) ograniczają porównywalność. UE również nie jest doskonałą grupą kontrolną. Nie badamy konkretnych wet, ustaw, intensywności współpracy ani alternatywnego scenariusza wyborów. Brak odpornej różnicy opisowej nie oznacza braku skutków gospodarczych decyzji prezydenta.

Źródła klasyfikacji: [Demagog – kohabitacja](https://demagog.org.pl/wypowiedzi/kohabitacja-w-iii-rp-ile-razy-miala-miejsce/), [ZPE – koalicje rządowe](https://zpe.gov.pl/a/schemat/DrUEbm28b), [Sejm – zaprzysiężenia prezydentów](https://www.sejm.gov.pl/sejm9.nsf/komunikat.xsp?documentId=88302293D566A47CC12585BA00290B74), [KPRP – p.o. prezydenta w 2010 r.](https://www.prezydent.pl/kancelaria/kierownictwo-kancelarii-historia/wykonujacy-obowiazki-prezydenta-rp), [KPRP – zaprzysiężenie Karola Nawrockiego](https://www.prezydent.pl/aktualnosci/wydarzenia/zaprzysiezenie-prezydenta-rp-karola-nawrockiego-%2C104583), [House of Commons Library – rząd Tuska i wybory prezydenckie 2025](https://commonslibrary.parliament.uk/research-briefings/CBP-10300/), [KPRP – wypowiedź o kandydaturze Marka Belki](https://www.prezydent.pl/kancelaria/archiwum/archiwum-aleksandra-kwasniewskiego/archiwum-wywiadow-krajowych/rok-2004/kwiecien-2004-r/gosc-radia-zet-26-kwietnia-2004-r). Daty poszczególnych prezydentów i ich źródła w `data/presidents.csv`, obozy gabinetów w `data/government_camps.csv`.

Odtworzenie rozszerzenia (te same zależności co w badaniu podstawowym): `python cohabitation.py` generuje trzy tabele i wykres PNG/SVG; `python cohabitation.py --no-charts` zapisuje wyłącznie wyniki. Skrypt nie zmienia wcześniejszych obliczeń.

## Ograniczenia i decyzje
PKB ogółem to miara produkcji, nie kompleksowa miara dobrobytu. Nie policzono PKB per capita ani G20; są poza zakresem tej wersji. Kohabitację analizujemy osobno. Niewielka próba, sąsiednie okresy, cykl gospodarczy, endogeniczna długość gabinetów, dobór progu, interpolacja, rewizje danych. Wyniki nie identyfikują wpływu polityki. Głównym punktem odniesienia jest UE ze względu na kwartalną rozdzielczość danych; porównanie ze światem ma charakter uzupełniający. Wartości prezentowane do dwóch miejsc to zaokrąglone oszacowania, nie dokładność pomiaru dziennego.

## Odtworzenie obliczeń

Wystarczy Python 3.13 (pakiet sprawdzony na 3.13.5). Uruchom polecenia z katalogu tej analizy. Na macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py --no-charts
```

Na Windows (PowerShell), bez aktywowania środowiska:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py --no-charts
```

Kod korzysta z zapisanych danych wejściowych, bez dostępu do internetu i bez kluczy API. Wyniki zapisuje do `results/`. Samo `python analysis.py` przelicza także trzy wykresy i nadpisuje ich kopie w `charts/`; dla wyglądu zgodnego z publikacją zainstaluj font [Inter](https://rsms.me/inter/) w systemie. Jeśli fontu brakuje, kod użyje DejaVu Sans. Oryginalne PNG i SVG pozostają w archiwum. W zależności od systemu, fontu i metadanych SVG wygląd lub pliki mogą się nieznacznie różnić. Fontów nie dołączono.

- `data/` — zachowane wartości PKB Polski i UE, roczne dynamiki świata, daty i źródła dat gabinetów. Są to transkrypcje konkretnych wersji tabel, nie oryginalne eksporty dostawców.
- `results/` — główna tabela (`benchmark_results.csv`), korelacje, wrażliwość na progi i przesunięcia, połówki, symulacje (`permutation_samples.npz` zawiera dziewięć tablic korelacji, po 100 tys. wartości).
- `charts/` — oryginalne grafiki z etapu 4, PNG i SVG.
- `sources.csv` — rejestr źródeł; `post.md` — treść wątku na X oraz opisy ALT.

Plik zależności zawiera wersje bibliotek użyte podczas testu odtwarzalności, a nie zapis pierwotnego środowiska obliczeniowego. Zapisane wyniki mają zostać odtworzone z zachowaną precyzją; na innej platformie możliwe są minimalne różnice numeryczne.

## Aktualizacja badania

Przy aktualizacji pobierz całe zrewidowane szeregi jednocześnie, odnotuj datę wersji, dopisz gabinety i datę końca pomiaru. Jeśli gabinet się zakończył, zmień status na completed i datę końca na dzień powołania następcy dopiero gdy oba końce są w zakresie interpolacji. Zachowaj poprzednią wersję publikacji; nie nadpisuj bez historii korekt.

## Historia zmian
Etapy 1–3: wstępna baza, benchmarki, testy odporności. Etap 4: korekta daty Oleksego o jeden dzień (338→337), ponowne uruchomienie wszystkich analiz, ręczny audyt tabel i źródeł, PNG/SVG, treść wątku. Najważniejsze wyniki nie zmieniły się jakościowo. Pakiet GitHub: połączono cztery skrypty w jeden punkt wejścia, oddzielono dane wejściowe od wyników i usunięto zależność od konkretnej ścieżki fontów. Algorytmy, dane oraz oryginalne wykresy pozostawiono bez zmian. Nie pobierano nowych rewizji PKB. 


## Źródła i prawa do danych

Kod jest udostępniany na warunkach licencji MIT (zob. [licencja repozytorium](https://github.com/skalapl/research/blob/main/LICENSE)). Dane zewnętrzne nie są objęte licencją MIT. Udostępniamy wyłącznie wartości liczbowe wykorzystane w obliczeniach i własne zestawienia dat, bez kopiowania całych stron dostawców.

- Eurostat, [PKB Polski](https://fred.stlouisfed.org/series/CLVMNACSCAB1GQPL) i [PKB UE-27](https://fred.stlouisfed.org/series/CLVMNACSCAB1GQEU272020), przez FRED, Federal Reserve Bank of St. Louis; © European Union. Wersja z 13.11.2026; dostęp 11.12.2026. [Warunki Eurostatu](https://ec.europa.eu/eurostat/help/copyright-notice), [warunki FRED](https://fred.stlouisfed.org/legal/). Zmiany: transkrypcja i formatowanie tabel, interpolacja oraz obliczenia własne. Eurostat nie odpowiada za przetworzenie danych ani wnioski autora.
- The World Bank: World Development Indicators: World Bank national accounts data and OECD National Accounts data files. [NY.GDP.MKTP.KD.ZG, świat](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG?locations=1W), przez [Groundfact](https://groundfact.com/world/indicators/gdp_growth), wersja 09.08.2026, dostęp 11.12.2026. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) oraz [dodatkowe warunki Banku Światowego](https://data.worldbank.org/summary-terms-of-use). Groundfact udostępnia ten szereg jako WDI na tej licencji. Zmiany: transkrypcja zaokrąglonych wartości, kumulacja i interpolacja, obliczenia własne. Żadna z instytucji nie firmuje tej analizy.
- Daty powołania: własne zestawienie faktów na podstawie aktów i komunikatów, linki w `data/government_sources.csv`.

## Dodatkowa kontrola pakietu

W trakcie przygotowania repozytorium ponownie uruchomiono oryginalne skrypty i porównano ich wyniki z archiwum etapu 4. Wszystkie 13 plików wynikowych CSV/NPZ były identyczne bajtowo. Nie jest to niezależna weryfikacja poprawności wszystkich źródeł ani dowód przyczynowości. Dla Cimoszewicza metadane ELI wskazują wejście aktu w życie 24.02.1996; w badaniu zachowano datę powołania i zaprzysiężenia 07.02.1996, zgodną z chronologią rządu oraz [stenogramem Sejmu z 14.02.1996](https://orka2.sejm.gov.pl/Debata2.nsf/main/4EFBC019), w którym występuje jako Prezes Rady Ministrów.

Wersja 1.1: dodano analizę kohabitacji, źródła klasyfikacji, osobny skrypt, wyniki i czwarty wykres. Bez zmian w danych PKB i wynikach analizy podstawowej.
