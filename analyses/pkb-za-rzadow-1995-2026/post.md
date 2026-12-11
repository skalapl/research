# Wątek na X – projekt, 11.12.2026

Status: do akceptacji autora. Teksty poniżej można kopiować bez nagłówków. Link poniżej będzie działał po umieszczeniu katalogu na gałęzi main repozytorium.

## Post 1

Za których rządów Polska rosła najszybciej?

Policzyłem średnioroczny realny wzrost PKB dla 16 gabinetów od 1995 r. Wśród zakończonych rządów trwających co najmniej 180 dni prowadzą gabinety Józefa Oleksego (8,14%) i Kazimierza Marcinkiewicza (7,72%).

Grafika: `charts/01-ranking-pkb.png`

ALT: Poziomy wykres słupkowy średniorocznego realnego wzrostu PKB Polski od 1995 do 2026 r. Wśród 13 zakończonych gabinetów trwających co najmniej 180 dni: Oleksy 8,14%, Marcinkiewicz 7,72%, Kaczyński 5,81%, Cimoszewicz 5,31%, Morawiecki I 4,76%, Szydło 4,68%, Kopacz 4,25%, Miller 3,96%, Belka II 3,86%, Tusk I 3,66%, Buzek 3,50%, Morawiecki II 2,41%, Tusk II 1,87%. Osobno Belka I 1,03% (40 dni), Morawiecki III 4,15% (16 dni), Tusk III 3,80% (977 dni pomiaru do umownego środka III kw. 2026). Źródło: Eurostat/FRED, wersja z 13.11.2026, obliczenia własne; wartości interpolowane.

## Post 2

A jak wypadamy na tle UE? Za pierwszego rządu Tuska Polska rosła średnio o 3,66% rocznie, a gospodarka UE kurczyła się o 0,22%. W rankingu przewagi nad UE ten gabinet awansuje z 10. na 2. miejsce. Za wszystkich 13 rządów z rankingu Polska rosła szybciej niż UE.

Grafika: `charts/02-ranking-ue.png`

ALT: Poziomy wykres różnicy średniorocznego realnego wzrostu PKB Polski i UE-27, 1995–2026, w pkt proc. Kolejno: Oleksy +6,57, Tusk I +3,88, Marcinkiewicz +3,76, Morawiecki I +3,20, Kaczyński +2,93, Cimoszewicz +2,45, Miller +2,42, Szydło +2,07, Kopacz +1,95, Belka II +1,66, Tusk II +1,32, Morawiecki II +1,28, Buzek +0,77. Osobno Belka I −0,59, Morawiecki III +1,83, trwający Tusk III +2,26 do umownego środka III kwartału 2026. UE w stałym składzie 27 krajów. Źródło: Eurostat/FRED, wersja z 13.11.2026, obliczenia własne.

## Post 3

Czy krótsze rządy wiążą się z szybszym wzrostem? Dla gabinetów od 180 dni korelacja wynosi −0,74. Po odjęciu tempa wzrostu UE spada do −0,46, a po uwzględnieniu również krótkich gabinetów do −0,08. Wynik mocno zależy od metodologii.

Grafika: `charts/03-korelacje.png`

ALT: Wykres słupkowy korelacji Pearsona między długością zakończonych gabinetów a ich tempem wzrostu PKB. Dla 13 gabinetów od 180 dni: Polska −0,74, Polska minus świat −0,59, Polska minus UE −0,46. Dla 11 gabinetów od 365 dni odpowiednio −0,65, −0,39, −0,19. Dla wszystkich 15: −0,33, −0,13, −0,08. Wynik zależy od próby i benchmarku. Źródło: Eurostat/FRED, WDI przez Groundfact, obliczenia własne.

## Post 4

Metoda: interpolacja realnego PKB (dane kwartalne, wyrównane sezonowo). Wzrost przeliczony na rok według liczby dni rządu. Eurostat/FRED (13.11.2026), WDI. Badam wzrost w czasie urzędowania, nie wpływ polityki rządu.

Dane i kod: https://github.com/skalapl/research/tree/main/analyses/pkb-za-rzadow-1995-2026

Źródła bezpośrednie do opcjonalnej odpowiedzi: https://fred.stlouisfed.org/data/CLVMNACSCAB1GQPL ; https://fred.stlouisfed.org/data/CLVMNACSCAB1GQEU272020 ; https://www.groundfact.com/world/indicators/gdp_growth
