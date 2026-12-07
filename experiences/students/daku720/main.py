# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dawid K. s35108
# SPDX-License-Identifier: GPL-3.0-only
# Project: Pawilon trzech głosów
# Na podstawie: XR Living Lab template/main.py (GPL-3.0), zmodyfikowano 2026-12-07.
# Zmiany: sekcja TWOJA SCENA (pawilon nad wodą, dzieło generatywne, sekwencja trzech opinii).
"""XR Living Lab - minimal Vizard 8.3.1 starter / minimalny szablon.
No external assets or BIOPAC required / Bez zewnetrznych zasobow i BIOPAC.
"""
# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import viz
import vizact
import vizinput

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
SESSION_SECONDS = 300

display = start_display()
mode = display[0]
# Desktop: arrows rotate view. VR: physical head tracking, no artificial motion.
# Desktop: strzalki obracaja widok. VR: sledzenie glowy, bez sztucznego ruchu.
yaw = pitch = 0.0

def look():
    global yaw, pitch
    if mode != 'DESKTOP':
        return
    dt = min(viz.getFrameElapsed(), .1)
    yaw += 55 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) - int(viz.key.isDown(viz.KEY_LEFT)))
    pitch += 40 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) - int(viz.key.isDown(viz.KEY_UP)))
    pitch = max(-80, min(80, pitch))
    viz.MainView.setEuler([yaw, pitch, 0])

def home():
    global yaw, pitch
    if mode == 'DESKTOP':
        yaw = pitch = 0.0
        viz.MainView.setPosition([0, 1.55, 0])
        viz.MainView.setEuler([0, 0, 0])

# ----- YOUR SCENE / TWOJA SCENA -----
# Pawilon trzech głosów (Dawid K. s35108, 2026).
# Ćwiczenie 6 z katalogu kursu „Dzieło pozostaje, oceny się zmieniają”
# (MBCT, decentracja) w środowisku realistycznym nr 10 „Pawilon nad wodą”.
# Pawilon jest generowany kodem (vizshape). Dzieło: marmurowe popiersie
# „Marble Bust 01” (Rico Cilliers, Poly Haven, CC0) z katalogu assets/;
# gdy pliku brak, wczytywane jest zapasowe dzieło generatywne.
# Dzieło jest statyczne: zmieniają się tylko opinie, nigdy samo dzieło.
# Kamera nie jest przesuwana przez program; brak migotania, zmiany są powolne.
import math
import os
import random

WATER_Y = -0.35        # poziom wody; podłoga pawilonu jest na wysokości 0
ART_Z = 3.2            # odległość dzieła od punktu widzenia (m)
ART_Y = 1.5            # środek dzieła, mniej więcej na wysokości oczu
COKOL_H = 1.0         # wysokość cokołu pod popiersiem (m)
BUST_HEIGHT = 0.85     # docelowa wysokość popiersia po skalowaniu (m)
BUST_YAW = 0.0         # obrót popiersia wokół osi pionowej, tak by patrzyło na widza
# Ścieżka względna, liczona od położenia skryptu (działa w każdym klonie).
KATALOG = os.path.dirname(os.path.abspath(__file__))
BUST_PATH = os.path.join(KATALOG, 'assets', 'marble_bust_01', 'marble_bust_01_1k.gltf')

KOLORY = {
    'ochra':   [.85, .62, .25],
    'granat':  [.12, .22, .45],
    'koral':   [.90, .45, .38],
    'kosc':    [.93, .90, .84],
    'morski':  [.20, .50, .50],
    'drewno':  [.55, .42, .30],
    'kamien':  [.80, .79, .76],
    'woda':    [.23, .38, .45],
}

viz.clearcolor(.74, .81, .86)
viz.MainView.getHeadLight().intensity(.55)
slonce = viz.addDirectionalLight()
slonce.setEuler([35, 50, 0])
slonce.color([1.0, .94, .84])
slonce.intensity(.75)

