from enum import StrEnum


class DetectionCategory(StrEnum):
    JUDOL = "judol"
    DEFACEMENT_JUDOL = "defacement_judol"
    PHISHING = "phishing"
    PINJOL_ILEGAL = "pinjol_ilegal"
    CLEAN = "clean"
