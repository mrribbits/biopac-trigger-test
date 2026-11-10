# biopac-trigger-test

PsychoPy test for the DATAPixx3 Pixel Mode trigger lines feeding the OPM-MEG and the BIOPAC STP100D/MP160.

Run `biopac_trigger_test.py` on the stimulus PC (set `SCREEN` to the DATAPixx3 display first).

| Key | Effect |
|---|---|
| 1–8 | Hold one marker bit high (1, 2, 4 … 128) |
| 0 | Reset, all lines low |
| E | Hold end-of-run code 99 |
| T | One-frame start-trigger pulse (red = 1 → DATAPixx3 bit 0 → STP100D TRIG) |
| A | Auto-walk bits 1–8 |
| Esc | Quit |

With the current 7-bit cable, keys 1–7 should read 1–64 in AcqKnowledge's Marker code channel and on the MEG; key 8 (128) reaches the MEG only.
