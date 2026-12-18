# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dawid K. s35108
# SPDX-License-Identifier: GPL-3.0-only
# Project: Wyspa odkryć
# Na podstawie: XR Living Lab template/main.py (GPL-3.0), zmodyfikowano 2026-12-07 i 2026-12-16.
# Zmiany 2026-12-16: scena „Pawilon trzech głosów” zastąpiona wyspą z wersji przeglądarkowej
# (web/index.html): teren, palmy, statek, cztery znaleziska do odkopania, dziennik, refleksja.
# Markery: 15-17 etapy, 20+n kopanie, 30+n podniesienie, 40+n dziennik, 50+n odłożenie,
# 60+n odkrycie, 70+n sekret. Stopka BIOPAC bez zmian poza stanem „zakończono”.
"""XR Living Lab: Wyspa odkryć (Vizard 8.3.1). Desktop albo VR (OpenXR), BIOPAC niewymagany."""
# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import viz
import vizact
import vizinput
import sys
import traceback
import functools
import os
import time
import platform

# ----- Diagnostyka do testu w Vizardzie -----
# Wszystko, co ważne, idzie do konsoli i do log_vizard.txt obok main.py (plik nadpisywany przy każdym starcie).
# Pełne opisy błędów z numerami linii trafiają też do bledy_vizard.txt (dopisywane).
# Klawisze testowe na monitorze: K stan gry, L oświetlenie modeli GLB, N teleport do kolejnego kopca.
DEBUG = True            # False wyłącza [DBG]; [KROK], [CHECK] i [BLAD] zostają
KATALOG_SKRYPTU = os.path.dirname(os.path.abspath(__file__))
PLIK_LOGU = os.path.join(KATALOG_SKRYPTU, 'log_vizard.txt')
PLIK_BLEDOW = os.path.join(KATALOG_SKRYPTU, 'bledy_vizard.txt')
_t0_logu = time.monotonic()
_nieudane_checki = []
_zgloszone = set()

try:
    with open(PLIK_LOGU, 'w', encoding='utf-8') as _plik:
        _plik.write('Wyspa odkryć, log uruchomienia %s\n' % time.strftime('%Y-%m-%d %H:%M:%S'))
except Exception as _exc:
    print('Nie da się pisać log_vizard.txt:', _exc)

def _do_logu(linia):
    print(linia)
    try:
        with open(PLIK_LOGU, 'a', encoding='utf-8') as plik:
            plik.write(linia + '\n')
    except Exception:
        pass

def log(*czesci):
    if DEBUG:
        _do_logu('[DBG %7.2f] %s' % (time.monotonic() - _t0_logu, ' '.join(str(c) for c in czesci)))

def check(warunek, opis):
    # Sanity check: [CHECK FAIL] w logu mówi, co jest nie tak, ale gra działa dalej.
    if warunek:
        _do_logu('[CHECK OK] ' + opis)
    else:
        _nieudane_checki.append(opis)
        _do_logu('[CHECK FAIL] ' + opis)
    return bool(warunek)

def ladowanie(nazwa):
    # Ostatni [KROK] przed błędem pokazuje, na którym etapie ładowania gra stanęła.
    _do_logu('[KROK %7.2f] %s' % (time.monotonic() - _t0_logu, nazwa))

def zapisz_blad(typ, wartosc, tb):
    tekst = ''.join(traceback.format_exception(typ, wartosc, tb))
    if tekst in _zgloszone:
        return
    _zgloszone.add(tekst)
    _do_logu('[BLAD]\n' + tekst)
    try:
        with open(PLIK_BLEDOW, 'a', encoding='utf-8') as plik:
            plik.write(time.strftime('%Y-%m-%d %H:%M:%S ') + tekst + '\n')
    except Exception:
        pass

sys.excepthook = zapisz_blad

def zapis_bledow(fn):
    # Błąd w funkcji co klatkę albo pod klawiszem zapisuje się raz, a gra działa dalej.
    @functools.wraps(fn)
    def opakowana(*a, **k):
        try:
            return fn(*a, **k)
        except Exception:
            zapisz_blad(*sys.exc_info())
    return opakowana

ladowanie('start main.py')
log('Python', sys.version.split()[0], '|', platform.platform())
try:
    log('Vizard', viz.version())
except Exception as _exc:
    log('Wersja Vizarda nieznana:', _exc)
log('Folder skryptu:', KATALOG_SKRYPTU)

