# Testy trybu VR na atrapie (gogle i kontrolery udawane w openxr.py). Uruchom z folderu daku720:
#   python3 narzedzia/atrapa_vizard/test_vr.py main.py
# Sprawdza logikę: menu na tablicy, samouczek, teleport, kopanie, przedmiot, sekret, dziennik, pauzę, koniec.
# Nie sprawdza wyglądu ani tego, czy prawdziwy kontroler zgłasza te przyciski (to tylko w goglach).
import sys, os, runpy, time, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['TRYB'] = '1'
import viz, vizact, openxr

PLIK_UST = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'ustawienia_vizard.json')
kopia_ust = open(PLIK_UST, encoding='utf-8').read() if os.path.exists(PLIK_UST) else None

g = runpy.run_path(sys.argv[1], run_name='__main__')
G = g['rozpocznij'].__globals__          # żywe zmienne modułu (run_path zwraca kopię, np. stare `started`)
upd = vizact._u[0]; cb = viz._cb
stan, ust = g['stan'], g['ust']
tab, pod, tp = g['tablica_vr'], g['podpowiedz_vr'], g['teleport']
P, L = openxr.PRAWA, openxr.LEWA
wyniki = []

def frames(n):
    for _ in range(n): upd()
def wcisnij(reka, przycisk, trzymaj=3):
    reka.wcisniete.add(przycisk); frames(trzymaj); reka.wcisniete.discard(przycisk); frames(3)
def sprawdz(nazwa, warunek, info=''):
    wyniki.append(bool(warunek)); print(('OK   ' if warunek else 'BLAD ') + nazwa + ('' if warunek else '  [%s]' % info))
def tytul(t): return (t.klucz or ('', '', ''))[0]
def tresc(t): return (t.klucz or ('', '', ''))[1]
def stopka(t): return (t.klucz or ('', '', ''))[2]

