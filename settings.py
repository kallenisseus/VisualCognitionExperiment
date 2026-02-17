# settings.py
import os
from dataclasses import dataclass
from typing import Dict, List, Tuple

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR_NAME = "output"
TEMPLATE_SUBDIR = "template"

CONDITION_DIRS = {
    "20": os.path.join("priors", "20"),
    "50": os.path.join("priors", "50"),
    "80": os.path.join("priors", "80"),

    "short": os.path.join("time", "short"),
    "long": os.path.join("time", "long"),

    "feedback_normal": os.path.join("feedback", "normal"),
    "feedback_feedback": os.path.join("feedback", "feedback"),
}

PRESENT_FOLDER = "object"
ABSENT_FOLDER = "noobject"

KEY_YES = "y"
KEY_NO = "n"
KEY_QUIT = "escape"

FULLSCREEN = True
WIN_SIZE = (1920, 1080)     # used if FULLSCREEN=False
IMG_SIZE = (800, 600)      
BG_COLOR = [-0.08, -0.08, -0.08]
TEXT_COLOR = [0.92, 0.92, 0.92]
FIXATION_TEXT = "+"      

TEMPLATE_BLOCK_SEC = 0.5   
PRE_FIX_SEC = 0.0
DELAY_RANGE_DEFAULT = (0.2, 0.2)
FRAGMENT_SEC = 0.5
GAP_BEFORE_QUESTION_SEC = 0.0
ITI_SEC = 0.35
FEEDBACK_SEC = 0.5


IMG_EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp")
FEEDBACK_TOKEN = "feedback"   

# =========================
# RUN MODE (block order)
# =========================
# "random" = randomize group order + randomize inside each group
# "manual" = run blocks in MANUAL_BLOCK_SEQUENCE order (no random)
RUN_MODE = "manual"

# manual order for debugging:
# RUN_MODE = "manual"
# MANUAL_BLOCK_SEQUENCE = ["Delay_0.2", "Delay_2.0"]
MANUAL_BLOCK_SEQUENCE = [ "Feedback_OFF", "Feedback_ON",]
# MANUAL_BLOCK_SEQUENCE = ["Priors_80", "Priors_50", "Priors_20" ]

# =========================
# DESIGN DATA
# =========================
@dataclass
class BlockConfig:
    group_name: str
    name: str
    cond_key: str
    target_object: str
    instructed_prior: float
    n_trials: int

    intro_text: str = ""

    template_sec: float = TEMPLATE_BLOCK_SEC
    pre_fix_sec: float = PRE_FIX_SEC
    delay_range: Tuple[float, float] = DELAY_RANGE_DEFAULT
    fragment_sec: float = FRAGMENT_SEC

    iti_sec: float = ITI_SEC

    true_present_p: float = 0.5
    show_template_once: bool = True
    feedback_enabled: bool = False  


def make_block_groups() -> Dict[str, List[BlockConfig]]:
    """
    All blocks defined in ONE place.
    Change texts here.
    """

    
    num_trials = 60
    return {
        "priors": [
            BlockConfig(
                group_name="priors", name="Priors_20", cond_key="20", target_object="duck",
                instructed_prior=0.20, n_trials=num_trials,
                intro_text=(
                    "In this part, for each picture there is a 20% probability that a duck appears.\n"
                ),
            ),
            BlockConfig(
                group_name="priors", name="Priors_50", cond_key="50", target_object="duck",
                instructed_prior=0.50, n_trials=num_trials,
                intro_text=(
                    "In this part, for each picture there is a 50% probability that a duck appears.\n"
                ),
            ),
            BlockConfig(
                group_name="priors", name="Priors_80", cond_key="80", target_object="duck",
                instructed_prior=0.80, n_trials=num_trials,
                intro_text=(
                    "In this part, for each picture there is an 80% probability that a duck appears.\n"
                ),
            ),
        ],

        "delay": [
            BlockConfig(
                group_name="delay", name="Delay_0.2", cond_key="short", target_object="penguin",
                instructed_prior=0.50, n_trials=60, delay_range=(0.2, 0.2),
                intro_text=(
                    "In this part, you will see two pictures, one containing a penguin and one that do not.\n"
                    "You are to determine which of the pictures you think a penguin appeared in.\n\n"
                    "Also, the time between the templates and the distorted pictures will be short.\n"
                ),
            ),
            BlockConfig(
                group_name="delay", name="Delay_2.0", cond_key="long", target_object="penguin",
                instructed_prior=0.50, n_trials=60, delay_range=(2.0, 2.0),
                intro_text=(
                    "In this part, you will see two pictures, one containing a penguin and one that do not.\n"
                    "You are to determine which of the pictures you think a penguin appeared in.\n\n"
                    "Also, the time between the templates and the distorted pictures will be long.\n"
                ),
            ),
        ],

        "feedback": [
            BlockConfig(
                group_name="feedback", name="Feedback_ON", cond_key="feedback_feedback", target_object="cat",
                instructed_prior=0.50, n_trials=num_trials, feedback_enabled=True,
                intro_text=(
                    "In this part, you will see two pictures, one containing a cat and one that do not.\n"
                    "You are to determine which of the pictures you think a penguin appeared in.\n\n"
                    "In addition you will also receive feedback.\n"
                    "If a cat was in a picture, you will briefly see an image after you answered, showing where the cat was, outlined in red."
                ),
            ),
            BlockConfig(
                group_name="feedback", name="Feedback_OFF", cond_key="short", target_object="penguin",
                instructed_prior=0.50, n_trials=num_trials, feedback_enabled=False,
                intro_text=(
                    "In this part, you will see two pictures, one containing a penguin and one that do not.\n"
                    "You are to determine which of the pictures you think a penguin appeared in.\n\n"
                    
                ),
            ),
        ],

    }