def start_display():
    choice = vizinput.choose('Display mode / Tryb wyswietlania',
                             ['Desktop / Monitor', 'VR / Gogle (OpenXR)'])
    viz.setMultiSample(4)
    viz.setOption('viz.default_key.quit', 0)
    viz.go()
    hmd = None
    if choice == 1:
        try:
            import openxr
            openxr.config.AssignDefaultInputActions = True
            client = openxr.getClient()
            if client is None:
                raise RuntimeError('No OpenXR runtime / Brak runtime OpenXR')
            for space in (openxr.REFERENCE_SPACE_STAGE, openxr.REFERENCE_SPACE_LOCAL_FLOOR):
                if client.isReferenceSpaceSupported(space):
                    client.setReferenceSpace(space)
                    break
            else:
                raise RuntimeError('Floor tracking unavailable / Brak sledzenia podlogi')
            hmd = openxr.HMD(window=viz.MainWindow)
            head = hmd.getSensor()
            if head is None:
                raise RuntimeError('No head sensor / Brak sensora glowy')
            hmd.setMonoMirror(True)
            viz.mouse.setOverride(viz.ON)
            link = viz.link(head, viz.MainView)
            print('VR / Gogle: OpenXR')
            return ('VR', openxr, client, hmd, link)
        except Exception as exc:
            if hmd is not None:
                try:
                    hmd.remove()
                except Exception:
                    pass
            print('VR failed; desktop fallback / Blad VR; tryb desktop:', exc)
    viz.mouse.setOverride(viz.ON)
    viz.MainView.setPosition([0,1.55,0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)

class ControllerButtons:
    # Rising edges only; ignore held buttons on focus regain.
    # Tylko nowe nacisniecia; ignoruj przytrzymanie po odzyskaniu fokusu.
    def __init__(self, display, bindings):
        self.mode, self.xr, self.client, self.hmd, self.link = display
        self.bindings = bindings
        self.previous = None
        self.warned = False

    def update(self):
        if self.mode != 'VR':
            return
        try:
            if self.client.getSessionState() != self.xr.SESSION_STATE_FOCUSED:
                self.previous = None
                return
            right = self.xr.getRightHand()
            if right is None:
                self.previous = None
                return
            current = [bool(right.getInputState(getattr(self.xr, name)))
                       for name, callback in self.bindings]
        except Exception as exc:
            self.previous = None
            if not self.warned:
                print('Controller unavailable; use keyboard / Kontroler niedostepny; uzyj klawiatury:', exc)
                self.warned = True
            return
        previous = self.previous
        self.previous = current
        if previous is not None:
            for i, pressed in enumerate(current):
                if pressed and not previous[i]:
                    self.bindings[i][1]()

import vizshape
import time

# Configuration / Konfiguracja
MARKER_MODE = 'OFF'     # 'OFF', 'TTL', 'NDT'
TTL_PORT = None         # Verified LPT I/O address / Sprawdzony adres LPT
TTL_PULSE_SECONDS = 0.2 # Pulse width / Szerokosc impulsu
TTL_GAP_SECONDS = 0.05  # Zero interval / Przerwa w stanie 0
SESSION_SECONDS = 300   # twardy limit; przebieg wyspy kończy się sam ok. 285 s (END wcześniej)

ladowanie('wybór trybu Desktop / VR')
display = start_display()
mode = display[0]
log('Tryb:', mode)
# Desktop: WASD chodzi, mysz i strzałki obracają widok. VR: śledzenie głowy, bez sztucznego ruchu.
yaw = pitch = 0.0

import math
import os
import textwrap
import vizmat

KATALOG = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(KATALOG, 'assets', 'wyspa')
R_WYSPY = 33.0
OCZY = 1.6
ZASIEG = 3.6            # z jakiej odległości można kopać i podnosić (m)
PREDKOSC = 2.2          # chód (m/s), Shift x1.6
CZULOSC = 120.0         # obrót widoku myszką (stopnie na szerokość okna)
# Materiały PBR z GLB bez mapy otoczenia potrafią wyjść w Vizardzie prawie czarne (tak było z popiersiem
# w pawilonie). Wtedy model rysujemy bez oświetlenia: tekstury skanów mają już cieniowanie.
GLB_BEZ_SWIATLA = True

T_INTRO, T_LIMIT_CWICZENIA, T_REFLEKSJA, T_OUTRO = 25.0, 235.0, 30.0, 20.0
check(os.path.isdir(A), 'folder assets/wyspa istnieje: ' + A)
MODELE_GLB = []         # wszystkie wczytane modele i klony, dla klawisza L

# Współrzędne jak w wersji przeglądarkowej (web/index.html, Three.js), ale Vizard ma oś z w drugą stronę:
# punkt (x, z) z gry webowej leży tu w (x, -z). Dzięki temu teren, znaleziska i palmy są w tych samych miejscach.
def V(x, z):
    return x, -z

def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def wysokosc(x, z):
    # Ta sama wyspa co w przeglądarce: kopuła z łagodnymi wydmami, brzeg schodzi pod wodę.
    zw = -z
    d = math.hypot(x, zw) / R_WYSPY
    baza = 1.7 * (1 - smooth(.5, 1.05, d)) - 1.2 * smooth(.95, 1.4, d) - .15
    wydmy = (.28 * math.sin(x * .27) * math.cos(zw * .23) + .1 * math.sin(x * .8 + zw * .6)) * (1 - smooth(.55, .95, d))
    return baza + wydmy

START = V(0, 5.5)
PLAZA = [V(-3.3, 3.4), V(-1.1, 2.7), V(1.1, 2.7), V(3.3, 3.4)]   # miejsca odkładania, obok startu

ZNALEZISKA = [
    dict(id=1, x=7, z=-9, typ='obraz', tytul='Dziewiąta fala', meta='Iwan Ajwazowski, 1850, olej na płótnie',
         opis='Na obrazie burza: złamany maszt, kilku ludzi uczepionych drewna, a za nimi rośnie fala. Żeglarze wierzyli, że dziewiąta z kolei jest najgroźniejsza, stąd tytuł. Wyżej słońce przebija się przez chmury i zalewa wodę złotem. To reprodukcja „Dziewiątej fali” Iwana Ajwazowskiego z 1850 roku. Oryginał wisi w Muzeum Rosyjskim w Petersburgu.',
         sekret='Z tyłu tylko surowe płótno na krośnie. Cała ta burza mieści się w cienkiej warstwie farby.',
         zrodlo='Reprodukcja: Wikimedia Commons (Google Art Project), domena publiczna. Rama: Poly Haven, CC0.'),
    dict(id=2, x=-10, z=-3, typ='waza', tytul='Waza apteczna', meta='Hydria z Savony, koniec XVII wieku, majolika',
         opis='Niebieska waza z majoliki, apteczna hydria zrobiona w Savonie we Włoszech pod koniec XVII wieku. Na wstędze napis „Aquæ Plantag:s”, czyli trzymano w niej wodę z babki zwyczajnej. Herbarz Marcina Siennika z 1568 roku zalecał ją na rany i na ból zębów. Uchwyty kończą się głowami dziwnych zwierząt, a u dołu wystaje maszkaron. Jego pyszczek, zatkany korkiem, służył do nalewania. Oryginał jest w Muzeum Farmacji UJ CM w Krakowie, w kolekcji, którą w 1976 roku podarował muzeum londyński aptekarz Mateusz Grabowski.',
         sekret='Z tyłu centaur zabija smoka. Z przodu tego nie widać, tam człowiek trzyma na smyczy smoka o dwóch głowach.',
         zrodlo='Model 3D: Wirtualne Muzea Małopolski, CC0. Muzeum Farmacji UJ CM, nr inw. KGZ 5919, fakty z opisu na muzea.malopolska.pl.'),
    dict(id=3, x=-13, z=9, typ='godlo', tytul='Godło Królestwa Polskiego', meta='Z apteki w Jędrzejowie, 1815-1830, żeliwo i drewno',
         opis='Godło Królestwa Polskiego, odlane z żeliwa. Po 1815 roku takie godła wieszano nad wejściem do aptek, to wisiało w Jędrzejowie. Dwugłowy orzeł trzyma w szponach berło i jabłko, a na piersi ma drewnianą tarczę z Białym Orłem. Oryginał jest w Muzeum Farmacji UJ CM w Krakowie, numer KGZ 5200.',
         sekret='Z tyłu sterczą żelazne haki. Na nich godło wisiało nad drzwiami apteki.',
         zrodlo='Model 3D: Wirtualne Muzea Małopolski, CC0. Opis na podstawie tekstu Katarzyny Jaworskiej (Muzeum Farmacji UJ CM), CC BY 4.0.'),
    dict(id=4, x=4, z=10, typ='stanczyk', tytul='Stańczyk', meta='Jan Matejko, 1862, olej na płótnie',
         opis='Błazen w czerwieni siedzi sam w komnacie, a za drzwiami trwa bal na dworze królowej Bony. Na stole leży list z wiadomością, że Smoleńsk został stracony. Wszyscy się bawią, a jedyny, który rozumie, co to znaczy, to ten, którego nikt nie traktuje poważnie. To „Stańczyk” Jana Matejki z 1862 roku. Oryginał jest w Muzeum Narodowym w Warszawie.',
         sekret='Z tyłu tylko deski ramy. Wróć do przodu i spójrz w prawo: za drzwiami tańczą i nikt nie patrzy w stronę błazna.',
         zrodlo='Obraz: domena publiczna. Model ramy z obrazem: Pedro Belthori, „Wooden art frame - Stańczyk (1862)”, Sketchfab, CC BY 4.0.'),
]
for f in ZNALEZISKA:
    f['x'], f['z'] = V(f['x'], f['z'])
    f['plaski'] = f['typ'] in ('obraz', 'stanczyk')    # obrazy w ramach: trzymane dalej, stoją pionowo na plaży
if mode == 'VR':
    # W goglach nie ma sztucznego chodzenia: kopce leżą łukiem w zasięgu ręki wokół miejsca startu.
    for i, f in enumerate(ZNALEZISKA):
        kat = math.radians(-54 + 36 * i)
        f['x'], f['z'] = START[0] + 2.1 * math.sin(kat), START[1] + 2.1 * math.cos(kat)
    PLAZA = [(START[0] + 1.3 * math.sin(math.radians(k)), START[1] - 1.3 * math.cos(math.radians(k))) for k in (-50, -17, 17, 50)]

# ----- Świat: niebo, słońce, teren, morze -----
ladowanie('niebo, światło, mgła')
viz.clearcolor(.62, .78, .92)
viz.MainView.getHeadLight().intensity(.45)
slonce = viz.addDirectionalLight()
slonce.setEuler([-35, 22, 0])        # popołudnie, słońce nisko
slonce.color([1.0, .87, .68])
slonce.intensity(.9)
# Vizard 8 nie ma viz.fogcolor; kolor mgły ustawia scena. Brak mgły nie psuje gry.
try:
    viz.MainScene.fogColor([.66, .8, .92])
    viz.MainScene.fog(60, 400)
except Exception as blad:
    try:
        viz.fog(60, 400)
    except Exception:
        pass
    print('[MGLA] bez koloru mgly:', blad)

def tekstura(nazwa, powtarzaj=False):
    try:
        t = viz.addTexture(os.path.join(A, nazwa))
        if powtarzaj:
            t.wrap(viz.WRAP_S, viz.REPEAT)
            t.wrap(viz.WRAP_T, viz.REPEAT)
        return t
    except Exception as exc:
        print('Brak tekstury / Missing texture:', nazwa, exc)
        return None

PIASEK = tekstura(os.path.join('coast_sand_01', 'coast_sand_01_diff_1k.jpg'), True)

def zbuduj_teren():
    # Siatka trójkątów nad całą wyspą, wysokość z wysokosc(); piasek powtarza się co 4 m.
    N, R = 110, R_WYSPY * 1.45
    krok = 2 * R / N
    def p(i, j):
        x, z = -R + i * krok, -R + j * krok
        y = wysokosc(x, z)
        nx = wysokosc(x - .3, z) - wysokosc(x + .3, z)
        nz = wysokosc(x, z - .3) - wysokosc(x, z + .3)
        dl = math.sqrt(nx * nx + .36 + nz * nz)
        return (x, y, z), (nx / dl, .6 / dl, nz / dl), (x / 4.0, z / 4.0)
    siatka = [[p(i, j) for j in range(N + 1)] for i in range(N + 1)]
    viz.startLayer(viz.TRIANGLES)
    viz.vertexColor(.98, .93, .84)
    for i in range(N):
        for j in range(N):
            a, b, c, d = siatka[i][j], siatka[i + 1][j], siatka[i + 1][j + 1], siatka[i][j + 1]
            for v in (a, c, b, a, d, c):
                viz.normal(*v[1])
                viz.texCoord(*v[2])
                viz.vertex(*v[0])
    teren = viz.endLayer()
    teren.disable(viz.CULL_FACE)
    if PIASEK:
        teren.texture(PIASEK)
    return teren

ladowanie('teren')
teren = zbuduj_teren()
check(teren is not None, 'teren zbudowany')
check(PIASEK is not None, 'tekstura piasku wczytana')
morze = vizshape.addPlane(size=[900, 900])
morze.setPosition([0, 0, 0])
morze.color([.12, .42, .52])
morze.specular([.6, .6, .6])
morze.shininess(60)
morze.alpha(.88)
log('Morze gotowe')

def wczytaj(sciezka):
    # Wczytuje GLB/glTF z assets/wyspa; None, gdy pliku brak (program działa dalej bez tego modelu).
    pelna = os.path.join(A, sciezka)
    if not os.path.exists(pelna):
        print('Brak modelu / Missing model:', sciezka)
        return None
    try:
        m = viz.addChild(pelna)
    except Exception as exc:
        print('Nie wczytano / Load failed:', sciezka, exc)
        return None
    if GLB_BEZ_SWIATLA:
        m.disable(viz.LIGHTING, op=viz.OP_OVERRIDE)
    MODELE_GLB.append(m)
    try:
        b = m.getBoundingBox()
        check(max(b.width, b.height, b.depth) > 0, 'model %s ma niezerowy rozmiar (%.2f x %.2f x %.2f m)' % (sciezka, b.width, b.height, b.depth))
    except Exception as exc:
        check(False, 'ramka modelu %s: %s' % (sciezka, exc))
    return m

def dopasuj(model, rozmiar, yaw_modelu=0):
    # Obraca model (poprawka osi skanu), skaluje do rozmiaru i centruje w nowej grupie.
    uchwyt = viz.addGroup()
    obrot = viz.addGroup(parent=uchwyt)
    model.setParent(obrot)
    obrot.setEuler([yaw_modelu, 0, 0])
    box = obrot.getBoundingBox(viz.ABS_GLOBAL)       # uchwyt stoi jeszcze w (0,0,0): global = lokalny
    s = rozmiar / max(box.width, box.height, box.depth, 1e-6)
    obrot.setScale([s, s, s])
    box = obrot.getBoundingBox(viz.ABS_GLOBAL)
    cx, cy, cz = box.center
    obrot.setPosition([-cx, -cy, -cz])
    return uchwyt

# ----- Palmy i statek (te same miejsca co w przeglądarce, ziarno 11) -----
PALMY_MODELE = ['01_prosta', '02_wygieta', '03_podwojna', '04_podwojna_wygieta', '05_potrojna', '06_v2', '07_lowpoly']

ladowanie('sprawdzanie plików z assets/wyspa')
PLIKI_GRY = ([os.path.join('palmy', n + '.glb') for n in PALMY_MODELE] +
             [os.path.join('otoczenie', 'ship_pinnace.glb'), os.path.join('fancy_picture_frame_02', 'fancy_picture_frame_02_1k.gltf'),
              'waza.glb', 'stanczyk.glb', 'godlo.glb', os.path.join('obrazy', 'dziewiata_fala.jpg'), os.path.join('obrazy', 'stanczyk.jpg'),
              os.path.join('coast_sand_01', 'coast_sand_01_diff_1k.jpg'), os.path.join('dzwieki', 'tlo_fale.wav')])
for _sciezka in PLIKI_GRY:
    check(os.path.exists(os.path.join(A, _sciezka)), 'plik ' + _sciezka)

def posadz_palmy():
    s = [11]
    def los():
        s[0] = (s[0] * 16807) % 2147483647
        return s[0] / 2147483647.0
    zajete = [(f['x'], f['z'], 3.5) for f in ZNALEZISKA] + [(START[0], START[1], 4)] + [(x, z, 2.5) for x, z in PLAZA]
    zajete += [V(-7, 26) + (4,), V(-26.5, -8.5) + (5,), V(13, 13) + (5.5,)]
    miejsca = []
    def wolne(x, z):
        return (not any(math.hypot(zx - x, zz - z) < r for zx, zz, r in zajete)
                and not any(math.hypot(px - x, pz - z) < 3.2 for px, pz, _, _, _ in miejsca))
    def dodaj(x, z):
        miejsca.append((x, z, 5 + los() ** 1.4 * 5.5, los() * 360, int(los() * len(PALMY_MODELE))))
    for i in range(40):
        if len(miejsca) >= 26:
            break
        a, d = los() * 2 * math.pi, R_WYSPY * (.18 + .62 * math.sqrt(los()))
        x, z = math.cos(a) * d, math.sin(a) * d
        if wolne(x, z):
            dodaj(x, z)
    n = 0
    for i in range(60):
        if n >= 10:
            break
        a, d = los() * 2 * math.pi, R_WYSPY * .38 * math.sqrt(los())
        x, z = math.cos(a) * d, math.sin(a) * d
        if wolne(x, z):
            dodaj(x, z)
            n += 1
    wzory = {}
    for x, z, h, kat, w in miejsca:
        nazwa = PALMY_MODELE[w]
        if nazwa not in wzory:
            wzory[nazwa] = wczytaj(os.path.join('palmy', nazwa + '.glb'))
            if wzory[nazwa] is not None:
                wzory[nazwa].visible(False)
        wzor = wzory[nazwa]
        if wzor is None:
            continue
        p = wzor.clone()
        MODELE_GLB.append(p)
        p.visible(True)
        p.setScale([h / 6.0] * 3)
        p.setPosition([x, wysokosc(x, z) - .1, z])
        p.setEuler([kat, 0, 0])
    print('Palmy / Palms:', len(miejsca))
    check(any(w is not None for w in wzory.values()), 'wczytany co najmniej jeden model palmy (%d z %d)' % (len([w for w in wzory.values() if w is not None]), len(wzory)))

ladowanie('palmy')
posadz_palmy()
ladowanie('statek')
statek = wczytaj(os.path.join('otoczenie', 'ship_pinnace.glb'))
check(statek is not None, 'statek wczytany')
if statek is not None:
    sx, sz = V(-48, -62)
    statek.setPosition([sx, -2.6, sz])
    statek.setEuler([math.degrees(math.atan2(sx, sz)) + 90, 0, 0])    # burtą do wyspy

# ----- Znaleziska, kopce i błyski -----
def zbuduj_znalezisko(f):
    t = f['typ']
    u = None
    if t == 'obraz':
        rama = wczytaj(os.path.join('fancy_picture_frame_02', 'fancy_picture_frame_02_1k.gltf'))
        if rama is not None:
            u = dopasuj(rama, 1.5)
            box = u.getBoundingBox(viz.ABS_GLOBAL)
            plotno = vizshape.addQuad(size=[box.width * .62, box.height * .72])
            plotno.setParent(u)
            plotno.setPosition([0, 0, -box.depth * .12])
            plotno.texture(tekstura(os.path.join('obrazy', 'dziewiata_fala.jpg')))
            plotno.disable(viz.LIGHTING)
            plotno.disable(viz.CULL_FACE)
    elif t == 'waza':
        m = wczytaj('waza.glb')
        u = dopasuj(m, .7) if m else None
    elif t == 'stanczyk':
        m = wczytaj('stanczyk.glb')
        u = dopasuj(m, 1.5, -90) if m else None      # model ma obraz zwrócony w bok
    elif t == 'godlo':
        m = wczytaj('godlo.glb')
        u = dopasuj(m, 1.0, 90) if m else None       # skan ma przód w bok
    check(u is not None, 'znalezisko %d (%s) ma model; inaczej zastępcze pudełko' % (f['id'], t))
    if u is None:
        u = viz.addGroup()
        zast = vizshape.addBox(size=[.8, .5, .6])
        zast.setParent(u)
        zast.color([.69, .5, .25])
    return u

def zakop(f):
    # Przedmiot leży w piasku pod kopcem, wystaje tylko róg. Pozy jak w przeglądarce.
    u = f['uchwyt']
    u.setParent(viz.WORLD)
    y0 = wysokosc(f['x'], f['z'])
    poza = {'obraz': [30, 70, 0], 'stanczyk': [30, 70, 0], 'waza': [40, 0, 80], 'godlo': [-35, -78, 5]}[f['typ']]
    f['y_zakop'] = y0 - (.25 if f['plaski'] else .2)
    u.setPosition([f['x'], f['y_zakop'], f['z']])
    u.setEuler(poza)
    f['kopiec'].setPosition([f['x'], y0 - .04, f['z']])
    f['kopiec'].setScale([1.25, .4, 1.25])
    f['kopiec'].visible(True)
    f['blysk'].setPosition([f['x'], y0 + .6, f['z']])
    f['blysk'].visible(True)
    f.update(stan='zakopany', postep=0.0, sekret_znany=False, przeczytany=False, ponownie=False, miejsce=None, anim=None)
    log('Zakopany %d (%s) w x=%.1f z=%.1f' % (f['id'], f['typ'], f['x'], f['z']))

ladowanie('znaleziska i kopce')
for f in ZNALEZISKA:
    f['uchwyt'] = zbuduj_znalezisko(f)
    k = vizshape.addSphere(radius=1.0, slices=28, stacks=14)
    k.color([.98, .92, .8])
    if PIASEK:
        k.texture(PIASEK)
    f['kopiec'] = k
    b = vizshape.addSphere(radius=.07)
    b.color([1, .86, .45])
    b.emissive([1, .8, .35])
    b.disable(viz.LIGHTING)
    f['blysk'] = b
    zakop(f)

# Uchwyt trzymanego przedmiotu jedzie razem z widokiem (w VR z głową).
trzymak = viz.addGroup()
viz.link(viz.MainView, trzymak)

# ----- Napisy: podpowiedź, napis kinowy, dziennik -----
class Napis:
    # Na monitorze tekst na ekranie; w goglach tekst 3D przed oczami (ekran 2D nie jest widoczny w HMD).
    def __init__(self, gdzie, srodek=False):
        if mode == 'VR':
            self.t = viz.addText3D('')
            self.t.setScale([.045] * 3)
            self.t.alignment(viz.ALIGN_CENTER_CENTER)
            self.t.disable(viz.LIGHTING)
            link = viz.link(viz.MainView, self.t)
            link.preTrans([0, -.35 if not srodek else -.1, 1.6])
        else:
            self.t = viz.addText('', viz.SCREEN)
            self.t.alignment(viz.ALIGN_CENTER_CENTER if srodek else viz.ALIGN_LEFT_TOP)
            # Vizard wymaga trzech współrzędnych także dla tekstu na ekranie (z = 0).
            self.t.setPosition(list(gdzie) + [0])
            self.t.fontSize(30 if srodek else 24)
        self.t.color([1, .98, .92])
        self.t.setBackdrop(viz.BACKDROP_OUTLINE)
        self.t.setBackdropColor([.06, .07, .08])
        self.biezacy = None

    def __call__(self, tekst):
        tekst = tekst or ''
        if tekst != self.biezacy:
            self.biezacy = tekst
            self.t.message(tekst)

ladowanie('napisy i dziennik')
pomoc = Napis([.03, .95])
kino = Napis([.5, .16], srodek=True)

KLAWISZE = ({'kop': 'przytrzymaj grip (chwyt)', 'akcja': 'X', 'odloz': 'Y', 'obrot': 'Przedmiot obraca się sam.'}
            if mode == 'VR' else
            {'kop': 'przytrzymaj lewy przycisk myszy', 'akcja': 'F', 'odloz': 'Q', 'obrot': 'Obracaj go myszką albo strzałkami.'})

TUSZ = [.16, .11, .05]

def tekst3d(rodzic, napis, pos, skala, kolor=TUSZ):
    t = viz.addText3D(napis, parent=rodzic)
    t.alignment(viz.ALIGN_LEFT_TOP)
    t.setPosition(pos)
    t.setScale([skala] * 3)
    t.color(kolor)
    t.disable(viz.LIGHTING)
    return t

class Dziennik:
    # Kartka starego notatnika jako panel 3D: działa tak samo na monitorze i w goglach.
    def __init__(self):
        self.g = viz.addGroup()
        kartka = vizshape.addQuad(size=[1.0, 1.08])
        kartka.setParent(self.g)
        kartka.color([.93, .86, .7])
        kartka.disable(viz.LIGHTING)
        kartka.disable(viz.CULL_FACE)
        L, T = -.44, .5
        self.naglowek = tekst3d(self.g, '', [L, T, -.002], .028, [.35, .24, .12])
        self.tytul = tekst3d(self.g, '', [L, T - .06, -.002], .065)
        self.meta = tekst3d(self.g, '', [L, T - .15, -.002], .026, [.33, .25, .14])
        self.zdjecie = vizshape.addQuad(size=[.34, .25])
        self.zdjecie.setParent(self.g)
        self.zdjecie.setPosition([.24, T - .16, -.003])
        self.zdjecie.disable(viz.LIGHTING)
        self.opis = tekst3d(self.g, '', [L, T - .32, -.002], .028)
        self.dopisek = tekst3d(self.g, '', [L, T - .76, -.002], .027, [.42, .16, .07])
        self.zrodlo = tekst3d(self.g, '', [L, T - .9, -.002], .019, [.33, .25, .14])
        self.przyciski = tekst3d(self.g, '', [L, T - 1.0, -.002], .027, [.25, .1, .04])
        self.g.visible(False)
        self.otwarty = False

    def wypelnij(self, f):
        self.naglowek.message('Dziennik odkryć · Wpis %d' % f['id'])
        self.tytul.message(f['tytul'])
        self.meta.message(textwrap.fill(f['meta'], 30))
        self.opis.message(textwrap.fill(f['opis'], 54))
        self.dopisek.message(textwrap.fill(f['sekret'], 54) if f['sekret_znany']
                             else 'Coś jeszcze? Obróć przedmiot i przyjrzyj mu się z każdej strony.')
        self.zrodlo.message(textwrap.fill(f['zrodlo'], 80))
        self.przyciski.message('%s: odłóż na plażę     %s: obejrzyj jeszcze' % (KLAWISZE['akcja'], KLAWISZE['odloz']))
        obraz = {'obraz': 'dziewiata_fala.jpg', 'stanczyk': 'stanczyk.jpg'}.get(f['typ'])
        if obraz:
            self.zdjecie.texture(tekstura(os.path.join('obrazy', obraz)))
            self.zdjecie.color([.9, .8, .62])           # odbitka w sepii
        self.zdjecie.visible(bool(obraz))

    def otworz(self, f):
        self.wypelnij(f)
        # Kartka staje raz przed widzem i już się nie rusza (w goglach bez przyklejania do głowy).
        m = viz.MainView.getMatrix()
        przod = m.getForward()
        przod = [przod[0], 0, przod[2]]
        dl = math.hypot(przod[0], przod[2]) or 1
        przod = [przod[0] / dl, 0, przod[2] / dl]
        prawo = [przod[2], 0, -przod[0]]
        oko = viz.MainView.getPosition()
        self.g.setPosition([oko[0] + przod[0] * 1.25 + prawo[0] * .32, oko[1] - .05, oko[2] + przod[2] * 1.25 + prawo[2] * .32])
        self.g.setEuler([math.degrees(math.atan2(przod[0], przod[2])) - 12, 0, 0])
        self.g.visible(True)
        self.otwarty = True
        log('Dziennik otwarty: wpis %d, sekret znany: %s' % (f['id'], f['sekret_znany']))

    def zamknij(self):
        if self.otwarty:
            log('Dziennik zamknięty')
        self.g.visible(False)
        self.otwarty = False

dziennik = Dziennik()

def zdarzenie(kod, nazwa):
    fn = globals().get('marker')      # stopka BIOPAC (niżej); w trybie OFF tylko konsola
    if fn is not None:
        fn(kod, nazwa)

# ----- Gracz (desktop) -----
gracz = {'x': START[0], 'z': START[1]}
mysz = {'dx': 0.0, 'dy': 0.0}

@zapis_bledow
def ruch_myszy(e):
    if not mysz.get('sprawdzona'):
        mysz['sprawdzona'] = True
        check(hasattr(e, 'dx') and hasattr(e, 'dy'), 'zdarzenie myszy ma dx i dy (inaczej rozglądanie tylko strzałkami)')
    dx, dy = getattr(e, 'dx', 0.0), getattr(e, 'dy', 0.0)
    # Vizard 8 podaje dx/dy w pikselach (test 18.12: yaw -8400 po 5 s), a CZULOSC liczy na szerokość okna.
    # Przeliczamy na ułamek okna; wartości do 1 traktujemy jak już znormalizowane.
    if abs(dx) > 1 or abs(dy) > 1 or mysz.get('piksele'):
        if not mysz.get('piksele'):
            mysz['piksele'] = True
            log('Mysz: dx/dy w pikselach, przeliczam na szerokość okna')
        w, h = viz.window.getSize()
        dx, dy = dx / max(w, 1), dy / max(h, 1)
    mysz['dx'] += dx
    mysz['dy'] += dy

if mode == 'DESKTOP':
    viz.callback(viz.MOUSE_MOVE_EVENT, ruch_myszy)
    viz.mouse.setTrap(viz.ON)
    viz.mouse.setVisible(viz.OFF)
else:
    vr_link = display[4]
    try:
        vr_link.setOffset([START[0], wysokosc(*START), START[1]])   # podłoga gogli = piasek przy starcie
    except Exception as exc:
        print('Nie ustawiono pozycji w VR / VR offset failed:', exc)

@zapis_bledow
def look():
    # Wywoływane co klatkę przez stopkę: chodzenie i rozglądanie (tylko monitor).
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    dt = min(viz.getFrameElapsed(), .1)
    # Limit na klatkę: skok kursora przy przechwyceniu myszy nie obraca widoku o pół obrotu.
    dx, dy = max(-.15, min(.15, mysz['dx'])), max(-.15, min(.15, mysz['dy']))
    mysz['dx'] = mysz['dy'] = 0.0
    if stan['trzymany'] is not None:
        if not dziennik.otwarty:                    # mysz obraca przedmiot zamiast widoku
            stan['ogl_y'] += dx * 240 + 90 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) - int(viz.key.isDown(viz.KEY_LEFT)))
            stan['ogl_x'] += -dy * 240 + 70 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) - int(viz.key.isDown(viz.KEY_UP)))
            stan['ogl_x'] = max(-85, min(85, stan['ogl_x']))
        return
    yaw += dx * CZULOSC + 55 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) - int(viz.key.isDown(viz.KEY_LEFT)))
    yaw = (yaw + 180) % 360 - 180
    pitch += -dy * CZULOSC * .75 + 40 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) - int(viz.key.isDown(viz.KEY_UP)))
    pitch = max(-80, min(80, pitch))
    przod = int(viz.key.isDown('w')) - int(viz.key.isDown('s'))
    bok = int(viz.key.isDown('d')) - int(viz.key.isDown('a'))
    if przod or bok:
        szybko = 1.6 if viz.key.isDown(viz.KEY_SHIFT_L) else 1.0
        r = math.radians(yaw)
        n = math.hypot(przod, bok)
        vx = (math.sin(r) * przod + math.cos(r) * bok) / n
        vz = (math.cos(r) * przod - math.sin(r) * bok) / n
        nx, nz = gracz['x'] + vx * PREDKOSC * szybko * dt, gracz['z'] + vz * PREDKOSC * szybko * dt
        if math.hypot(nx, nz) < R_WYSPY - 3:         # nie wchodzimy do morza
            gracz['x'], gracz['z'] = nx, nz
        if stan['ruch_start'] is None and stan['sesja'] is not None:
            stan['ruch_start'] = time.monotonic()
    viz.MainView.setPosition([gracz['x'], max(wysokosc(gracz['x'], gracz['z']), .2) + OCZY, gracz['z']])
    viz.MainView.setEuler([yaw, pitch, 0])