def dodaj(node, parent, kolor, pos=None, euler=None):
    node.setParent(parent)
    node.color(kolor)
    if pos is not None:
        node.setPosition(pos)
    if euler is not None:
        node.setEuler(euler)
    return node

def zbuduj_dzielo(parent):
    # Wieloznaczna abstrakcja: pierścienie, rdzeń, linia i „rój” punktów.
    # Ziarno losowania jest stałe, więc dzieło wygląda zawsze tak samo.
    art = viz.addGroup(parent=parent)
    art.setPosition([0, ART_Y, ART_Z])
    dodaj(vizshape.addTorus(radius=.55, tubeRadius=.035, axis=vizshape.AXIS_Z), art, KOLORY['ochra'])
    dodaj(vizshape.addTorus(radius=.36, tubeRadius=.05, axis=vizshape.AXIS_Z), art, KOLORY['granat'], euler=[35, 20, 0])
    dodaj(vizshape.addSphere(radius=.15), art, KOLORY['koral'], pos=[.10, .06, 0])
    dodaj(vizshape.addCylinder(height=1.1, radius=.012), art, KOLORY['kosc'], euler=[0, 0, -28])
    dodaj(vizshape.addQuad(size=[.45, .45]), art, KOLORY['morski'], pos=[-.25, -.20, -.12], euler=[20, 0, 15])
    los = random.Random(2026)
    paleta = [KOLORY['ochra'], KOLORY['koral'], KOLORY['kosc'], KOLORY['morski']]
    for i in range(11):
        kat = i * 2.39996              # kąt złoty: spiralny, „naturalny” układ
        r = .12 + .05 * i
        pos = [r * math.cos(kat), r * math.sin(kat), los.uniform(-.15, .15)]
        dodaj(vizshape.addSphere(radius=los.uniform(.025, .07)), art, los.choice(paleta), pos=pos)
    return art

def zbuduj_swiat(parent):
    # Pomost pawilonu: od wody do poziomu 0 (podłoga w VR).
    dodaj(vizshape.addBox(size=[7, -WATER_Y, 7]), parent, KOLORY['drewno'], pos=[0, WATER_Y / 2, 1.5])
    # Cztery smukłe kolumny i lekki dach.
    for x in (-3.2, 3.2):
        for z in (-1.7, 4.7):
            dodaj(vizshape.addCylinder(height=3.0, radius=.09), parent, KOLORY['kamien'], pos=[x, 1.5, z])
    dach = dodaj(vizshape.addBox(size=[7.2, .12, 7.2]), parent, [.72, .71, .68], pos=[0, 3.06, 1.5])
    dach.disable(viz.LIGHTING)      # spód dachu nie jest oświetlony; bez tego był czarny
    # Cokół i dzieło: popiersie z assets/ albo zapasowa abstrakcja generatywna.
    if not zbuduj_popiersie(parent):
        dodaj(vizshape.addBox(size=[.7, .8, .7]), parent, KOLORY['kamien'], pos=[0, .4, ART_Z])
        zbuduj_dzielo(parent)

DZIELO = {'popiersie': False}   # które dzieło zostało wczytane (dobór opinii)

