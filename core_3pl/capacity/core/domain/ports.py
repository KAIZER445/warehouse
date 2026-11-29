from abc import ABC, abstractmethod

from capacity.core.domain.entities import Capacity

class Capacity(ABC):

    @abstractmethod
    def get(self) -> Capacity | None: ...

    @abstractmethod
    def get_for_update(self) -> Capacity | None: ...

    @abstractmethod
    def save(self): ...