def home():
    global yaw, pitch
    if mode == 'DESKTOP':
        yaw = pitch = 0.0
        gracz['x'], gracz['z'] = START
        viz.MainView.setPosition([START[0], wysokosc(*START) + OCZY, START[1]])
        viz.MainView.setEuler([0, 0, 0])

home()

# ----- Celowanie, kopanie, podnoszenie, odkładanie -----
def cel(lista, zasieg=ZASIEG, promien=.9):
    # Najbliższy przedmiot na linii wzroku (w VR wzrok głowy): odległość od promienia < promien.
    oko = viz.MainView.getPosition()
    fw = viz.MainView.getMatrix().getForward()
    naj, naj_d = None, 1e9
    for f, (px, py, pz) in lista:
        v = [px - oko[0], py - oko[1], pz - oko[2]]
        wzdluz = v[0] * fw[0] + v[1] * fw[1] + v[2] * fw[2]
        if wzdluz <= 0 or wzdluz > zasieg + promien:
            continue
        bok = math.sqrt(max(0.0, v[0] ** 2 + v[1] ** 2 + v[2] ** 2 - wzdluz ** 2))
        if bok < promien and wzdluz < naj_d:
            naj, naj_d = f, wzdluz
    return naj

def cel_kopiec():
    return cel([(f, (f['x'], wysokosc(f['x'], f['z']) + .1, f['z'])) for f in ZNALEZISKA if f['stan'] in ('zakopany', 'odkopywany')])

