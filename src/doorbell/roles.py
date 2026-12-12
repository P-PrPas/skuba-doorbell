"""Label -> role mapping (config: configs/label_roles.yaml)."""
from functools import lru_cache
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "configs" / "label_roles.yaml"
ROLES = ["doorbell", "hard_negative", "knock", "general_negative",
         "noise_bg", "speech_bg", "music_bg", "rir"]


@lru_cache(maxsize=1)
def load_config(path=CONFIG):
    return yaml.safe_load(Path(path).read_text())


def role_from_mids(mids):
    """Clip role from an iterable of AudioSet MIDs, using the precedence in the config."""
    cfg = load_config()
    mids = set(mids)
    for role in cfg["precedence"]:
        if mids & set(cfg[role]):
            return role
    return cfg["default_role"]


def matched_classes(mids, role):
    """Names of the classes of `role` present in mids (used for per-class hard-negative counts)."""
    cfg = load_config()
    return [cfg[role][m] for m in mids if m in cfg[role]]
