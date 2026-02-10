# command_parser.py
import re
import json
from logger import log

def extract_commands(text: str):
    """
    Findet das ERSTE JSON-Array im Text und parsed es.
    Funktioniert auch bei:
    '[{...}]Danke!'
    """
    try:
        log("CMD", f"Extracting commands from text...")
        match = re.search(r'\[\s*\{.*?\}\s*\]', text, re.DOTALL)
        if not match:
            return []

        json_str = match.group(0)
        log("CMD", f"Extracted command JSON: {json_str}")
        return json.loads(json_str)

    except Exception as e:
        log("CMD", f"Fehler beim Command-Parsing: {e}")
        return []


def remove_commands_from_text(text: str) -> str:
    """Entfernt JSON-Commands aus dem gesprochenen Text"""
    return re.sub(r'\[.*\]', '', text, flags=re.DOTALL).strip()