def cel_odlozony():
    return cel([(f, f['uchwyt'].getPosition(viz.ABS_GLOBAL)) for f in ZNALEZISKA if f['stan'] == 'odlozony' and f['anim'] is None], promien=.7)

def kop(f, dt):
    if f['stan'] == 'zakopany':
        f['stan'] = 'odkopywany'
        zdarzenie(20 + f['id'], 'DIG_%d' % f['id'])
    przed = f['postep']
    f['postep'] = min(1.0, f['postep'] + dt / 3.2)
    if int(przed * 10 / 7 * 4) != int(f['postep'] * 10 / 7 * 4):
        log('Kopanie %d: %d%%' % (f['id'], min(100, int(f['postep'] / .7 * 100))))
    e = min(1.0, f['postep'] / .7)
    f['kopiec'].setScale([1.25, max(.03, .4 * (1 - e)), 1.25])
    y0 = wysokosc(f['x'], f['z'])
    f['uchwyt'].setPosition([f['x'], f['y_zakop'] + (y0 + .05 - f['y_zakop']) * e * .6, f['z']])
    if przed < .7 <= f['postep']:
        zdarzenie(60 + f['id'], 'REVEAL_%d' % f['id'])

def podnies(f):
    ponownie = f['stan'] == 'odlozony'
    f['ponownie'] = ponownie
    f['stan'] = 'podniesiony'
    f['blysk'].visible(False)
    f['kopiec'].visible(False)
    u = f['uchwyt']
    m = u.getMatrix(viz.ABS_GLOBAL)
    u.setParent(trzymak)
    u.setMatrix(m, viz.ABS_GLOBAL)
    stan.update(trzymany=f, ogl_x=0.0, ogl_y=0.0, t_podn=time.monotonic())
    log('Podniesione %d (%s), ponownie: %s, pozycja w dłoni %s' % (f['id'], f['typ'], ponownie, u.getPosition()))
    if not ponownie:
        zdarzenie(30 + f['id'], 'FOUND_%d' % f['id'])