def zbuduj_popiersie(parent):
    # Wczytuje model, skaluje go do BUST_HEIGHT i stawia na cokole.
    # Zwraca False, gdy pliku nie ma albo model jest pusty.
    if not os.path.exists(BUST_PATH):
        print('Brak modelu popiersia, dzieło zapasowe:', BUST_PATH)
        return False
    model = viz.addChild(BUST_PATH)
    box = model.getBoundingBox()
    if box.height <= 0:
        model.remove()
        print('Model popiersia pusty, dzieło zapasowe')
        return False
    dodaj(vizshape.addBox(size=[.55, COKOL_H, .55]), parent, [.36, .37, .40], pos=[0, COKOL_H / 2, ART_Z])
    s = BUST_HEIGHT / box.height
    cx, cy, cz = box.center
    uchwyt = viz.addGroup(parent=parent)
    uchwyt.setPosition([0, COKOL_H, ART_Z])
    uchwyt.setEuler([BUST_YAW, 0, 0])
    model.setParent(uchwyt)
    model.setScale([s, s, s])
    model.setPosition([-cx * s, -box.ymin * s, -cz * s])
    # Materiał PBR z glTF bez mapy otoczenia renderował się prawie na czarno.
    # Bez oświetlenia widać oryginalną teksturę skanu (zawiera już cieniowanie).
    model.disable(viz.LIGHTING, op=viz.OP_OVERRIDE)
    # Loader glTF kładł mapę normalnych na jednostkę 0 (granatowy odcień).
    # Wymuszamy teksturę koloru marmuru (diffuse) na jednostce 0.
    diff = viz.addTexture(os.path.join(os.path.dirname(BUST_PATH), 'textures', 'marble_bust_01_diff_1k.jpg'))
    model.texture(diff, unit=0, op=viz.OP_OVERRIDE)
    if not DZIELO['popiersie']:
        for u in range(3):     # diagnostyka: jakie tekstury są na jednostkach 0-2
            try:
                t = model.getTexture(unit=u)
                print('Tekstura jednostka', u, ':', t.getFilename() if t else None)
            except Exception as exc:
                print('Tekstura jednostka', u, ': brak odczytu', exc)
        print('Popiersie wczytane / Bust loaded:', os.path.relpath(BUST_PATH, KATALOG), 'skala %.3f' % s)
    DZIELO['popiersie'] = True
    return True

def zbuduj_wzgorza(parent):
    # Odległe, łagodne wzgórza dookoła jeziora. Środek kuli leży na poziomie
    # wody, więc dolna połowa prześwituje przez wodę jak odbicie; dlatego
    # wzgórza nie są kopiowane do grupy odbicia (inaczej z-fighting).
    los = random.Random(10)
    for i in range(14):
        kat = math.radians(i * 360.0 / 14 + los.uniform(-8, 8))
        dyst = los.uniform(60, 100)
        wzgorze = vizshape.addSphere(radius=1.0, slices=32, stacks=16)
        mgla = (dyst - 60) / 40.0       # dalsze wzgórza są bardziej niebieskawe
        kolor = [.40 + .20 * mgla, .50 + .17 * mgla, .44 + .28 * mgla]
        dodaj(wzgorze, parent, kolor, pos=[dyst * math.sin(kat), WATER_Y, dyst * math.cos(kat)])
        wzgorze.setScale([los.uniform(14, 24), los.uniform(3, 6), los.uniform(10, 18)])

swiat = viz.addGroup()
zbuduj_swiat(swiat)
zbuduj_wzgorza(swiat)

# Odbicie: lustrzana kopia sceny pod półprzezroczystą wodą (bez shaderów).
odbicie = viz.addGroup()
zbuduj_swiat(odbicie)
odbicie.setScale([1, -1, 1])
odbicie.setPosition([0, 2 * WATER_Y, 0])
odbicie.disable(viz.CULL_FACE, op=viz.OP_OVERRIDE)
odbicie.disable(viz.LIGHTING, op=viz.OP_OVERRIDE)

woda = vizshape.addPlane(size=[400, 400])
woda.setPosition([0, WATER_Y, 0])
woda.color(KOLORY['woda'])
woda.disable(viz.LIGHTING)
woda.alpha(.72)

