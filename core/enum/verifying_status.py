from enum import StrEnum


class VerifyingStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"
    NEED_HUMAN_REVIEW = "need_human_review"