def odloz():
    f = stan['trzymany']
    if f is None:
        return
    dziennik.zamknij()
    stan['trzymany'] = None
    ponownie, f['ponownie'] = f['ponownie'], False
    if not ponownie:
        f['miejsce'] = PLAZA[len([z for z in ZNALEZISKA if z['stan'] == 'odlozony'])]
    f['stan'] = 'odlozony'
    if not ponownie:
        zdarzenie(50 + f['id'], 'PLACED_%d' % f['id'])
    u = f['uchwyt']
    m = u.getMatrix(viz.ABS_GLOBAL)
    u.setParent(viz.WORLD)
    u.setMatrix(m, viz.ABS_GLOBAL)
    x, z = f['miejsce']
    # Przodem do miejsca startu; wysokość z ramki bryły, żeby przedmiot stał spodem na piasku.
    kat = math.degrees(math.atan2(START[0] - x, (START[1] - 3) - z))
    od_p, od_q = u.getPosition(viz.ABS_GLOBAL), u.getQuat(viz.ABS_GLOBAL)
    u.setEuler([kat + 180, 0, 0])
    u.setPosition([x, 0, z])
    box = u.getBoundingBox(viz.ABS_GLOBAL)
    do_p, do_q = [x, wysokosc(x, z) - box.ymin + .03, z], u.getQuat(viz.ABS_GLOBAL)
    u.setPosition(od_p, viz.ABS_GLOBAL)
    u.setQuat(od_q, viz.ABS_GLOBAL)
    f['anim'] = {'od_p': od_p, 'od_q': od_q, 'do_p': do_p, 'do_q': do_q, 't': 0.0}
    log('Odłożone %d na plażę w %s, ponownie: %s' % (f['id'], [round(v, 2) for v in do_p], ponownie))
    if ponownie:
        return
    zostalo = len([z for z in ZNALEZISKA if z['stan'] != 'odlozony'])
    if zostalo:
        wskaz('Zostało jeszcze jedno znalezisko. Szukaj błysku.' if zostalo == 1 else
              'Zostały jeszcze %d znaleziska. Szukaj błysków.' % zostalo, 6)
    else:
        stan['wszystkie_od'] = time.monotonic()

