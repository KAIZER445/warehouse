from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from logs.core.domain.enums import EventSource, EventType


@dataclass
class LogFilter:
    tenant_id: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    event_source: EventSource | None = None
    event_type: EventType | None = None

@dataclass
class LogEntry:
    tenant_id: str
    event_source: EventSource
    event_type: EventType
    details: dict


class LogsServicePort(ABC):
    @abstractmethod
    def get_logs(self, filter: LogFilter) -> list: ...

    @abstractmethod
    def create_logs(self, entry: LogEntry) -> None: ...
