[Wersja angielska](../en/README.md)

# Pawilon trzech głosów

## Autorstwo i cytowanie
- Autorzy: Dawid K. s35108
- Rok powstania: 2026
- Tytuł projektu: Pawilon trzech głosów
- Adres oryginalnego projektu: https://github.com/DaKU720/XR-LivingLab-OpenVR/tree/daku720-projekt/experiences/students/daku720
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: Dawid K. s35108 (2026). *Pawilon trzech głosów* [Doświadczenie VR, wersja robocza zajęć 1-2]. XR Living Lab, IP PAN. https://github.com/DaKU720/XR-LivingLab-OpenVR/tree/daku720-projekt/experiences/students/daku720
- Informacja o wkładzie własnym i wykorzystanych wcześniejszych pracach: `main.py` powstał na podstawie [szablonu XR Living Lab](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/template/main.py) (GPL-3.0). Z szablonu bez zmian zachowano wybór Desktop / VR (OpenXR), sterowanie, obsługę przycisków kontrolera i stopkę markerów BIOPAC. Wkład własny (2026-12-07): cała sekcja sceny, czyli pawilon nad wodą, ustawienie i wczytanie popiersia, zapasowe generatywne dzieło abstrakcyjne, odbicie w wodzie, sekwencja trzech opinii z płynnym pojawianiem się i znikaniem oraz markery zdarzeń 11-14. Model popiersia „Marble Bust 01” jest autorstwa Rico Cilliersa (Poly Haven, CC0), zob. [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Cel i mechanizm psychologiczny
Projekt realizuje ćwiczenie nr 6 z [katalogu ćwiczeń kursu](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/katalog_cwiczen_psychologicznych.md): „Dzieło pozostaje, oceny się zmieniają”.

- **Cel:** ćwiczenie decentracji, czyli patrzenia na oceny i myśli jak na zdarzenia psychiczne, które pojawiają się i mijają, a nie jak na fakty o świecie.
- **Mechanizm:** uczestnik ogląda jedno niezmienne dzieło. Kolejno pojawiają się trzy wiarygodne, wzajemnie sprzeczne opinie o nim: lekceważąca („Zimna, martwa kopia. Nic tu nowego.”), emocjonalna („Ta twarz jest taka spokojna. Aż chce się zwolnić.”) i formalna („Proporcje i obróbka marmuru są po prostu mistrzowskie.”). Każda opinia płynnie się pojawia, trwa i znika, a dzieło pozostaje takie samo. Na końcu opinie znikają i uczestnik zostaje z samym dziełem. Kontrast „zmienna ocena wobec stałego obiektu” ma ułatwić zauważenie, że ocena jest czymś, co się pojawia w umyśle, a nie cechą dzieła.

Ćwiczenie jest inspirowane mechanizmami MBCT (decentracja). Nie jest pełnym protokołem terapii.

## Źródła naukowe
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press.
- Beck, J. S. (2020). *Cognitive Behavior Therapy: Basics and Beyond* (3rd ed.). Guilford Press.

Obie pozycje to literatura wyjściowa katalogu ćwiczeń kursu.

## Element artystyczny i jego funkcja
W centrum pawilonu, na ciemnym cokole, stoi marmurowe popiersie w stylu klasycznym: skan 3D „Marble Bust 01” (Rico Cilliers, Poly Haven, CC0), przeskalowany do około 85 cm i ustawiony na wysokości oczu. Klasyczna rzeźba prowokuje skrajnie różne oceny: dla jednych jest martwą kopią, dla innych źródłem spokoju, dla jeszcze innych pokazem mistrzostwa technicznego. Dzięki temu trzy sprzeczne opinie są wiarygodne.

Gdy pliku modelu brakuje, program wyświetla zapasowe dzieło generatywne: abstrakcję z pierścieni, kul i linii, z osobnym zestawem opinii.

Dzieło jest **materiałem ćwiczenia**, nie tłem. Jest obiektem wszystkich trzech ocen, a jego niezmienność stanowi oś mechanizmu: oceny się zmieniają, dzieło nie. Dzieło jest statyczne i wygląda zawsze tak samo. Woda dookoła pawilonu i odbicie pawilonu w wodzie wspierają motyw „ten sam obiekt, różne obrazy”.

Środowisko: realistyczne nr 10 „Pawilon nad wodą” z [katalogu środowisk](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/pomysly_na_srodowiska.md).

## Procedura i czas trwania
Obecna wersja (zajęcia 1-2) ma już zaimplementowaną sekwencję czasową, liczoną od naciśnięcia ENTER:

| Czas (s) | Faza |
|---|---|
| przed startem | dzieło i podpowiedź „ENTER: start, R: reset, ESC: wyjście” |
| 0-30 | orientacja: samo dzieło |
| 30-70 | opinia 1 (5 s pojawiania się, 30 s widoczności, 5 s znikania) |
| 80-120 | opinia 2 |
| 130-170 | opinia 3 |
| 170-300 | samo dzieło, bez opinii |
| 300 | koniec sesji (marker END) |

Plan na zajęcia 3: krótka instrukcja dla uczestnika w aplikacji (około 30 s), pytanie refleksyjne i komunikat zakończenia, dopracowanie czasów w kierunku około 5 minut (orientacyjnie: instrukcja, orientacja, ćwiczenie, refleksja i zakończenie).

## Sterowanie w trybie desktop i VR
| Klawiatura | Kontroler Quest | Działanie |
|---|---|---|
| Strzałki | ruch głowy | rozglądanie (kamera nie jest przesuwana przez program) |
| ENTER | A | start sesji i sekwencji opinii |
| SPACE | prawy spust | marker testowy |
| E | B | zakończenie sesji |
| R | brak | przerwanie i reset (opinie znikają, wraca podpowiedź) |
| HOME | brak | przywrócenie widoku na monitorze |
| ESC | brak | przerwanie i zamknięcie |

Przy starcie program pyta o tryb: Desktop / Monitor albo VR / Gogle (OpenXR). Jeśli VR się nie uruchomi, program przechodzi do trybu desktop.

## Instalacja, wersja Vizarda i zależności
- WorldViz Vizard 8.3.1 na Windows. Do zajęć potrzebna jest licencja Lite lub wyższa (Free kończy skrypt po 5 minutach).
- Otwórz `main.py` w edytorze Vizarda, naciśnij F5 i wybierz tryb.
- Pawilon, woda i wzgórza są generowane kodem (`vizshape`, `viz.addText3D`). Jedynym plikiem zewnętrznym jest model popiersia w `assets/marble_bust_01/` (glTF z teksturami, około 0,9 MB), wczytywany ścieżką względną od położenia skryptu.
- BIOPAC nie jest wymagany (`MARKER_MODE = 'OFF'`).

## Hipoteza dotycząca EDA i HRV
Plan, bez wyników. Pomiary nie zostały wykonane.

- Pojawienie się każdej opinii (markery 11, 12, 13) może wywołać krótką reakcję orientacyjną, widoczną jako przejściowy wzrost przewodnictwa skóry (SCR lub wzrost SCL) w ciągu kilku sekund od markera.
- W końcowej fazie samego dzieła (od markera 14 SILENCE do END) SCL może być niższe, a RMSSD wyższe niż w fazie opinii.
- Porównanie z pięciominutowym pomiarem bazowym według [protokołu BIOPAC](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/protokol_biopac.md). Zmiany HRV lub EDA nie dowodzą poprawy dobrostanu.

Markery zdarzeń: 1 START, 2 END, 3 TEST, 4 ABORT, 5 RESET (z szablonu) oraz 11 OPINION_1, 12 OPINION_2, 13 OPINION_3, 14 SILENCE (nowe).

## Testy i sprzęt
Stanowisko: Windows 11 Pro (build 26300), NVIDIA GeForce RTX 5050, Vizard 8.3.1 (testy wykonano w edycji Free), 2026-12-07.

- Desktop: ZALICZONO. Scena wyświetla się, strzałki działają, START uruchamia sekwencję, R przerywa i resetuje (markery 4 i 5). Opinia 1 pojawiła się 30 s po START (marker 11) w wersji z dziełem abstrakcyjnym; kod sekwencji jest ten sam.
- Popiersie: ZALICZONO. Model wczytany ze ścieżki względnej (komunikat „Popiersie wczytane” w konsoli), widoczny na cokole, zwrócony do widza, z teksturą marmuru.
- Opinie w wersji z popiersiem: ZALICZONO dla opinii 1 (marker 11 równo 30,0 s po START). Opinie 2 i 3 oraz pełna sekwencja 300 s: NIE TESTOWANO
- Czysty klon na innym komputerze: NIE TESTOWANO
- Pełna sekwencja 300 s: NIE TESTOWANO (wymaga licencji Lite)
- ESC zamyka: ZALICZONO
- F5 ponowne uruchomienie: ZALICZONO (Relaunch w edytorze, scena startuje od nowa)
- VR: NIE TESTOWANO (brak gogli)
- BIOPAC: NIE TESTOWANO (tryb OFF działa bez aparatury, rejestracji nie wykonano)

## Bezpieczeństwo i ograniczenia
- Kamera nie jest przesuwana przez program. W VR ruch wynika tylko ze śledzenia głowy. Zalecana pozycja siedząca.
- Brak migotania i nagłych bodźców. Tekst pojawia się i znika płynnie w ciągu 5 s.
- Opinie są neutralne i dotyczą dzieła, a nie uczestnika. Ćwiczenie nie wymaga ujawniania osobistych przeżyć.
- Uczestnik może w każdej chwili przerwać (ESC, R).
- Odbicie w wodzie jest uproszczone (lustrzana kopia geometrii), bez dźwięku. Popiersie jest wyświetlane bez oświetlenia sceny (sama tekstura skanu), bo materiał PBR z glTF renderował się w Vizardzie prawie na czarno. Tekst jest tylko po polsku.
- Prototyp nie zapisuje żadnych danych uczestników.

## Zasoby i autorstwo
Zobacz [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.