# Trzy wiarygodne, różne opinie o tym samym dziele (tekst 3D nad dziełem).
OPINIE_POPIERSIE = [
    'Ktoś mówi:\n"Zimna, martwa kopia. Nic tu nowego."',
    'Ktoś inny mówi:\n"Ta twarz jest taka spokojna. Aż chce się zwolnić."',
    'Jeszcze ktoś mówi:\n"Proporcje i obróbka marmuru są po prostu mistrzowskie."',
]
OPINIE_ABSTRAKCJA = [
    'Ktoś mówi:\n"To przypadkowe kształty. Nic tu nie ma."',
    'Ktoś inny mówi:\n"To wygląda jak oko albo kwiat. Jakby na mnie patrzyło."',
    'Jeszcze ktoś mówi:\n"Ciepłe kolory równoważą chłodne. To przemyślana kompozycja."',
]
OPINIE = OPINIE_POPIERSIE if DZIELO['popiersie'] else OPINIE_ABSTRAKCJA
ORIENTACJA = 30.0                  # s samego dzieła przed pierwszą opinią
OPINIA_START = [30.0, 80.0, 130.0] # s od START
FADE = 5.0                         # łagodne pojawianie się i znikanie (s)
HOLD = 30.0                        # czas pełnej widoczności opinii (s)
CISZA_OD = 170.0                   # od tej chwili tylko dzieło, do końca sesji

def tekst3d(napis, pos, skala):
    t = viz.addText3D(napis)
    t.alignment(viz.ALIGN_CENTER_CENTER)
    t.setPosition(pos)
    t.setScale([skala, skala, skala])
    t.color([.97, .96, .92])
    t.setBackdrop(viz.BACKDROP_OUTLINE)
    t.setBackdropColor([.10, .12, .15])
    t.disable(viz.LIGHTING)
    return t

opinia_txt = tekst3d('', [0, ART_Y + .80, ART_Z], .085)
opinia_txt.alpha(0)
podpowiedz = tekst3d('Pawilon trzech głosów\nENTER: start   R: reset   ESC: wyjście',
                     [0, ART_Y + .80, ART_Z], .06)

def jasnosc(t, start):
    # 0..1 z płynnym (smoothstep) wejściem i wyjściem; bez skoków jasności.
    t -= start
    if t < 0 or t > 2 * FADE + HOLD:
        return 0.0
    if t < FADE:
        x = t / FADE
    elif t > FADE + HOLD:
        x = (2 * FADE + HOLD - t) / FADE
    else:
        return 1.0
    return x * x * (3 - 2 * x)

def zdarzenie(kod, nazwa):
    # Marker zdarzenia istotnego dla hipotezy (w trybie OFF tylko konsola).
    fn = globals().get('marker')
    if fn is not None:
        fn(kod, nazwa)

stan_sceny = {'sesja': None, 'zdarzenia': set(), 'tekst': None}

def scena_update():
    sesja = globals().get('started')   # ustawiane przez start() w stopce
    if sesja is None:
        stan_sceny['sesja'] = None
        opinia_txt.alpha(0)
        podpowiedz.alpha(1)
        return
    if stan_sceny['sesja'] != sesja:
        stan_sceny['sesja'] = sesja
        stan_sceny['zdarzenia'] = set()
    t = time.monotonic() - sesja
    podpowiedz.alpha(max(0.0, 1.0 - t / 2.0))
    aktywna, a = None, 0.0
    for i, t0 in enumerate(OPINIA_START):
        ai = jasnosc(t, t0)
        if ai > 0:
            aktywna, a = i, ai
        if t >= t0 and i not in stan_sceny['zdarzenia']:
            stan_sceny['zdarzenia'].add(i)
            zdarzenie(11 + i, 'OPINION_%d' % (i + 1))
    if t >= CISZA_OD and 'cisza' not in stan_sceny['zdarzenia']:
        stan_sceny['zdarzenia'].add('cisza')
        zdarzenie(14, 'SILENCE')
    if aktywna is not None and stan_sceny['tekst'] != aktywna:
        stan_sceny['tekst'] = aktywna
        opinia_txt.message(OPINIE[aktywna])
    opinia_txt.alpha(a)

vizact.onupdate(0, scena_update)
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

def start():
    global started
    if not closing and started is None:
        started = time.monotonic()
        marker(1,'START')

def end():
    global started
    if started is not None:
        started = None
        marker(2,'END')

def abort():
    global started
    if started is not None:
        started = None
        marker(4,'ABORT')

def reset():
    if closing:
        return
    abort()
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
