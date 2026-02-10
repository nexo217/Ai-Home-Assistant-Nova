# session.py

import time
from config import CHAT_SYSTEM_PROMPT, USER_GENERAL_INFORMATION


class Session:
    """
    Hält Konversationszustand & Kurzzeitgedächtnis.
    Kein Wissen über GPT, TTS oder Commands.
    """

    def __init__(self, max_history=10, timeout_seconds=120):
        self.history = []
        self.max_history = max_history

        self.state = {}  # z.B. Gerätezustände, letzte Aktionen
        self.expecting_user_response = False

        self.created_at = time.time()
        self.last_interaction = time.time()
        self.timeout_seconds = timeout_seconds

    # ---------- Lifecycle ----------

    def touch(self):
        """Aktualisiert Zeitstempel der letzten Interaktion."""
        self.last_interaction = time.time()

    def is_expired(self) -> bool:
        return (time.time() - self.last_interaction) > self.timeout_seconds

    def reset(self):
        self.history.clear()
        self.state.clear()
        self.expecting_user_response = False
        self.touch()

    # ---------- History ----------

    def add_user_message(self, message: str):
        self.history.append({"role": "user", "content": message})
        self._trim_history()
        self.touch()

    def add_assistant_message(self, message: str):
        self.history.append({"role": "assistant", "content": message})
        self._trim_history()
        self.touch()

    def _trim_history(self):
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]

    def get_history(self):
        return list(self.history)

    # ---------- State ----------

    def set_state(self, key: str, value):
        self.state[key] = value

    def get_state(self, key: str, default=None):
        return self.state.get(key, default)
    
    def get_state_messages(self):
        """
        Liefert einen kompakten Überblick über alle aktuellen Session-Zustände
        als eine System-Nachricht.
        """
        if not self.state:
            return []

        lines = ["Aktuelle Session-Zustände:"]
        for key, value in self.state.items():
            lines.append(f"- {key}: {value}")

        return [{
            "role": "system",
            "content": "\n".join(lines)
        }]


    # ---------- Prompt ----------

    def build_prompt_messages(self):
        """
        Liefert ALLE Messages für GPT:
        System + States + History
        """
        messages = [{
            "role": "system",
            "content": CHAT_SYSTEM_PROMPT + "\n" + USER_GENERAL_INFORMATION
        }]

        messages += self.get_state_messages()
        messages += self.get_history()

        return messages