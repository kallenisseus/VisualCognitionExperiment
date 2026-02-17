# main.py
import csv
import random
from typing import Dict, List, Tuple

from psychopy import gui, core, visual

import settings
import stimuli_io
import ui_psychopy



# 2AFC SETTINGS 
KEY_IMG1 = "1"
KEY_IMG2 = "2"
GAP_BETWEEN_IMAGES_SEC = 0.2 


# DATA LOGGING

def open_log_csv(participant: str, session: str):
    data_dir = settings.PROJECT_ROOT + "/data"
    import os
    os.makedirs(data_dir, exist_ok=True)

    out_csv = f"{data_dir}/{participant}_sess{session}.csv"

    fieldnames = [
        "participant", "session",
        "group_name", "block_name", "cond_key",
        "trial_in_block",
        "target_object",
        "instructed_prior", "true_present_p",
        "delay_sec",
        "fragment_sec",
        "present",
        "resp_key", "resp_yes", "correct", "rt"
    ]

    f = open(out_csv, "w", newline="", encoding="utf-8")
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    return f, writer



# BLOCK ORDER MODES
def build_blocks() -> List[settings.BlockConfig]:
    groups = settings.make_block_groups()

    if settings.RUN_MODE == "manual":
        block_map: Dict[str, settings.BlockConfig] = {
            b.name: b for blist in groups.values() for b in blist
        }
        return [block_map[name] for name in settings.MANUAL_BLOCK_SEQUENCE]

    group_order = list(groups.keys())
    random.shuffle(group_order)

    out: List[settings.BlockConfig] = []
    for g in group_order:
        inner = groups[g][:]
        random.shuffle(inner)
        out.extend(inner)
    return out


def get_response_12(win, kb, text_stim, trial_i: int, n_trials: int):
    """Text-only response screen for 2AFC (keys 1/2). Returns (key, rt)."""
    kb.clearEvents()
    clk = core.Clock()

    while True:
        text_stim.draw()
        win.flip()

        keys = kb.getKeys([KEY_IMG1, KEY_IMG2, settings.KEY_QUIT], waitRelease=False)
        if keys:
            return keys[0].name, clk.getTime()