def wektor(v, dlugosc, zapas, opis):
    # Vizard powinien zwracać listy 3 (pozycja) albo 4 (kwaternion). Jeśli nie, zapis w logu raz i zapas zamiast błędu.
    try:
        v = list(v)
    except Exception:
        v = []
    if len(v) >= dlugosc:
        return v[:dlugosc]
    if opis not in _zgloszone:
        _zgloszone.add(opis)
        check(False, '%s: oczekiwano %d liczb, jest %r' % (opis, dlugosc, v))
    return list(zapas)

def slerp(a, b, t):
    a, b = wektor(a, 4, b, 'slerp a'), wektor(b, 4, a, 'slerp b')
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = [-x for x in b], -d
    if d > .9995:
        q = [x + (y - x) * t for x, y in zip(a, b)]
    else:
        th = math.acos(d)
        s = math.sin(th)
        q = [(math.sin((1 - t) * th) * x + math.sin(t * th) * y) / s for x, y in zip(a, b)]
    n = math.sqrt(sum(x * x for x in q)) or 1
    return [x / n for x in q]

def euler_quat(yaw_d, pitch_d):
    t = vizmat.Transform()
    t.setEuler([yaw_d, pitch_d, 0])
    return t.getQuat()

def trzymany_klatka(dt, czas):
    f = stan['trzymany']
    if f is None:
        return
    u = f['uchwyt']
    if mode == 'VR' or (not dziennik.otwarty and time.monotonic() - stan['t_podn'] < 1.0):
        stan['ogl_y'] += dt * 20                # w goglach przedmiot obraca się sam; na monitorze na start pokazuje się z boku
    dyst = 1.9 if f['plaski'] else 1.3
    cel_p = [-.55 * dyst if dziennik.otwarty else 0, -.05, dyst]   # przy otwartym dzienniku przedmiot stoi z lewej
    oy = stan['ogl_y'] if not f['plaski'] else 15 * math.sin(czas * .4) + stan['ogl_y']
    cel_q = euler_quat(oy, stan['ogl_x'])
    k = 1 - math.exp(-dt * 5)
    cel_q = wektor(cel_q, 4, [0, 0, 0, 1], 'euler_quat (vizmat)')
    p = wektor(u.getPosition(), 3, cel_p, 'getPosition trzymanego')
    u.setPosition([p[i] + (cel_p[i] - p[i]) * k for i in range(3)])
    u.setQuat(slerp(wektor(u.getQuat(), 4, cel_q, 'getQuat trzymanego'), cel_q, k))
    if not f['sekret_znany'] and time.monotonic() - stan['t_podn'] > 1.5:
        if math.cos(math.radians(stan['ogl_y'])) < -.6 or abs(stan['ogl_x']) > 63:
            f['sekret_znany'] = True
            log('Sekret %d odkryty (obrót y=%.0f, x=%.0f)' % (f['id'], stan['ogl_y'], stan['ogl_x']))
            zdarzenie(70 + f['id'], 'SECRET_%d' % f['id'])
            wskaz('Ukryty szczegół zapisany w dzienniku.', 4)
            if dziennik.otwarty:
                dziennik.wypelnij(f)

def animacje_klatka(dt):
    for f in ZNALEZISKA:
        a = f['anim']
        if a is None:
            continue
        a['t'] = min(1.0, a['t'] + dt / 1.8)
        e = a['t'] * a['t'] * (3 - 2 * a['t'])
        od_p, do_p = wektor(a['od_p'], 3, a['do_p'], 'animacja od_p'), wektor(a['do_p'], 3, a['od_p'], 'animacja do_p')
        f['uchwyt'].setPosition([od_p[i] + (do_p[i] - od_p[i]) * e for i in range(3)], viz.ABS_GLOBAL)
        f['uchwyt'].setQuat(slerp(a['od_q'], a['do_q'], e), viz.ABS_GLOBAL)
        if a['t'] >= 1:
            f['anim'] = None

@zapis_bledow
def akcja():
    # F (albo X w goglach): podnieś, otwórz dziennik, odłóż. Tylko w trakcie sesji.
    log('Akcja (F/X): etap %s, trzymany %s, dziennik %s' % (stan['etap'], stan['trzymany'] and stan['trzymany']['id'], dziennik.otwarty))
    if stan['sesja'] is None:
        log('Akcja poza sesją: najpierw ENTER (w goglach A)')
        return
    f = stan['trzymany']
    if f is not None:
        if dziennik.otwarty:
            odloz()
        elif time.monotonic() - stan['t_podn'] > .6:
            dziennik.otworz(f)
            if not f['przeczytany']:
                f['przeczytany'] = True
                zdarzenie(40 + f['id'], 'LABEL_%d' % f['id'])
        return
    c = cel_kopiec()
    if c is not None and c['postep'] >= .7:
        podnies(c)
        return
    o = cel_odlozony()
    if o is not None:
        podnies(o)

@zapis_bledow
def wstecz():
    # Q (albo Y): z dziennika wraca do oglądania, przy oglądaniu odkłada przedmiot.
    log('Wstecz (Q/Y): trzymany %s, dziennik %s' % (stan['trzymany'] and stan['trzymany']['id'], dziennik.otwarty))
    if dziennik.otwarty:
        dziennik.zamknij()
    elif stan['trzymany'] is not None and time.monotonic() - stan['t_podn'] > .6:
        odloz()

vizact.onkeydown('f', akcja)
vizact.onkeydown('q', wstecz)

class WejscieVR:
    # Grip trzymany = kopanie; X = akcja; Y = wstecz. Każdy przycisk sprawdzany osobno, brak jednego nie wyłącza reszty.
    def __init__(self):
        self.poprz = {}
        self.ostrzezono = set()

    def stan_przycisku(self, reka, nazwa):
        try:
            r = display[1].getRightHand() if reka == 'P' else display[1].getLeftHand()
            return bool(r is not None and r.getInputState(getattr(display[1], nazwa)))
        except Exception as exc:
            if nazwa not in self.ostrzezono:
                self.ostrzezono.add(nazwa)
                print('Przycisk niedostępny / Button unavailable:', nazwa, exc)
            return False

    def nowe(self, reka, nazwa):
        teraz = self.stan_przycisku(reka, nazwa)
        bylo = self.poprz.get(nazwa, True)        # przytrzymany przy starcie nie liczy się jako naciśnięcie
        self.poprz[nazwa] = teraz
        return teraz and not bylo

vr_wejscie = WejscieVR() if mode == 'VR' else None

def kopanie_wcisniete():
    if mode == 'VR':
        return vr_wejscie.stan_przycisku('P', 'CONTROLLER_SQUEEZE_BUTTON')
    return bool(viz.mouse.getState() & viz.MOUSEBUTTON_LEFT)

# ----- Przebieg sesji -----
stan = {'sesja': None, 'etap': None, 't_etapu': 0.0, 'trzymany': None, 'ogl_x': 0.0, 'ogl_y': 0.0, 't_podn': 0.0,
        'wskazowka': None, 'wsk_do': 0.0, 'ruch_start': None, 'wszystkie_od': None, 'brudny': False}