try:
    frames(10)
    sprawdz('start w menu, tablica z menu', stan['tryb'] == 'menu' and tab.widoczna and tytul(tab) == 'Wyspa odkryć', tab.klucz)
    sprawdz('tablica stoi przed widzem', abs(tab.g.getPosition()[2] - viz.MainView.getPosition()[2] - tab.odl) < .05, tab.g.getPosition())
    # głośność gałką
    ust['glos'] = .5
    wcisnij(P, 'TD'); sprawdz('gałka w dół: fokus na Głośność', '>  Głośność' in tresc(tab), tresc(tab))
    wcisnij(P, 'TR'); sprawdz('gałka w prawo: głośność +10%', abs(ust['glos'] - .6) < 1e-6, ust['glos'])
    wcisnij(L, 'TL'); sprawdz('lewa gałka w lewo: głośność -10%', abs(ust['glos'] - .5) < 1e-6, ust['glos'])
    wcisnij(P, 'TU'); sprawdz('gałka w górę: fokus na Rozpocznij', '>  Rozpocznij' in tresc(tab), tresc(tab))
    # start i samouczek
    wcisnij(P, 'A'); frames(2)
    sprawdz('A: start sesji (marker START), samouczek', stan['tryb'] == 'przelot' and G['started'] is not None, stan['tryb'])
    sprawdz('samouczek na tablicy', 'Wyspa odkryć' in tresc(tab) or 'poszukiwacz' in tresc(tab), tresc(tab))
    wcisnij(P, 'A'); frames(2); sprawdz('A przewija do planszy 2', 'grip' in tresc(tab), tresc(tab))
    wcisnij(P, 'A'); frames(3)
    sprawdz('po samouczku gra', stan['tryb'] == 'gra' and stan['etap'] == 'wprowadzenie', stan['tryb'])
    sprawdz('mała tablica z licznikiem', pod.widoczna and 'Znaleziska 0 / 4' in stopka(pod), pod.klucz)
    sprawdz('duża tablica schowana w grze', not tab.widoczna)
    # teleport gałką
    p0 = list(tp.p); P.wcisniete.add('TT'); frames(3); wcisnij(P, 'TB'); P.wcisniete.discard('TT'); frames(3)
    sprawdz('teleport gałką przesuwa świat', tp.p != p0, (p0, tp.p))
    sprawdz('teleport do wody zabroniony', not g['miejsce_ok'](0.0, 31.0))
    # kopanie gripem przy kopcu 1
    f = g['ZNALEZISKA'][0]
    tp.p = [f['x'], g['wysokosc'](f['x'], f['z'] - 2.0), f['z'] - 2.0]; tp.zastosuj(); frames(2)
    oko = viz.MainView.getPosition()
    viz.MainView.e = [0, math.degrees(math.atan2(oko[1] - g['wysokosc'](f['x'], f['z']) - .1, 2.0)), 0]
    P.wcisniete.add('SQUEEZE'); frames(260); P.wcisniete.discard('SQUEEZE'); frames(3)
    sprawdz('grip kopie do odkrycia', f['postep'] >= .7 and f['odkryty'], f['postep'])
    # podniesienie X i obracanie gałką do sekretu
    wcisnij(L, 'X'); frames(110)
    sprawdz('X podnosi znalezisko', stan['trzymany'] is f)
    sprawdz('podpowiedź przy trzymanym', 'gałką' in tresc(pod), tresc(pod))
    wcisnij(P, 'TB'); sprawdz('teleport zablokowany z przedmiotem w ręce', stan['trzymany'] is f)
    P.galka = [1.0, 0.0]
    for _ in range(400):
        frames(1)
        if f['sekret_znany']: break
    P.galka = [0.0, 0.0]; frames(3)
    sprawdz('prawa gałka obraca, sekret odkryty', f['sekret_znany'] and not stan['auto'], (stan['ogl_y'], stan['auto']))
    # dziennik i odłożenie
    wcisnij(L, 'X'); sprawdz('X otwiera dziennik', g['dziennik'].otwarty)
    sprawdz('mała tablica schowana przy dzienniku', not pod.widoczna)
    wcisnij(L, 'Y'); sprawdz('Y zamyka dziennik', not g['dziennik'].otwarty and stan['trzymany'] is f)
    wcisnij(L, 'X'); wcisnij(L, 'X'); frames(120)
    sprawdz('X w dzienniku odkłada na plażę', f['stan'] == 'odlozony' and stan['trzymany'] is None, f['stan'])
    sprawdz('licznik 1 / 4', 'Znaleziska 1 / 4' in stopka(pod), stopka(pod))
    # pauza pod Menu
    wcisnij(L, 'MENU'); sprawdz('Menu: pauza na tablicy', stan['tryb'] == 'pauza' and tytul(tab) == 'Pauza', stan['tryb'])
    cz = g['czas_sesji'](); time.sleep(.3); frames(2)
    sprawdz('czas sesji stoi w pauzie', abs(g['czas_sesji']() - cz) < .05)
    wcisnij(P, 'B'); sprawdz('B w pauzie nie kończy sesji', stan['tryb'] == 'pauza')
    wcisnij(L, 'MENU'); sprawdz('Menu: powrót do gry', stan['tryb'] == 'gra')
    wcisnij(L, 'MENU')
    for _ in range(3): wcisnij(P, 'TD')
    sprawdz('fokus na Wyjdź do menu', '>  Wyjdź do menu' in tresc(tab), tresc(tab))
    wcisnij(P, 'A'); frames(3)
    sprawdz('Wyjdź do menu: menu, sesja przerwana (ABORT)', stan['tryb'] == 'menu' and G['started'] is None, stan['tryb'])
    sprawdz('znaleziska zakopane od nowa', all(z['stan'] == 'zakopany' for z in g['ZNALEZISKA']))
    sprawdz('teleport wrócił na start', abs(tp.p[0] - g['START'][0]) < 1e-6 and abs(tp.p[2] - g['START'][1]) < 1e-6, tp.p)
    # B kończy sesję, ekran końca, Jeszcze raz
    wcisnij(P, 'A'); wcisnij(P, 'A'); wcisnij(P, 'A'); frames(3)
    sprawdz('drugi start', stan['tryb'] == 'gra')
    wcisnij(P, 'B'); frames(3)
    sprawdz('B: koniec (marker END), tablica końca', stan['tryb'] == 'koniec' and 'Dziękuję' in tytul(tab), stan['tryb'])
    wcisnij(P, 'A'); time.sleep(.35); frames(5)
    sprawdz('Jeszcze raz: nowy start', stan['tryb'] == 'przelot' and G['started'] is not None, stan['tryb'])
    # klawiatura prowadzącego
    for _ in range(2): cb['KEYDOWN_EVENT']('KEY_RETURN'); cb['KEYUP_EVENT']('KEY_RETURN'); frames(3)
    sprawdz('ENTER przewija samouczek do gry', stan['tryb'] == 'gra', stan['tryb'])
    cb['KEYDOWN_EVENT']('KEY_ESCAPE'); cb['KEYUP_EVENT']('KEY_ESCAPE'); frames(3)
    sprawdz('ESC: pauza', stan['tryb'] == 'pauza')
    cb['KEYDOWN_EVENT']('KEY_ESCAPE'); cb['KEYUP_EVENT']('KEY_ESCAPE'); frames(3)
    sprawdz('ESC: wznowienie', stan['tryb'] == 'gra')
    # tablica dogania widza po obrocie
    wcisnij(L, 'MENU'); p_przed = tab.g.getPosition(); viz.MainView.e = [120, 0, 0]; frames(120)
    p_po = tab.g.getPosition(); oko = viz.MainView.getPosition()
    kat = math.degrees(math.atan2(p_po[0] - oko[0], p_po[2] - oko[2]))
    sprawdz('tablica przechodzi przed widza po obrocie', abs(((kat - 120) + 180) % 360 - 180) < 15, kat)
    log = open(g['PLIK_LOGU'], encoding='utf-8').read()
    sprawdz('brak [BLAD] w logu', '[BLAD]' not in log)
finally:
    if kopia_ust is None:
        if os.path.exists(PLIK_UST): os.remove(PLIK_UST)
    else:
        open(PLIK_UST, 'w', encoding='utf-8').write(kopia_ust)
print('Wynik: %d/%d' % (sum(wyniki), len(wyniki)))
sys.exit(0 if all(wyniki) else 1)