def run():
    exp_info = {"participant": "", "session": "1"}
    dlg = gui.DlgFromDict(exp_info, title="PsychoPy Experiment")
    if not dlg.OK:
        core.quit()

    blocks = build_blocks()
    output_root = stimuli_io.find_output_root()

    pools: Dict[Tuple[str, str], stimuli_io.StimPool] = {}
    for b in blocks:
        key = (b.cond_key, b.target_object)
        if key not in pools:
            pools[key] = stimuli_io.load_pool(output_root, b.cond_key, b.target_object)

    f, writer = open_log_csv(exp_info["participant"], exp_info["session"])

    win, kb = ui_psychopy.make_window()
    text, fixation, img, draw_progress = ui_psychopy.make_stimuli(win)
    prob_header = visual.TextStim(
    win,
    text="",
    pos=(0, win.size[1] * 0.45),  
    height=28,
    color=settings.TEXT_COLOR,
    wrapWidth=win.size[0] * 0.9
)


    # instructions
    text.text = (
            "Welcome to the experiment!\n\n"
                "In each part, you will see a series of images, one at a time.\n"
                "You will get further instructions for each block before it starts, make sure you read them thoroughly.\n\n"
                "Your task is to respond to each image as accurately as possible.\n\n"
                    "Good luck!\n\n"

        "Press any key to start."
    )
    ui_psychopy.wait_any_key(win, kb, [text])

    try:
        for bi, b in enumerate(blocks, start=1):
            pool = pools[(b.cond_key, b.target_object)]

            extra = f"\n\n{b.intro_text}" if b.intro_text.strip() else ""

            if b.group_name == "delay" or b.group_name == "feedback":

                text.text = (
                    f"Block {bi}/{len(blocks)}\n\n"
                    f"Object: {b.target_object}"
                    f"{extra}\n\n"
                    f"Press [1] if you think {b.target_object} was in image 1.\n"
                    f"Press [2] if you think {b.target_object} was in image 2.\n\n"
                    f"Press [{settings.KEY_QUIT.upper()}] to quit.\n\n"
                    "Press any key to start."
                )
                ui_psychopy.wait_any_key(win, kb, [text])

                template_path = random.choice(pool.templates)

            # sequential 2AFC

                for ti in range(1, b.n_trials + 1):
                    if kb.getKeys([settings.KEY_QUIT]):
                        raise KeyboardInterrupt

                    img.image = template_path
                    ui_psychopy.draw_for(win, [img], b.template_sec)

                    ui_psychopy.draw_for(win, [fixation], b.pre_fix_sec)

                    delay = random.uniform(*b.delay_range)
                    ui_psychopy.draw_for(win, [fixation], delay)

                    # pick one present + one absent, randomize which comes first
                    present_path = random.choice(pool.present)
                    absent_path = random.choice(pool.absent)

                    target_in_first = 1 if random.random() < 0.5 else 0
                    img1 = present_path if target_in_first else absent_path
                    img2 = absent_path if target_in_first else present_path

                    # Image 1
                    img.image = img1
                    ui_psychopy.draw_for(win, [img], b.fragment_sec)

                    # gap (optional)
                    if GAP_BETWEEN_IMAGES_SEC > 0:
                        ui_psychopy.draw_for(win, [fixation], GAP_BETWEEN_IMAGES_SEC)

                    # Image 2
                    img.image = img2
                    ui_psychopy.draw_for(win, [img], b.fragment_sec)

                    # response: 1 / 2
                    text.text = (
                        f"Which image contained '{b.target_object}'?\n\n"
                        f"[{KEY_IMG1}] = Image 1    [{KEY_IMG2}] = Image 2"
                    )
                    resp_key, rt = get_response_12(win, kb, text, ti, b.n_trials)
                    if resp_key == settings.KEY_QUIT:
                        raise KeyboardInterrupt

                    resp_first = 1 if resp_key == KEY_IMG1 else 0
                    correct = 1 if resp_first == target_in_first else 0

                    # feedback (simple mapping: stem + 'feedback')
                    if b.feedback_enabled:
                        fb = stimuli_io.find_feedback_image(output_root, present_path)
                        img.image = fb
                        ui_psychopy.draw_for(win, [img], settings.FEEDBACK_SEC)


                    ui_psychopy.draw_for(win, [fixation], b.iti_sec)

                    writer.writerow({
                        "participant": exp_info["participant"],
                        "session": exp_info["session"],
                        "group_name": b.group_name,
                        "block_name": b.name,
                        "cond_key": b.cond_key,
                        "trial_in_block": ti,
                        "target_object": b.target_object,
                        "instructed_prior": b.instructed_prior,
                        "true_present_p": b.true_present_p,
                        "delay_sec": round(delay, 4),
                        "fragment_sec": round(b.fragment_sec, 4),
                        "present": target_in_first,  # 1 = target was in Image 1
                        "resp_key": resp_key,
                        "resp_yes": resp_first,       
                        "correct": correct,
                        "rt": round(rt, 4),
                    })
                    f.flush()

            # yes/no
            else:

                text.text = (
                    f"Block {bi}/{len(blocks)}\n\n"
                    f"Object: {b.target_object}"
                    f"{extra}\n\n"
                    f"Press [{settings.KEY_YES.upper()}] if you think {b.target_object} was in image.\n"
                    f"Press [{settings.KEY_NO.upper()}] if you do not think {b.target_object} was in image.\n\n"
                    f"Press [{settings.KEY_QUIT.upper()}] to quit.\n\n"
                    "Press any key to start."
                )
                ui_psychopy.wait_any_key(win, kb, [text])

                template_path = random.choice(pool.templates)
            

                trials = stimuli_io.build_trials(b, pool)

                for ti, t in enumerate(trials, start=1):
                    if kb.getKeys([settings.KEY_QUIT]):
                        raise KeyboardInterrupt

                    img.image = template_path
                    prob_header.text = f"P({b.target_object}) = {int(b.instructed_prior * 100)}%"
                    ui_psychopy.draw_for(win, [img], b.template_sec)

                    ui_psychopy.draw_for(win, [fixation], b.pre_fix_sec)

                    delay = random.uniform(*b.delay_range)
                    ui_psychopy.draw_for(win, [fixation], delay)

                    img.image = t.fragment_path
                    ui_psychopy.draw_for(win, [img], b.fragment_sec)

                    text.text = (
                        f"Was '{b.target_object}' in the image?\n\n"
                        f"[{settings.KEY_YES.upper()}]=Yes    [{settings.KEY_NO.upper()}]=No"
                    )
                    resp_key, rt = ui_psychopy.get_response_text_only(
                        win, kb, prob_header, text, ti, len(trials)
                    )
                    if resp_key == settings.KEY_QUIT:
                        raise KeyboardInterrupt

                    resp_yes = 1 if resp_key == settings.KEY_YES else 0
                    correct = 1 if resp_yes == t.present else 0

                    ui_psychopy.draw_for(win, [fixation], b.iti_sec)

                    writer.writerow({
                        "participant": exp_info["participant"],
                        "session": exp_info["session"],
                        "group_name": b.group_name,
                        "block_name": b.name,
                        "cond_key": b.cond_key,
                        "trial_in_block": ti,
                        "target_object": b.target_object,
                        "instructed_prior": b.instructed_prior,
                        "true_present_p": b.true_present_p,
                        "delay_sec": round(delay, 4),
                        "fragment_sec": round(b.fragment_sec, 4),
                        "present": t.present,
                        "resp_key": resp_key,
                        "resp_yes": resp_yes,
                        "correct": correct,
                        "rt": round(rt, 4),
                    })
                    f.flush()

            text.text = "Nice Done!\n\nPress any key to continue."
            ui_psychopy.wait_any_key(win, kb, [text])

            text.text = "Fika Break.\n\nPress any key to continue."
            ui_psychopy.wait_any_key(win, kb, [text])

        text.text = "Done.\n\nPress any key to quit."
        ui_psychopy.wait_any_key(win, kb, [text])

    except KeyboardInterrupt:
        pass
    finally:
        f.close()
        win.close()
        core.quit()


if __name__ == "__main__":
    run()