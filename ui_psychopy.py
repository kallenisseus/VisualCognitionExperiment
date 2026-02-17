# ui_psychopy.py
from typing import Tuple
from psychopy import visual, core
from psychopy.hardware import keyboard

import settings


def make_window():
    win = visual.Window(
        size=settings.WIN_SIZE,
        fullscr=settings.FULLSCREEN,
        units="pix",
        color=settings.BG_COLOR
    )
    kb = keyboard.Keyboard()
    return win, kb


def make_stimuli(win):
    W, H = win.size

    text = visual.TextStim(
        win,
        color=settings.TEXT_COLOR,
        height=32,
        wrapWidth=min(1200, W * 0.9),
        font="Arial",
    )

    fixation = visual.TextStim(
        win,
        text=settings.FIXATION_TEXT,
        color=settings.TEXT_COLOR,
        height=60,
        font="Arial",
    )

    img = visual.ImageStim(
        win,
        image=None,
        size=settings.IMG_SIZE,
        pos=(0, 0)
    )

    # simple progress bar
    prog_y = -H / 2 + 40
    bar_w = min(700, W * 0.6)

    bar_bg = visual.Rect(
        win, width=bar_w, height=14, pos=(0, prog_y),
        fillColor=[-0.3, -0.3, -0.3], lineColor=None
    )
    bar_fg = visual.Rect(
        win, width=1, height=14, pos=(0, prog_y),
        fillColor=[0.2, 0.8, 0.2], lineColor=None
    )

    def draw_progress(frac: float):
        frac = max(0.0, min(1.0, frac))
        w = bar_w * frac
        bar_fg.width = max(1, w)
        bar_fg.pos = (-bar_w / 2 + bar_fg.width / 2, prog_y)
        bar_bg.draw()
        bar_fg.draw()

    return text, fixation, img, draw_progress


def draw_for(win, stimuli, seconds: float):
    """
    Draw stimuli for exactly 'seconds'.
    In PsychoPy: draw() stuff each frame, then win.flip().
    """
    clk = core.Clock()
    while clk.getTime() < seconds:
        for s in stimuli:
            s.draw()
        win.flip()


def wait_any_key(win, kb: keyboard.Keyboard, stimuli) -> str:
    kb.clearEvents()
    while True:
        for s in stimuli:
            s.draw()
        win.flip()
        keys = kb.getKeys(waitRelease=False)  # any key
        if keys:
            return keys[0].name


def get_response_text_only(win, kb: keyboard.Keyboard,header, text_stim, trial_i: int, n_trials: int) -> Tuple[str, float]:
    """
    Response screen: ONLY text + progress bar, no image behind.
    Returns (key, rt).
    """
    kb.clearEvents()
    clk = core.Clock()

    while True:
        header.draw()
        text_stim.draw()
        win.flip()

        keys = kb.getKeys([settings.KEY_YES, settings.KEY_NO, settings.KEY_QUIT], waitRelease=False)
        if keys:
            return keys[0].name, clk.getTime()
