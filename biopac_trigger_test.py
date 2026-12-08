"""
BIOPAC / MEG trigger line test
DATAPixx3 Pixel Mode: top-left pixel colour drives the digital outputs
  red   -> DATAPixx3 bits 0-7   (bit 0 = start trigger -> STP100D TRIG BNC)
  green -> DATAPixx3 bits 8-15  (unused here)
  blue  -> DATAPixx3 bits 16-23 (marker code -> MEG + STP100D)

Keys
  1-8   hold one marker bit high (blue = 1, 2, 4 ... 128)
  0     reset: all lines low
  E     hold end-of-run code 99
  T     send a one-frame start-trigger pulse (red = 1)
  A     auto-walk marker bits 1-8 (1 s on, 0.5 s off)
  Esc   quit

Watch AcqKnowledge "Marker code" and the MEG trigger channel while pressing keys.
Key 8 (bit 23) goes to STP100D pin 9 / D15, so BIOPAC should read 128 for it, as
the MEG does. This needs D15 held low when the MP160 powers on: start the DATAPixx3
and this script first, then the MP160, then AcqKnowledge.
"""

from psychopy import visual, event, core

SCREEN = 0          # index of the stimulus display driven by the DATAPixx3
PIXEL_SIZE = 4      # trigger patch in screen pixels; only the top-left pixel matters
TRIGGER_RED = 1     # red value for the start pulse -> DATAPixx3 bit 0 (pin 1)
END_CODE = 99

# blue bit, top-left pixel RGB, DATAPixx3 bit, DATAPixx3 DB25 pin, STP100D pin, MP160 channel
BITS = [
    (0, (0, 0, 1),   16,  9, "2", "D8"),
    (1, (0, 0, 2),   17, 22, "3", "D9"),
    (2, (0, 0, 4),   18, 10, "4", "D10"),
    (3, (0, 0, 8),   19, 23, "5", "D11"),
    (4, (0, 0, 16),  20, 11, "6", "D12"),
    (5, (0, 0, 32),  21, 24, "7", "D13"),
    (6, (0, 0, 64),  22, 12, "8", "D14"),
    (7, (0, 0, 128), 23, 25, "9", "D15"),
]

KEYMAP = {str(i + 1): i for i in range(8)}
KEYMAP.update({f"num_{i + 1}": i for i in range(8)})


def setup_pixel_mode():
    """Turn on Pixel Mode via pypixxlib; return (dp, was_on) for restoring later."""
    try:
        from pypixxlib import _libdpx as dp
    except ImportError:
        print("pypixxlib not found: enable Pixel Mode in LabMaestro before running.")
        return None, None
    dp.DPxOpen()
    try:
        was_on = bool(dp.DPxIsDoutPixelMode())
    except Exception:
        was_on = None
    dp.DPxSetDoutValue(0, 0xFFFFFF)
    dp.DPxEnableDoutPixelMode()
    dp.DPxWriteRegCache()
    return dp, was_on


def restore_pixel_mode(dp, was_on):
    if dp is None:
        return
    if was_on is False:
        dp.DPxDisableDoutPixelMode()
    dp.DPxSetDoutValue(0, 0xFFFFFF)
    dp.DPxWriteRegCache()
    dp.DPxClose()


def describe(red, blue):
    lines = [f"Top-left pixel (R, G, B) = ({red}, 0, {blue})    marker code = {blue}"]
    if red:
        lines.append("START TRIGGER: DATAPixx3 bit 0 / pin 1 -> STP100D TRIG")
    high = [b for b in BITS if blue & (1 << b[0])]
    if high:
        for bb, rgb, dbit, dpin, spin, ch in high:
            lines.append(f"  RGB {rgb}: DATAPixx3 bit {dbit} (pin {dpin})"
                         f" -> STP100D pin {spin} -> {ch}")
    elif not red:
        lines.append("  all lines low")
    return "\n".join(lines)


HELP = ("1-8  hold one marker bit      0  reset (all low)\n"
        "E    hold end code 99         T  start-trigger pulse\n"
        "A    auto-walk bits 1-8       Esc  quit")


def main():
    dp, was_on = setup_pixel_mode()

    win = visual.Window(fullscr=True, screen=SCREEN, color=(0, 0, 0),
                        colorSpace="rgb255", units="pix", useFBO=False,
                        allowGUI=False)
    w, h = win.size
    patch = visual.Rect(win, width=PIXEL_SIZE, height=PIXEL_SIZE,
                        pos=(-w / 2 + PIXEL_SIZE / 2, h / 2 - PIXEL_SIZE / 2),
                        fillColor=(0, 0, 0), lineColor=None, lineWidth=0,
                        colorSpace="rgb255")
    status = visual.TextStim(win, text="", pos=(0, 60), height=22,
                             color=(255, 255, 255), colorSpace="rgb255",
                             font="Courier New", alignText="left",
                             anchorHoriz="center", wrapWidth=w * 0.9)
    helptext = visual.TextStim(win, text=HELP, pos=(0, -h / 2 + 120), height=22,
                               color=(160, 160, 160), colorSpace="rgb255",
                               font="Courier New", alignText="left",
                               anchorHoriz="center", wrapWidth=w * 0.9)

    def show(red, blue, note=""):
        patch.fillColor = (red, 0, blue)
        status.text = describe(red, blue) + (f"\n\n{note}" if note else "")
        patch.draw()
        status.draw()
        helptext.draw()
        win.flip()

    clock = core.Clock()
    blue = 0
    show(0, blue, "Ready.")

    running = True
    while running:
        keys = event.getKeys()
        for key in keys:
            if key == "escape":
                running = False
                break
            if key in KEYMAP:
                blue = BITS[KEYMAP[key]][1][2]
                print(f"{clock.getTime():8.3f}  marker {blue}")
                show(0, blue)
            elif key in ("0", "num_0"):
                blue = 0
                print(f"{clock.getTime():8.3f}  reset")
                show(0, blue)
            elif key == "e":
                blue = END_CODE
                print(f"{clock.getTime():8.3f}  end code {END_CODE}")
                show(0, blue)
            elif key == "t":
                print(f"{clock.getTime():8.3f}  start trigger pulse")
                show(TRIGGER_RED, blue)          # one frame with red = 1
                show(0, blue, "Trigger pulse sent (one frame).")
            elif key == "a":
                aborted = False
                for i in range(8):
                    blue = BITS[i][1][2]
                    print(f"{clock.getTime():8.3f}  auto-walk marker {blue}")
                    t0 = clock.getTime()
                    while clock.getTime() - t0 < 1.0:
                        show(0, blue, f"Auto-walk {i + 1}/8 ... Esc to stop")
                        if "escape" in event.getKeys():
                            aborted = True
                            break
                    blue = 0
                    t0 = clock.getTime()
                    while not aborted and clock.getTime() - t0 < 0.5:
                        show(0, blue, f"Auto-walk {i + 1}/8 ... Esc to stop")
                        if "escape" in event.getKeys():
                            aborted = True
                    if aborted:
                        break
                show(0, blue, "Auto-walk stopped." if aborted else "Auto-walk done.")
        if not keys:
            core.wait(0.01)

    show(0, 0, "Exiting.")
    win.close()
    restore_pixel_mode(dp, was_on)
    core.quit()


if __name__ == "__main__":
    main()