def wskaz(tekst, sek):
    stan['wskazowka'], stan['wsk_do'] = tekst, time.monotonic() + sek

if mode == 'VR':
    SAMOUCZEK = [(0, 7, 'Witaj na Wyspie odkryć. Odpręż się i poczuj jak poszukiwacz skarbów.'),
                 (7, 16, 'Wokół Ciebie są kopce piasku. Spójrz na kopiec i przytrzymaj grip, żeby kopać.\nX podnosi znalezisko.'),
                 (16, 25, 'Przedmiot obraca się w dłoni sam. X otwiera dziennik, Y odkłada.')]
else:
    SAMOUCZEK = [(0, 7, 'Witaj na Wyspie odkryć. Odpręż się i poczuj jak poszukiwacz skarbów.'),
                 (7, 16, 'Stań przy kopcu, przytrzymaj lewy przycisk myszy i kop. F podnosi znalezisko.\nObracaj je swobodnie myszką, aby dostrzec więcej szczegółów.'),
                 (16, 25, 'W A S D, aby chodzić. Rozejrzyj się za błyskiem nad piaskiem i podejdź bliżej.')]

def nowa_sesja(t0):
    log('Nowa sesja: znaleziska zakopane, gracz na starcie')
    stan.update(sesja=t0, etap='wprowadzenie', t_etapu=0.0, trzymany=None, wskazowka=None, ruch_start=None, wszystkie_od=None, brudny=True)
    dziennik.zamknij()
    for f in ZNALEZISKA:
        zakop(f)
    home()

def scena_reset():
    log('Reset sceny do stanu przed startem')
    stan.update(sesja=None, etap=None, trzymany=None, wskazowka=None, brudny=False)
    dziennik.zamknij()
    for f in ZNALEZISKA:
        zakop(f)
    kino('')
    home()

def zmien_etap(etap, t, kod, nazwa, napis):
    log('Etap: %s -> %s po %.1f s sesji' % (stan['etap'], etap, t))
    stan['etap'], stan['t_etapu'] = etap, t
    zdarzenie(kod, nazwa)
    kino(napis)

def puls_stanu():
    oko = viz.MainView.getPosition()
    try:
        fps = '%.0f' % (1.0 / max(viz.getFrameElapsed(), 1e-6))
    except Exception:
        fps = '?'
    t = time.monotonic() - stan['sesja'] if stan['sesja'] is not None else 0.0
    znal = ' '.join('%d:%s%s' % (f['id'], f['stan'][:4], ' %d%%' % int(f['postep'] / .7 * 100) if f['stan'] == 'odkopywany' else '') for f in ZNALEZISKA)
    log('STAN etap=%s t=%.0fs oko=(%.1f, %.1f, %.1f) yaw=%.0f trzymany=%s dziennik=%s fps=%s | %s' % (
        stan['etap'], t, oko[0], oko[1], oko[2], yaw, stan['trzymany'] and stan['trzymany']['id'], dziennik.otwarty, fps, znal))

def stan_gry():
    # K: pełny zrzut stanu do logu.
    puls_stanu()
    for f in ZNALEZISKA:
        log('  znalezisko %d %s: stan=%s postep=%.2f sekret=%s czytane=%s miejsce=%s poz=%s' % (
            f['id'], f['typ'], f['stan'], f['postep'], f['sekret_znany'], f['przeczytany'], f['miejsce'],
            [round(v, 2) for v in f['uchwyt'].getPosition(viz.ABS_GLOBAL)]))
    log('  modele GLB: %d, bez oświetlenia: %s, nieudane checki: %d' % (len(MODELE_GLB), GLB_BEZ_SWIATLA, len(_nieudane_checki)))

def przelacz_swiatlo_glb():
    # L: modele GLB z oświetleniem sceny albo bez (gdy wychodzą czarne).
    global GLB_BEZ_SWIATLA
    GLB_BEZ_SWIATLA = not GLB_BEZ_SWIATLA
    for m in MODELE_GLB:
        if GLB_BEZ_SWIATLA:
            m.disable(viz.LIGHTING, op=viz.OP_OVERRIDE)
        else:
            m.enable(viz.LIGHTING, op=viz.OP_OVERRIDE)
    log('L: modele GLB %s oświetlenia (%d modeli)' % ('BEZ' if GLB_BEZ_SWIATLA else 'Z', len(MODELE_GLB)))

def teleport_do_kopca():
    # N: staje 1,8 m przed najbliższym nieodłożonym znaleziskiem, przodem do niego (szybki test na monitorze).
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    zostale = [f for f in ZNALEZISKA if f['stan'] in ('zakopany', 'odkopywany')]
    if not zostale:
        log('N: wszystkie znaleziska wykopane')
        return
    f = zostale[0]
    gracz['x'], gracz['z'] = f['x'], f['z'] - 1.8
    yaw, pitch = 0.0, 35.0
    log('N: teleport do kopca %d (%s)' % (f['id'], f['typ']))

vizact.onkeydown('k', zapis_bledow(stan_gry))
vizact.onkeydown('l', zapis_bledow(przelacz_swiatlo_glb))
vizact.onkeydown('n', zapis_bledow(teleport_do_kopca))

if mode == 'VR':
    for _nazwa in ('CONTROLLER_SQUEEZE_BUTTON', 'CONTROLLER_X_BUTTON', 'CONTROLLER_Y_BUTTON', 'CONTROLLER_A_BUTTON', 'CONTROLLER_B_BUTTON', 'CONTROLLER_TRIGGER_BUTTON'):
        check(hasattr(display[1], _nazwa), 'OpenXR zna przycisk ' + _nazwa)

@zapis_bledow
def scena_update():
    dt = min(viz.getFrameElapsed(), .1)
    czas = viz.tick()
    for f in ZNALEZISKA:            # błysk nad kopcem pulsuje powoli
        if f['blysk'].getVisible():
            f['blysk'].alpha(.55 + .45 * math.sin(czas * 2.2 + f['id']))
    if czas - stan.get('puls', -99) >= 5:
        stan['puls'] = czas
        puls_stanu()
    animacje_klatka(dt)
    trzymany_klatka(dt, czas)
    if mode == 'VR':
        if vr_wejscie.nowe('L', 'CONTROLLER_X_BUTTON'):
            akcja()
        if vr_wejscie.nowe('L', 'CONTROLLER_Y_BUTTON'):
            wstecz()
    sesja = globals().get('started')          # ustawiane przez start() w stopce
    if sesja is None:
        if globals().get('zakonczono'):
            pomoc('')
            dziennik.zamknij()
            kino('Dziękuję za wspólny spacer.\nR: jeszcze raz     ESC: wyjście')
        else:
            if stan['brudny'] or stan['sesja'] is not None:
                scena_reset()
            pomoc('Wyspa odkryć\nENTER (w goglach A): start     ESC: wyjście')
        stan['sesja'] = None
        return
    if stan['sesja'] != sesja:
        nowa_sesja(sesja)
        kino('')
    t = time.monotonic() - sesja
    te = t - stan['t_etapu']
    etap = stan['etap']
    if etap == 'wprowadzenie' and t >= T_INTRO:
        zmien_etap('cwiczenie', t, 15, 'EXERCISE', '')
    elif etap in ('wprowadzenie', 'cwiczenie') and stan['trzymany'] is None and (
            t >= T_LIMIT_CWICZENIA or (stan['wszystkie_od'] and time.monotonic() - stan['wszystkie_od'] > 2.5)):
        zmien_etap('refleksja', t, 16, 'REFLECTION',
                   'Co zobaczyłeś najpierw, zanim wyłoniła się całość?\nCzy historia z dziennika coś w tym zmieniła?')
    elif etap == 'refleksja' and te >= T_REFLEKSJA and stan['trzymany'] is None:
        zmien_etap('outro', t, 17, 'OUTRO', 'Fale wracają na brzeg. Posłuchaj ich jeszcze przez chwilę.')
    elif etap == 'outro' and te >= T_OUTRO and stan['trzymany'] is None:
        dziennik.zamknij()
        globals()['end']()
        return
    # Kopanie i podpowiedzi
    kontekst = None
    f = stan['trzymany']
    if f is not None:
        kontekst = '' if dziennik.otwarty else '%s: zbadaj (dziennik)     %s: odłóż\n%s' % (KLAWISZE['akcja'], KLAWISZE['odloz'], KLAWISZE['obrot'])
    elif stan['etap'] in ('wprowadzenie', 'cwiczenie'):
        c = cel_kopiec()
        if c is not None:
            if c['postep'] < .7 and kopanie_wcisniete():
                kop(c, dt)
            if c['postep'] >= .7:
                kontekst = 'Coś tu jest. %s podnosi znalezisko.' % KLAWISZE['akcja']
            else:
                kontekst = ('Kopiesz... %d%%' % int(c['postep'] / .7 * 100)) if kopanie_wcisniete() else 'Kopiec piasku: %s, żeby kopać.' % KLAWISZE['kop']
    if f is None and kontekst is None:
        o = cel_odlozony()
        if o is not None:
            kontekst = '%s. %s: weź do ręki i obejrzyj jeszcze raz.' % (o['tytul'], KLAWISZE['akcja'])
    if kontekst is None:
        if stan['wskazowka'] and time.monotonic() < stan['wsk_do']:
            kontekst = stan['wskazowka']
        elif etap == 'wprowadzenie':
            kontekst = next((s for od, do, s in SAMOUCZEK if od <= t < do), '')
    pomoc(kontekst)

