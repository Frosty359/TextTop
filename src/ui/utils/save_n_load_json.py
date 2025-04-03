import json
import os

class SaveNLoad():
    def __init__(self):
        self.settings_file = self.getFile()

    def getFile(self):
        return "C:/Users/max03/Downloads/VS Programs/TextTop/config/texttop_settings.json"

    def load_settings(self):
        """Loads settings from JSON file, returns an empty dict if the file does not exist."""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                print("Error: Corrupted settings file, resetting...")
                return {}
        return {}

    def save_setting(self, key, value):
        """Updates a single setting in the JSON file without overwriting other settings."""
        settings = self.load_settings()
        settings[key] = value  # Update only the given setting
        with open(self.settings_file, "w") as file:
            json.dump(settings, file, indent=4)  # Pretty-print for readability
