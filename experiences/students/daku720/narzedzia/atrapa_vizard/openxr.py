# Atrapa modułu openxr: dwie ręce z osobnym stanem przycisków i gałki, sesja zawsze FOCUSED.
import viz
class config: AssignDefaultInputActions=True
REFERENCE_SPACE_STAGE=1; REFERENCE_SPACE_LOCAL_FLOOR=2; SESSION_STATE_FOCUSED=5; USER_HAND_RIGHT='r'; USER_HAND_LEFT='l'
CONTROLLER_A_BUTTON='A'; CONTROLLER_B_BUTTON='B'; CONTROLLER_X_BUTTON='X'; CONTROLLER_Y_BUTTON='Y'
CONTROLLER_TRIGGER_BUTTON='TRIGGER'; CONTROLLER_SQUEEZE_BUTTON='SQUEEZE'; CONTROLLER_MENU_BUTTON='MENU'
CONTROLLER_THUMBSTICK_BUTTON='TB'; CONTROLLER_THUMBSTICK_TOUCH='TT'; CONTROLLER_THUMBSTICK_UP='TU'
CONTROLLER_THUMBSTICK_DOWN='TD'; CONTROLLER_THUMBSTICK_LEFT='TL'; CONTROLLER_THUMBSTICK_RIGHT='TR'; CONTROLLER_THUMBSTICK_VALUE='TV'
class Reka(viz.Node):
    def __init__(s):
        super().__init__(); s.wcisniete=set(); s.galka=[0.0,0.0]
    def getInputState(s,i):
        return list(s.galka) if i=='TV' else i in s.wcisniete
PRAWA=Reka(); PRAWA.p=[0,1.2,0.3]; PRAWA.e=[0,30,0]
LEWA=Reka()
WCISNIETE=PRAWA.wcisniete      # zgodność ze starszym run_vr.py
class Client:
    def isReferenceSpaceSupported(s,x): return True
    def setReferenceSpace(s,x): pass
    def getSessionState(s): return 5
class HMD:
    def __init__(s,**k): pass
    def getSensor(s): return viz.Node()
    def setMonoMirror(s,*a): pass
_c=Client()
def getClient(): return _c
def getRightHand(): return PRAWA
def getLeftHand(): return LEWA
def ControllerModel(u): return viz.Node()
