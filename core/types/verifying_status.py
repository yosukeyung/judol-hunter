from typing import Literal

VerifyingStatus = Literal[
    "pending",
    "in_progress",
    "completed",
    "failed",
    "canceled",
    "need_human_review",
]
