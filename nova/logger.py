from datetime import datetime
import hashlib

class Logger:
    COLORS = {
        "RESET": "\033[0m",
        "BLACK": "\033[30m",
        "RED": "\033[91m",
        "GREEN": "\033[92m",
        "YELLOW": "\033[93m",
        "BLUE": "\033[94m",
        "MAGENTA": "\033[95m",
        "CYAN": "\033[96m",
        "WHITE": "\033[97m",
        "BRIGHT_RED": "\033[91m",
        "BRIGHT_GREEN": "\033[92m",
        "BRIGHT_YELLOW": "\033[93m",
        "BRIGHT_BLUE": "\033[94m",
        "BRIGHT_MAGENTA": "\033[95m",
        "BRIGHT_CYAN": "\033[96m",
        "BRIGHT_WHITE": "\033[97m",
        "ORANGE": "\033[38;5;208m",
        "PINK": "\033[38;5;205m",
        "LIGHT_BLUE": "\033[38;5;81m",
        "LIGHT_GREEN": "\033[38;5;120m",
        "LIGHT_MAGENTA": "\033[38;5;201m",
        "LIGHT_CYAN": "\033[38;5;159m",
        "LIME": "\033[38;5;118m",
        "TURQUOISE": "\033[38;5;45m",
        "VIOLET": "\033[38;5;141m",
    }


    LEVEL_COLORS = {
        "DEBUG": "VIOLET",
        "INFO": "WHITE",
        "TEST": "ORANGE",
        "WARN": "YELLOW",
        "ERROR": "RED",
    }

    def __init__(self):
        self.last_log_time = None

    def _tag_color(self, tag: str):
        """Leichte Variation der Farbe pro Tag erzeugen"""
        # Hash des Tags → Zahl
        h = int(hashlib.md5(tag.encode()).hexdigest(), 16)
        # Wähle aus einer Palette von Farben, z. B. CYAN, MAGENTA, BLUE, GREEN, YELLOW
        palette = ["BLUE", "MAGENTA", "CYAN", "LIME", "TURQUOISE", "PINK", "LIGHT_BLUE", "LIGHT_MAGENTA", "LIGHT_CYAN", "BRIGHT_YELLOW", "BRIGHT_CYAN", "BRIGHT_MAGENTA", "BRIGHT_BLUE", "BRIGHT_RED"]
        return palette[h % len(palette)]

    def log(self, tag: str, message: str, level: str = "INFO"):
        now = datetime.now()
        ts = now.strftime("%H:%M:%S.%f")[:-3]

        # Zeitdifferenz
        delta_str = ""
        if self.last_log_time:
            delta = (now - self.last_log_time).total_seconds()
            delta_str = f" (+{delta:.3f}s)"
        self.last_log_time = now

        # Level-Farbe
        level_color_name = self.LEVEL_COLORS.get(level.upper(), "RESET")
        level_color = self.COLORS.get(level_color_name, self.COLORS["RESET"])

        # Tag-Farbe leicht variiert
        tag_color_name = self._tag_color(tag)
        tag_color = self.COLORS.get(tag_color_name, self.COLORS["RESET"])

        # Ausgabe: Tag in eigener Farbe, Level in Level-Farbe
        print(f"{level_color}[{ts}]{delta_str} [{level.upper()}] {tag_color}[{tag}]{self.COLORS['RESET']} {message}")

# Logger-Instanz
log = Logger().log
