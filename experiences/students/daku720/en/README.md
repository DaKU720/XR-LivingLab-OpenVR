[Polish version](../pl/INSTRUKCJA.md)

# Island of Discoveries (Wyspa odkryć)

## Authorship and citation
- Author(s): Dawid K. s35108
- Year: 2026
- Project title: Wyspa odkryć (Island of Discoveries)
- Original project URL: https://github.com/DaKU720/XR-LivingLab-OpenVR/tree/daku720-projekt/experiences/students/daku720
- Browser version, playable right away (GitHub Pages): https://daku720.github.io/XR-LivingLab-OpenVR/experiences/students/daku720/web/index.html (needs an internet connection; Chrome or Edge recommended)
- Code license: GPL-3.0
- Preferred citation: Dawid K. s35108 (2026). *Wyspa odkryć* [VR experience, beta version]. XR Living Lab, IP PAS. https://github.com/DaKU720/XR-LivingLab-OpenVR/tree/daku720-projekt/experiences/students/daku720
- Original contributions and reused work: the browser version (`web/index.html`) is entirely original work: the island terrain, the sea with shader waves, digging, inspecting and rotating the finds, the Journal of Discoveries with sketches drawn from the 3D models, the menu, the tutorial, the session flow, the markers, and interface, footstep and digging sounds generated with Web Audio. It runs on three.js r128 (MIT), loaded from a CDN. `main.py` is based on the [XR Living Lab template](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/template/main.py) (GPL-3.0). The Desktop / VR (OpenXR) selection, controller button handling and the BIOPAC marker footer are kept from the template; the island scene, digging, inspecting, the interface, the journal, the teleport, the headset boards and the session flow are original work ported from the browser version. The headset interface follows the course examples (`examples/leaves_on_stream`, `examples/art_portal`): text on a board placed in the world, controller buttons read once per press. Models, textures, the painting and the recordings come from the authors listed in [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

Authors retain copyright in their own contributions. See the [contribution and authorship rules](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## How to run
**Easiest, in the browser:** open https://daku720.github.io/XR-LivingLab-OpenVR/experiences/students/daku720/web/index.html (Chrome or Edge, internet connection needed). Nothing to install.

**In the browser from your own computer:**
1. Download the project: https://github.com/DaKU720/XR-LivingLab-OpenVR/archive/refs/heads/daku720-projekt.zip and unzip it.
2. Open a terminal in the `experiences/students/daku720` folder (on Windows: type `cmd` in the File Explorer address bar and press Enter).
3. Run `python -m http.server 8765` (starts a simple file server on port 8765; on Windows it may be `py` instead of `python`).
4. Open http://127.0.0.1:8765/web/index.html in the browser. Double-clicking `index.html` does not work, because the browser then blocks loading the models.

**In Vizard (Windows, Vizard 8.3.1):**
1. Download and unzip the project as above.
2. Open `experiences/students/daku720/main.py` in Vizard and press F5. Do not move `main.py` out of this folder: it looks for the models in `assets/wyspa/` next to it.
3. Choose Desktop / Monitor or VR / Headset (OpenXR).
   - **Monitor:** the same flow as in the browser: title screen (any key), menu (Rozpocznij, Sterowanie, Głośność, Autorzy i licencje), tutorial with cinema bars, game. "Rozpocznij" sends marker 1 START.
   - **Headset:** a menu board appears in front of you. Thumbstick up/down selects, A confirms, thumbstick left/right on "Głośność" changes the volume. "Rozpocznij" sends 1 START.
4. If something goes wrong, send `log_vizard.txt` and `bledy_vizard.txt`, which appear next to `main.py`.

## Psychological objective and mechanism
The project implements exercise no. 4 from the [course exercise catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/psychological_exercises_catalogue.md): "The nameless detail", i.e. curiosity and suspending automatic judgements (beginner's mind).

- **Objective:** practising attentive, curious looking before a name and a judgement appear. The participant notices what they see first, then checks whether context changes how they see it.
- **Mechanism:** each find is revealed gradually. While digging, a fragment comes out of the sand first (a corner of a frame, the handle of a vase, an eagle's wing), and only then the whole object. After picking it up, the participant inspects the object with no caption, rotating it and bringing it closer. Each object has something on its back that only shows after turning it around (a centaur killing a dragon on the vase, the iron hooks of the coat of arms, the bare canvas of the painting). The description and history appear only in the Journal of Discoveries, when the participant asks for them (key F). This order, detail first, then the whole, then context, follows the exercise in the catalogue.
- **Closing:** the reflection question "What did you see first, before the whole object emerged? Did the story in the journal change anything about it?". "I don't know" is an acceptable answer; it does not have to be spoken or written down.

The setting is deliberately calm: waves, a slow pace, no points, no opponents and no time pressure. The counter only shows how many finds already lie on the beach.

The exercise is inspired by MBCT mechanisms (beginner's mind). It is not a full therapy protocol.

## Scientific references
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press.
- Beck, J. S. (2020). *Cognitive Behavior Therapy: Basics and Beyond* (3rd ed.). Guilford Press.

Both are the base references of the course exercise catalogue.

## Artistic component and function
Four finds are buried in the sand:

1. **"The Ninth Wave"**, Ivan Aivazovsky (1850), a public domain reproduction in a gilded frame.
2. **A pharmacy vase (hydria)** from Savona, late 17th century, a 3D scan from the Museum of Pharmacy, Jagiellonian University Medical College (Virtual Museums of Małopolska). A painted centaur kills a dragon on its back.
3. **The coat of arms of the Kingdom of Poland** from the pharmacy in Jędrzejów (1815-1830), a 3D scan from the same museum. On its back are the iron hooks it hung from above the pharmacy door.
4. **"Stańczyk"**, Jan Matejko (1862), a public domain painting in a wooden frame (frame model by Pedro Belthori, CC BY 4.0).

The artworks are the material of the exercise, not a backdrop. The participant first sees a fragment sticking out of the sand, then the whole form from every side, and reads the description last. The contrast is strongest with the paintings: in "The Ninth Wave" the storm and the castaways come first and the sun over the water later; in "Stańczyk" the lonely jester comes first, then the ball behind the door and the letter on the table. Journal entries read like a traveller's notes but give only facts (author, year, place, material, what is visible). The source material for each entry is in the `znaleziska/` folder (in Polish).

In the browser the journal sketch is drawn automatically from the 3D model (edges and hatching); the paintings get a pasted print.

Environment: a tropical island in the afternoon, palm trees, ships at anchor, wreckage near the shore, the sound of waves.

## Procedure and duration
**Browser version.** Time is counted from choosing "Rozpocznij" (Start) in the menu (START marker). A session lasts about 285 s.

| Time (s) | Stage | What the participant sees and hears | Marker |
|---|---|---|---|
| before start | title screen, menu | close-up of a chest on the shore; menu: Start, Controls, Volume, Credits and licenses | |
| 0 | start | cinema bars, the menu music fades out | 1 START |
| 0-16 | tutorial | 2 shots of the island with short captions (about 11.5 s), then the camera moves smoothly down to the player's eye level | |
| about 16-41 | introduction | hint "WASD to walk"; the participant looks around and walks to the glint above a mound | |
| about 41 | exercise | digging, picking up, rotating, journal, putting finds down on the beach | 15 EXERCISE |
| at 235, or 2.5 s after the 4th find is put down | reflection (30 s) | cinema bars return, reflection question | 16 REFLECTION |
| +30 | closing (20 s) | "Fale wracają na brzeg. Posłuchaj ich jeszcze przez chwilę." (The waves keep coming back to the shore. Listen to them a little longer.) | 17 OUTRO |
| about 285 | end | "Finish / Play again" screen | 2 END |

If the participant is holding an object at 235 s, the reflection starts only after they put it down, so inspection is not cut off.

**Vizard version (`main.py`).** On a monitor the stages and times are the same as in the browser. In the headset there is no title screen and no camera fly-through: the tutorial is two text boards (7 s and 11 s, A skips to the next one) and the participant stays where they stand. The rest (introduction, exercise, reflection, closing, END) is the same. `SESSION_SECONDS = 300` is a hard limit on top of that.

Event markers during the exercise (n = find number 1-4), the same in both versions:

| Code | Name | Event |
|---|---|---|
| 21-24 | DIG_n | first dig into the mound |
| 61-64 | REVEAL_n | moment of discovery at 70% dug out (sound, golden glow) |
| 31-34 | FOUND_n | find picked up |
| 71-74 | SECRET_n | the participant rotated the object and saw the hidden detail |
| 41-44 | LABEL_n | journal entry opened |
| 51-54 | PLACED_n | find put down on the beach |

Template markers: 1 START, 2 END, 3 TEST, 4 ABORT, 5 RESET.

## Desktop and VR controls
**Browser version:**

| Key / mouse | Action |
|---|---|
| W A S D | walk (the first press captures the mouse) |
| Shift | walk faster |
| mouse | look around |
| left mouse button (held at a mound) | dig |
| SPACE | jump |
| F | pick up a find / open the journal / put it down on the beach |
| drag with left mouse button | rotate the held object |
| mouse wheel | bring the held object closer |
| ESC | close the journal; while inspecting, put the object down; in the game, pause (Resume, Restart, volume, mouse sensitivity, Controls, Exit to menu). Session time stops during the pause |
| E | end early (END marker) |
| R | reset to the menu (markers 4 and 5) |
| M | mute |
| T | test marker (3 TEST) |

In the menu and the pause screen, the arrow keys or W/S move between items, ENTER selects, and the ←/→ arrows or A/D change sliders. The full key list is in the menu under "Sterowanie" (Controls). "Exit to menu" in the pause screen sends marker 4 ABORT; "Restart" sends markers 4 and 5 and a new 1 START.

Note on the course BIOPAC protocol: the protocol assigns the TEST marker to SPACE. In the browser version SPACE is jump, so the TEST marker is on T.

**Vizard version, monitor:** the same keys as in the browser, plus a teleport on the right mouse button: hold it, aim the crosshair at the sand (blue ring: allowed, red: not allowed), release to move there. It works only while walking freely (not while holding a find, in the journal, in the pause screen or during the tutorial).

**Vizard version, headset (OpenXR):**

| Controller | Action |
|---|---|
| right thumbstick, touch or push up | aim the teleport (blue marker: allowed, red line: not allowed) |
| right thumbstick, click | teleport to the marker |
| right grip (held, looking at a mound) | dig |
| left X | pick up a find / open the journal / in the journal, put it down on the beach |
| left Y | go back (close the journal, put the held find down) |
| right thumbstick, while holding a find | rotate it (the hidden detail shows after turning it around) |
| left Menu | pause; again: resume |
| thumbstick up/down, A | choose and confirm in the menu, pause and end screen |
| A, during the tutorial | next board |
| B | end early (END marker), only in the game and with nothing in hand |
| right trigger | test marker (3 TEST) |

For the person at the computer: ENTER works as A, ESC opens and closes the pause screen (or goes back while holding a find). Text in the headset sits on boards in the world, not stuck to the face: the large board shows the menu, the tutorial, the reflection and the end screen; a smaller, lower board shows the current hint, the find counter and the session time. When the participant turns away by more than 40 degrees or teleports, the board glides back in front of them. The journal is a 3D page that opens to the right of the view.

The browser version has no button to enter VR and no controller support. VR is provided by the Vizard version.

## Installation, Vizard version and dependencies
**Browser version (main version):** open the GitHub Pages link above, or run it locally:

```
cd experiences/students/daku720          # project folder
python -m http.server 8765 --bind 127.0.0.1   # local file server on port 8765, this computer only
```

Then open http://127.0.0.1:8765/web/index.html in the browser. Opening `index.html` directly from disk does not work, because the browser blocks loading the models. The page needs an internet connection (three.js and fonts come from CDNs) and a graphics card with WebGL. Tested in Chromium and Firefox. Firefox may block autoplaying sound; in that case a "Kliknij, żeby wejść" (Click to enter) screen appears.

Address flags (joined with a hyphen, e.g. `#debug-test`): `#test` (time runs 10x faster), `#debug` (console log, overlay and the commands `gra.stan()`, `gra.markery()`).

**Vizard:** WorldViz Vizard 8.3.1 on Windows. Open `main.py` in the Vizard editor, press F5 and choose Desktop or VR. `main.py` is a port of the browser version: the same models, timeline, markers and keys, with paths relative to the script, so `main.py` must stay in the project folder.

- Models: copies in `assets/wyspa/vizard/modele/` keep only the colour texture, because Vizard without PBR shaders mixed the normal map into the colour (purple models). They are built by `narzedzia/modele_vizard.py`.
- Interface on the monitor: drawn in pixels (`viz.ORTHO`) from textures in `assets/wyspa/vizard/ui/`. In the headset: 3D text on boards (`viz.addText3D`).
- Sound: WAV files in `assets/wyspa/vizard/` (Vizard does not play OGG). The interface textures and sounds are built by `narzedzia/generuj_zasoby_vizard.py` (Python 3 with numpy; on a Mac also `afconvert`).
- Fonts: the browser fonts (Google Fonts, OFL 1.1) are in `assets/fonty/`. If one is missing, Vizard uses the closest Windows font (Bahnschrift, Georgia, Segoe Script, Segoe Print).
- Settings: volume and mouse sensitivity are saved to `ustawienia_vizard.json` next to `main.py`.
- Diagnostics: the console and `log_vizard.txt` (overwritten on each start) show loading steps, failed checks and the game flow; full errors with line numbers are appended to `bledy_vizard.txt`.
- Testing without Windows: `narzedzia/atrapa_vizard/` is a stand-in for the Vizard modules that runs `main.py` on any computer with Python 3. `run.py` plays the monitor flow, `test_teleport.py` checks the teleport, `test_vr.py` checks the headset flow (see its README).

Classes require a Lite licence or higher (Free stops the script after 5 minutes).

BIOPAC is not required (`MARKER_MODE = 'OFF'`). In the browser, markers go to the console and to the marker log (the "Kopiuj dziennik" button in the panel copies a table: time, time since start, code, name).

## EDA/HRV hypothesis
Plan only, no results. No measurements have been made.

- The moment of discovery (markers 61-64 REVEAL_n), when the whole object emerges from the sand, may elicit a brief orienting response: a transient rise in skin conductance (SCR) within a few seconds of the marker.
- Seeing the hidden detail (71-74 SECRET_n) may produce a smaller, similar response.
- During the reflection and closing (from 16 REFLECTION to 2 END), SCL may be lower and RMSSD higher than while digging.
- Comparison with a five-minute baseline following the [BIOPAC protocol](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/biopac_protocol.md). HRV or EDA changes do not prove improved wellbeing. Movement (digging with the mouse, walking) may disturb the EDA recording.

## Tests and hardware
Browser setup: Linux (CachyOS), NVIDIA GeForce RTX, Chromium (Playwright) and Firefox, December 2026.

- Desktop, browser: digging, picking up, opening the chest lid, journal, putting down: PASSED (manual test, 2026-12-15, when the chest was still a find)
- Fourth find (coat of arms): digging out, picking up, "Find 1 / 4", journal with sketch: PASSED (Playwright, 2026-12-16)
- Vase and "Stańczyk": mound, digging out, picking up, painting facing the viewer in hand, journal with print or sketch: PASSED (Playwright, 2026-12-16)
- Inspecting a find again after putting it down (F, journal, back to the beach): PASSED (Playwright, 2026-12-16)
- Pause on ESC: opening, session time stops, Controls and back, resume, exit to menu: PASSED (Playwright, 2026-12-16; a real ESC with a captured mouse NOT TESTED, Playwright does not capture the cursor)
- Full session from START to END with marker order: NOT TESTED
- Abort (ESC, R) and restart from the menu: NOT TESTED after the latest changes
- Clean clone on another computer: NOT TESTED
- Vizard (`main.py`) on a monitor, Vizard 8.3.1 on the school PC, 2026-12-18: loading with no failed checks, title, menu, tutorial and game: PASSED. Later fixes (mounds, sunlight, mouse teleport): NOT TESTED in Vizard, passed on the Vizard stand-in (monitor flow, teleport cases).
- Vizard in a headset: NOT TESTED on hardware. The headset flow (menu board, volume, start, tutorial, teleport, digging with grip, picking up, rotating with the thumbstick, the hidden detail, journal, putting down, counter, pause on Menu, exit to menu, B end, play again, ENTER/ESC at the computer, board following the view) passed `narzedzia/atrapa_vizard/test_vr.py` on the stand-in, 2026-12-18. The stand-in does not show how it looks, and it cannot confirm that a real controller reports these buttons.
- BIOPAC: NOT TESTED

## Fixes planned before session 4
- A full Vizard session on a monitor and in a headset, with the marker order checked.
- Known risks in the headset: OpenXR button names (thumbstick directions, X/Y, Menu), text size and distance of the boards and the 3D journal.
- A full browser session with a marker log, abort and restart.
- Settle the license of four audio files (see [ASSETS_LICENSE.md](ASSETS_LICENSE.md)); if in doubt, replace them with the CC0 recordings already in the repository.

## Safety and limitations
- The tutorial (about 14 s) moves the camera around the island on a monitor. In the headset there is no fly-through: the tutorial is text on a board and the camera does not move. The only locomotion in the headset is the teleport chosen by the participant, with no smooth movement.
- No flicker or sudden stimuli. The moment of discovery has a soft sound and a glow lasting about 3 s.
- No points, no losing and no time pressure. Any number of finds is enough; after 235 s the session moves to the reflection on its own.
- The reflection question concerns what the participant saw, not their experiences, and needs no spoken or written answer.
- The participant can stop at any time: ESC (on a headset: Menu) opens the pause screen (with "Exit to menu"), R returns straight to the menu, and the scene and finds return to their initial state.
- On-screen text is in Polish only. The browser version needs an internet connection (CDN). The painting on the frame's canvas is cropped to its centre, because the frame is portrait.
- The prototype does not store any participant data. The volume setting stays in the browser's `localStorage` (Vizard: `ustawienia_vizard.json`).

## Assets and credits
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## License
GPL-3.0 for source code, subject to runtime compatibility review.

Research prototype, not a clinically validated intervention.
