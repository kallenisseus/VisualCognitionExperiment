# stimuli_io.py
import os
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

import settings


# =========================
# PATH HELPERS
# =========================
def find_output_root() -> str:
    p = os.path.join(settings.PROJECT_ROOT, settings.OUTPUT_DIR_NAME)
    if not os.path.isdir(p):
        raise FileNotFoundError(f"Could not find output folder:\n{p}")
    return p

def list_images(folder: str) -> List[str]:
    if not os.path.isdir(folder):
        return []
    files = [
        os.path.join(folder, fn)
        for fn in os.listdir(folder)
        if fn.lower().endswith(settings.IMG_EXTS)
    ]
    files.sort()
    return files

def stem(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]


def find_subdir_with_object(parent_dir: str, object_name: str) -> str:
    """
    Finds FIRST subfolder that contains object_name in folder name, and has images.
    Example: 75signal_95noise_cat
    """
    if not os.path.isdir(parent_dir):
        raise FileNotFoundError(f"Missing folder: {parent_dir}")

    obj = object_name.lower()
    candidates = []
    for sub in os.listdir(parent_dir):
        full = os.path.join(parent_dir, sub)
        if os.path.isdir(full) and obj in sub.lower():
            if len(list_images(full)) > 0:
                candidates.append(full)

    if not candidates:
        raise FileNotFoundError(f"No image folder for '{object_name}' in:\n{parent_dir}")

    candidates.sort()
    return candidates[0]


def split_feedback_and_normal(paths: List[str]) -> Tuple[List[str], List[str]]:
    normal, feedback = [], []
    for p in paths:
        if settings.FEEDBACK_TOKEN in stem(p).lower():
            feedback.append(p)
        else:
            normal.append(p)
    return normal, feedback


# =========================
# STIM POOL LOADING
# =========================
@dataclass
class StimPool:
    templates: List[str]
    present: List[str]
    absent: List[str]

def load_pool(output_root: str, cond_key: str, object_name: str) -> StimPool:
    if cond_key not in settings.CONDITION_DIRS:
        raise KeyError(f"Unknown cond_key='{cond_key}'")

    # Templates
    template_parent = os.path.join(output_root, settings.TEMPLATE_SUBDIR)
    template_dir = find_subdir_with_object(template_parent, object_name)
    templates = list_images(template_dir)

    # Present/absent fragments
    cond_root = os.path.join(output_root, settings.CONDITION_DIRS[cond_key])
    present_parent = os.path.join(cond_root, settings.PRESENT_FOLDER)
    absent_parent  = os.path.join(cond_root, settings.ABSENT_FOLDER)

    present_dir = find_subdir_with_object(present_parent, object_name)
    absent_dir  = find_subdir_with_object(absent_parent, object_name)

    present_all = list_images(present_dir)
    present, _ = split_feedback_and_normal(present_all)   # never use feedback files as stimuli
    absent = list_images(absent_dir)

    return StimPool(templates=templates, present=present, absent=absent)


# =========================
# TRIAL BUILDING
# =========================
@dataclass
class Trial:
    present: int
    fragment_path: str

def build_trials(block, pool: StimPool) -> List[Trial]:
    trials: List[Trial] = []
    for _ in range(block.n_trials):
        present = 1 if random.random() < block.true_present_p else 0
        frag = random.choice(pool.present if present else pool.absent)
        trials.append(Trial(present=present, fragment_path=frag))
    random.shuffle(trials)
    return trials


# =========================
# FEEDBACK LOOKUP (SIMPLE)
# =========================
def find_feedback_image(output_root: str, fragment_path: str) -> Optional[str]:
    """
    fragment: .../cat1.bmp
    feedback: cat1feedback.<ext>

    Looks only in:
      output/feedback/feedback/object/<same-signalnoise-folder>/cat1feedback.*
    """
    want = (stem(fragment_path) + settings.FEEDBACK_TOKEN).lower()

    feedback_root = os.path.join(
        output_root,
        settings.CONDITION_DIRS["feedback_feedback"],
        settings.PRESENT_FOLDER,
    )

    frag_folder = os.path.basename(os.path.dirname(fragment_path))
    folder = os.path.join(feedback_root, frag_folder)

    for p in list_images(folder):
        if stem(p).lower() == want:
            return p

    return None
