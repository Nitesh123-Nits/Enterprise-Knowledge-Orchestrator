from core.config import MEMORY_WINDOW

class ConversationMemory:
    """Sliding-window conversation memory for multi-turn chat."""

    def __init__(self, window: int = MEMORY_WINDOW):
        self.window = window
        self._history: list[dict] = []

    def add(self, role: str, content: str):
        self._history.append({"role": role, "content": content})
        if len(self._history) > self.window * 2:
            self._history = self._history[-(self.window * 2):]

    def get_as_tuples(self) -> list[tuple[str, str]]:
        return [(m["role"], m["content"]) for m in self._history]

    def get_all(self) -> list[dict]:
        return list(self._history)

    def clear(self):
        self._history = []

    def __len__(self):
        return len(self._history)
