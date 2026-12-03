from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .entities import JobStatus, utc_now
from .exceptions import InvalidStateTransitionError

if TYPE_CHECKING:
    from .entities import ProcessingJob


class JobState(ABC):
    status: JobStatus

    def start(self, job: ProcessingJob, step: str | None = None) -> None:
        raise InvalidStateTransitionError(f"Cannot start job from state {self.status.value}")

    def complete(self, job: ProcessingJob) -> None:
        raise InvalidStateTransitionError(f"Cannot complete job from state {self.status.value}")

    def fail(self, job: ProcessingJob, error_message: str) -> None:
        raise InvalidStateTransitionError(f"Cannot fail job from state {self.status.value}")

    @abstractmethod
    def is_terminal(self) -> bool:
        """Whether this state represents a finished lifecycle."""


class PendingState(JobState):
    status = JobStatus.PENDING

    def start(self, job: ProcessingJob, step: str | None = None) -> None:
        job.status = JobStatus.RUNNING
        job.current_step = step
        job.error_message = None
        job._state = RunningState()

    def is_terminal(self) -> bool:
        return False


class RunningState(JobState):
    status = JobStatus.RUNNING

    def complete(self, job: ProcessingJob) -> None:
        job.status = JobStatus.COMPLETED
        job.current_step = None
        job.error_message = None
        job.finished_at = utc_now()
        job._state = CompletedState()

    def fail(self, job: ProcessingJob, error_message: str) -> None:
        job.status = JobStatus.FAILED
        job.error_message = (error_message or "Unknown error").strip()
        job.finished_at = utc_now()
        job._state = FailedState()

    def is_terminal(self) -> bool:
        return False


class CompletedState(JobState):
    status = JobStatus.COMPLETED

    def is_terminal(self) -> bool:
        return True


class FailedState(JobState):
    status = JobStatus.FAILED

    def is_terminal(self) -> bool:
        return True


_STATE_MAP: dict[JobStatus, type[JobState]] = {
    JobStatus.PENDING: PendingState,
    JobStatus.RUNNING: RunningState,
    JobStatus.COMPLETED: CompletedState,
    JobStatus.FAILED: FailedState,
}


def state_for(status: JobStatus | str) -> JobState:
    resolved = status if isinstance(status, JobStatus) else JobStatus(status)
    return _STATE_MAP[resolved]()
