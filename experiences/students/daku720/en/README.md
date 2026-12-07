[Polish version](../pl/INSTRUKCJA.md)

# Pavilion of Three Voices (Pawilon trzech głosów)

## Authorship and citation
- Author(s): Dawid K. s35108
- Year: 2026
- Project title: Pawilon trzech głosów (Pavilion of Three Voices)
- Original project URL: https://github.com/DaKU720/XR-LivingLab-OpenVR/tree/daku720-projekt/experiences/students/daku720
- Code license: GPL-3.0
- Preferred citation: Dawid K. s35108 (2026). *Pawilon trzech głosów* [VR experience, session 1-2 working version]. XR Living Lab, IP PAS. https://github.com/DaKU720/XR-LivingLab-OpenVR/tree/daku720-projekt/experiences/students/daku720
- Original contributions and reused work: `main.py` is based on the [XR Living Lab template](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/template/main.py) (GPL-3.0). The Desktop / VR (OpenXR) selection, controls, controller button handling and BIOPAC marker footer are kept unchanged. Original contribution (2026-12-07): the whole scene section, i.e. the pavilion over water, the generative abstract artwork, the water reflection, the timed sequence of three opinions with smooth fade-in and fade-out, and event markers 11-14.

Authors retain copyright in their own contributions. See the [contribution and authorship rules](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/en/CONTRIBUTING.md).

## Psychological objective and mechanism
The project implements exercise no. 6 from the [course exercise catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/psychological_exercises_catalogue.md): "The artwork remains, judgements change".

- **Objective:** practising decentring, i.e. seeing judgements and thoughts as mental events that arise and pass, not as facts about the world.
- **Mechanism:** the participant looks at a single, unchanging artwork. Three plausible, mutually contradictory opinions about it appear one after another: dismissive, associative-emotional and formal. Each opinion fades in, stays and fades out while the artwork stays exactly the same. At the end the opinions are gone and the participant remains with the artwork alone. The contrast between changing judgements and a stable object is meant to make it easier to notice that a judgement is something that appears in the mind, not a property of the artwork.

The exercise is inspired by MBCT mechanisms (decentring). It is not a full therapy protocol.

## Scientific references
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press.
- Beck, J. S. (2020). *Cognitive Behavior Therapy: Basics and Beyond* (3rd ed.). Guilford Press.

Both are the base references of the course exercise catalogue.

## Artistic component and function
An ambiguous, generative abstract sculpture stands on a plinth in the centre of the pavilion. It consists of two rings (ochre and navy), a coral core, a thin line, a teal plane and a spiral of coloured points arranged by the golden angle. The form intentionally has no single meaning: it may resemble an eye, a flower, a planet or a random arrangement.

The artwork is **the material of the exercise**, not a backdrop. It is the object of all three judgements, and its constancy is the axis of the mechanism: judgements change, the artwork does not. The artwork is static and always looks the same (fixed random seed). The water around the pavilion and the pavilion's reflection support the theme "the same object, different images".

Environment: realistic no. 10 "Pavilion over water" from the [environment catalogue](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/environment_ideas.md).

## Procedure and duration
The current version (sessions 1-2) already implements the timed sequence, counted from pressing ENTER:

| Time (s) | Phase |
|---|---|
| before start | artwork and hint "ENTER: start, R: reset, ESC: exit" (in Polish) |
| 0-30 | orientation: artwork only |
| 30-70 | opinion 1 (5 s fade-in, 30 s visible, 5 s fade-out) |
| 80-120 | opinion 2 |
| 130-170 | opinion 3 |
| 170-300 | artwork only, no opinions |
| 300 | end of session (END marker) |

Plan for session 3: a short in-app instruction for the participant (about 30 s), a reflection question and a closing message, and tuning the timing towards about 5 minutes (roughly: instruction, orientation, exercise, reflection and closing).

## Desktop and VR controls
| Keyboard | Quest controller | Action |
|---|---|---|
| Arrows | head movement | look around (the program never moves the camera) |
| ENTER | A | start the session and the opinion sequence |
| SPACE | right trigger | test marker |
| E | B | end the session |
| R | none | abort and reset (opinions disappear, hint returns) |
| HOME | none | reset the desktop view |
| ESC | none | abort and quit |

At start-up the program asks for the mode: Desktop / Monitor or VR / Headset (OpenXR). If VR fails to start, it falls back to desktop mode.

## Installation, Vizard version and dependencies
- WorldViz Vizard 8.3.1 on Windows. Classes require a Lite licence or higher (Free stops the script after 5 minutes).
- Open `main.py` in the Vizard editor, press F5 and choose the mode.
- No external files: the whole scene is generated in code (`vizshape`, `viz.addText3D`). No models, textures or sounds are needed.
- BIOPAC is not required (`MARKER_MODE = 'OFF'`).

## EDA/HRV hypothesis
Plan only, no results. No measurements have been made.

- The onset of each opinion (markers 11, 12, 13) may elicit a brief orienting response, visible as a transient rise in skin conductance (SCR or SCL increase) within a few seconds of the marker.
- In the final artwork-only phase (from marker 14 SILENCE to END), SCL may be lower and RMSSD higher than during the opinion phases.
- Comparison with a five-minute baseline following the [BIOPAC protocol](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/en/biopac_protocol.md). HRV or EDA changes do not prove improved wellbeing.

Event markers: 1 START, 2 END, 3 TEST, 4 ABORT, 5 RESET (from the template) and 11 OPINION_1, 12 OPINION_2, 13 OPINION_3, 14 SILENCE (new).

## Tests and hardware
Setup: Windows 11 Pro (build 26300), NVIDIA GeForce RTX 5050, Vizard 8.3.1 (tests run on the Free edition), 2026-12-07.

- Desktop: PASSED. The scene renders, arrows work, START starts the sequence, opinion 1 appeared 30 s after START (marker 11), R aborts and resets (markers 4 and 5).
- Full 300 s sequence: NOT TESTED
- ESC quits: PASSED
- F5 restart: PASSED (Relaunch in the editor, the scene starts again)
- VR: NOT TESTED (no headset)
- BIOPAC: NOT TESTED (OFF mode runs without hardware; no recording made)

## Safety and limitations
- The program never moves the camera. In VR, motion comes only from head tracking. A seated position is recommended.
- No flicker or sudden stimuli. Text fades in and out smoothly over 5 s.
- The opinions are neutral and concern the artwork, not the participant. The exercise does not require disclosing personal experiences.
- The participant can stop at any time (ESC, R).
- The water reflection is simplified (mirrored copy of the geometry); there is no sound. On-screen text is in Polish only.
- The prototype does not store any participant data.

## Assets and credits
See [ASSETS_LICENSE.md](ASSETS_LICENSE.md).

## License
GPL-3.0 for source code, subject to runtime compatibility review.

Research prototype, not a clinically validated intervention.
