[Wersja angielska](../en/ASSETS_LICENSE.md)

# Rejestr zasobów

| Plik | Autor | Adres źródła | Dokładna licencja | Uznanie autorstwa | Czy wolno redystrybuować? | Zmiany |
|---|---|---|---|---|---|---|
| `assets/marble_bust_01/` (`marble_bust_01_1k.gltf`, `marble_bust_01.bin`, `textures/marble_bust_01_diff_1k.jpg`, `textures/marble_bust_01_nor_gl_1k.jpg`, `textures/marble_bust_01_rough_1k.jpg`) | Rico Cilliers | https://polyhaven.com/a/marble_bust_01 | CC0 1.0 (https://polyhaven.com/license) | niewymagane; podajemy: „Marble Bust 01”, Rico Cilliers, Poly Haven | Tak | Brak zmian w plikach (wersja glTF 1k pobrana 2026-12-07). W kodzie: skalowanie, wyłączone oświetlenie, wymuszona tekstura diffuse |
| `assets/wyspa/otoczenie/*.glb` (statek `ship_pinnace`, pomost `modular_wooden_pier`, `cannon_01`, `wooden_barrels_01`, `wooden_crate_01`, `wooden_lantern_01`, rośliny `fern_02`, `anthurium_botany_01`, `calathea_orbifolia_01`, `pachira_aquatica_01`) | Poly Haven (autor podany na stronie każdego modelu) | https://polyhaven.com/a/<nazwa_modelu>, lista w `assets/wyspa/otoczenie/LICENCJA.txt` | CC0 1.0 (https://polyhaven.com/license) | niewymagane; podajemy nazwy modeli i Poly Haven | Tak | Wersja glTF 1k pobrana 2026-12-15, w Blenderze 5.3 uproszczone siatki (Decimate), tekstury zmniejszone do 512 px, zapis do GLB |
| `assets/wyspa/teren_b/` (`teren_b.js`, `wyspa_b.glb`, `wyspa_b_blender.py`) | Dawid K. (własne) | wygenerowane skryptem w Blenderze 5.3 z rozszerzeniem A.N.T. Landscape 0.2.0 (https://extensions.blender.org/add-ons/antlandscape/, GPL-2.0-or-later, narzędzie, nie jest częścią projektu) | własne; tekstura piasku w `wyspa_b.glb`: `coast_sand_01`, Poly Haven, CC0 | niewymagane | Tak | Teren planu B |

Pozostałe elementy sceny (pawilon, woda, odbicie, wzgórza, zapasowe dzieło abstrakcyjne, teksty opinii) są generowane proceduralnie w `main.py` za pomocą `vizshape` i `viz.addText3D` z Vizarda 8.3.1. Są autorstwa Dawid K. s35108 (2026) i są częścią kodu na licencji GPL-3.0.

Nie dołączono modeli ani plików z biblioteki zasobów WorldViz.
