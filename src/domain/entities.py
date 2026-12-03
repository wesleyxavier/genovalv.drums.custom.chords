from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING
from uuid import uuid4

if TYPE_CHECKING:
    from .states import JobState


class JobStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class SourceType(str, Enum):
    PLAYLIST_URL = "playlist_url"
    LOCAL_DIR = "local_dir"
    MP3 = "mp3"


class LlmModel(str, Enum):
    GEMMA = "gemma"
    QWEN36 = "qwen3.6"
    NONE = "none"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class Bar:
    compasso: int
    inicio: float
    fim: float


@dataclass(frozen=True)
class DrumEvent:
    time: float
    instrument: str
    intensity: float = 1.0


@dataclass(frozen=True)
class DrumPattern:
    compasso: int
    code: str


@dataclass(frozen=True)
class LyricWord:
    word: str
    start: float
    end: float


@dataclass(frozen=True)
class LyricSegment:
    start: float
    end: float
    text: str
    words: tuple[LyricWord, ...] = ()


@dataclass
class TrackResult:
    job_id: str
    playlist_name: str
    track_id: str
    title: str
    source_path: str
    id: str = field(default_factory=lambda: str(uuid4()))
    bpm: float | None = None
    status: JobStatus = JobStatus.PENDING
    step_statuses: dict[str, str] = field(default_factory=dict)
    out_cifra_path: str | None = None
    out_drums_path: str | None = None
    out_no_drums_path: str | None = None
    log_path: str | None = None
    error_message: str | None = None


@dataclass
class ProcessingJob:
    source_type: SourceType
    source_ref: str
    lang: str = "pt"
    llm_model: LlmModel = LlmModel.GEMMA
    force: bool = False
    id: str = field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.PENDING
    current_step: str | None = None
    error_message: str | None = None
    created_at: datetime = field(default_factory=utc_now)
    finished_at: datetime | None = None
    _state: JobState | None = field(default=None, init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        from .states import state_for

        self._state = state_for(self.status)

    @property
    def state(self) -> JobState:
        from .states import state_for

        if self._state is None or self._state.status != self.status:
            self._state = state_for(self.status)
        return self._state

    def start(self, step: str | None = None) -> None:
        self.state.start(self, step=step)

    def complete(self) -> None:
        self.state.complete(self)

    def fail(self, error_message: str) -> None:
        self.state.fail(self, error_message)
