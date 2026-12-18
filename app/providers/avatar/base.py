from abc import ABC, abstractmethod


class AvatarProvider(ABC):
    @abstractmethod
    def create(self) -> dict:
        raise NotImplementedError