vizact.onupdate(0, scena_update)

# Tło: fale (CC0, assets/wyspa/dzwieki/LICENCJA.txt). Vizard nie odtwarza OGG, stąd kopia WAV.
# Bez dźwięku program działa dalej.
try:
    fale = viz.addAudio(os.path.join(A, 'dzwieki', 'tlo_fale.wav'))
    fale.loop(viz.ON)
    fale.volume(.5)
    fale.play()
    log('Dźwięk fal uruchomiony (jeśli wyżej jest ERROR audio, nie gra)')
except Exception as exc:
    print('Brak dźwięku fal / Wave sound unavailable:', exc)
# ----------------------------------
# ----- BIOPAC FOOTER / STOPKA BIOPAC -----
# NDT: WorldViz biopacndt. TTL: physical parallel port via vizparallel.
# NDT: zdarzenia sieciowe. TTL: fizyczny port LPT przez vizparallel.
from collections import deque

server = None
ttl = None
marker_failed = False
ttl_queue = deque()
ttl_state = 'IDLE'
ttl_deadline = 0.0

def marker_error(exc):
    global marker_failed, ttl_state
    marker_failed = True
    ttl_queue.clear()
    ttl_state = 'IDLE'
    print('MARKER ERROR / BLAD MARKERA:', MARKER_MODE, exc)
    if ttl is not None:
        try:
            ttl.write(0, TTL_PORT)
        except Exception as reset_error:
            print('TTL ZERO FAILED / BLAD ZEROWANIA:', reset_error)

if MARKER_MODE not in ('OFF', 'TTL', 'NDT'):
    raise ValueError('MARKER_MODE must be OFF, TTL or NDT')

try:
    if MARKER_MODE == 'NDT':
        import biopacndt
        server = biopacndt.AcqNdtQuickConnect()
        if server is None:
            raise RuntimeError('No AcqKnowledge server / Brak serwera')
    elif MARKER_MODE == 'TTL':
        if type(TTL_PORT) is not int or TTL_PORT <= 0:
            raise ValueError('Set verified TTL_PORT / Ustaw sprawdzony TTL_PORT')
        if TTL_PULSE_SECONDS <= 0 or TTL_GAP_SECONDS <= 0:
            raise ValueError('TTL times must be positive / Czasy TTL musza byc dodatnie')
        import vizparallel
        ttl = vizparallel
        ttl.write(0, TTL_PORT)
    print('MARKER MODE / TRYB:', MARKER_MODE, '(verify recording / sprawdz zapis)')
except Exception as exc:
    marker_error(exc)

def ttl_tick():
    # Serialize pulses and leave a zero gap / Kolejkuj impulsy i rozdzielaj zerem.
    global ttl_state, ttl_deadline
    if MARKER_MODE != 'TTL' or marker_failed:
        return
    now = time.monotonic()
    try:
        if ttl_state == 'HIGH' and now >= ttl_deadline:
            ttl.write(0, TTL_PORT)
            ttl_state = 'GAP'
            ttl_deadline = time.monotonic() + TTL_GAP_SECONDS
        elif ttl_state == 'GAP' and now >= ttl_deadline:
            ttl_state = 'IDLE'
        if ttl_state == 'IDLE' and ttl_queue:
            code, name = ttl_queue.popleft()
            ttl.write(code, TTL_PORT)
            sent = time.monotonic()
            ttl_state = 'HIGH'
            ttl_deadline = sent + TTL_PULSE_SECONDS
            print('TTL WRITE / ZAPIS', sent, code, name)
    except Exception as exc:
        marker_error(exc)

def marker(code, name):
    if type(code) is not int or not 1 <= code <= 255:
        raise ValueError('Marker code must be 1..255 / Kod musi byc 1..255')
    print('MARKER REQUEST / ZADANIE', time.monotonic(), MARKER_MODE, code, name)
    if MARKER_MODE == 'OFF':
        return
    if marker_failed:
        print('NOT SENT / NIE WYSLANO:', code, name)
        return
    if MARKER_MODE == 'NDT':
        try:
            server.insertGlobalEvent('stimulus', str(code), name)
        except Exception as exc:
            marker_error(exc)
    else:
        ttl_queue.append((code, name))
        if ttl_state == 'IDLE':
            ttl_tick()
        else:
            print('TTL QUEUED / W KOLEJCE:', code, name)

def marker_shutdown():
    if MARKER_MODE == 'TTL' and ttl is not None:
        if ttl_state == 'HIGH' or ttl_queue:
            print('TTL interrupted / Przerwany impuls lub kolejka:', len(ttl_queue))
        ttl_queue.clear()
        try:
            ttl.write(0, TTL_PORT)
        except Exception as exc:
            marker_error(exc)

started = None
zakonczono = False   # po END: komunikat zakończenia zostaje do R albo ESC

def start():
    global started, zakonczono
    if not closing and started is None:
        zakonczono = False
        started = time.monotonic()
        marker(1,'START')

def end():
    global started, zakonczono
    if started is not None:
        started = None
        zakonczono = True
        marker(2,'END')

def abort():
    global started
    if started is not None:
        started = None
        marker(4,'ABORT')

def reset():
    global zakonczono
    if closing:
        return
    abort()
    zakonczono = False
    home()
    marker(5,'RESET')

def test_marker():
    if not closing:
        marker(3,'TEST')

def update():
    ttl_tick()
    if closing:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    look()
    buttons.update()
    if started is not None and time.monotonic() - started >= SESSION_SECONDS:
        end()

buttons = ControllerButtons(display, [
    ('CONTROLLER_A_BUTTON',start),
    ('CONTROLLER_TRIGGER_BUTTON',test_marker),
    ('CONTROLLER_B_BUTTON',end),
])
vizact.onkeydown(viz.KEY_RETURN,start)
vizact.onkeydown(' ',test_marker)
vizact.onkeydown('e',end)
vizact.onkeydown('r',reset)
vizact.onkeydown(viz.KEY_HOME,home)
closing = False

def request_exit():
    global closing
    if closing:
        return
    closing = True
    abort()
    # update() drains queued TTL pulses before quit / zakoncz impulsy przed wyjsciem.

def on_exit():
    # Forced close can truncate TTL; always try to reset to zero.
    # Wymuszone zamkniecie moze skrocic impuls; sprobuj wyzerowac.
    if not closing:
        abort()
    marker_shutdown()

vizact.onkeydown(viz.KEY_ESCAPE, request_exit)
viz.callback(viz.EXIT_EVENT,on_exit)
vizact.onupdate(0,update)
print('ENTER/A: START | SPACE/trigger: TEST | E/B: END | R: RESET | HOME: view | ESC: exit')
ladowanie('koniec ładowania, gra czeka na ENTER')
if _nieudane_checki:
    _do_logu('[PODSUMOWANIE] nieudane checki: %d\n  - %s' % (len(_nieudane_checki), '\n  - '.join(_nieudane_checki)))
else:
    _do_logu('[PODSUMOWANIE] wszystkie checki przy ładowaniu OK')
