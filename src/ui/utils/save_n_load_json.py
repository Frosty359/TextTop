import json
import os

class SaveNLoad():
    def __init__(self):
        self.preset_file = self.getPresetPath()
        self.preset_dir = os.path.dirname(self.preset_file)
        self.settings_file = self.getFile()


    def getFile(self):
        """Loads the current selected preset from the settings."""
        settings = self.load_preset()
        current_preset = settings.get("current_preset", "")
        if current_preset:
            preset_file_path = os.path.join(self.preset_dir, f"{current_preset}.json")
            if os.path.exists(preset_file_path):
                return preset_file_path
        
        self.add_new_preset("Default", False)
        self.save_preset("current_preset", "Default")
        preset_file_path = os.path.join(self.preset_dir, f"Default.json")
        if os.path.exists(preset_file_path):
            return preset_file_path
    
    def getPresetPath(self):
        # Go up 3 levels from the current file (src/ui/utils -> TextTop)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        self.config_dir = os.path.join(base_dir, "config")
        os.makedirs(self.config_dir, exist_ok=True)  # Ensure the config folder exists

        preset_path = os.path.join(self.config_dir, "current_preset.json")

        if not os.path.exists(preset_path):
            with open(preset_path, "w") as f:
                json.dump({}, f, indent=4)  # Create empty preset

        return preset_path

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
        # Merge nested dictionaries if key exists and both values are dicts
        if key in settings and isinstance(settings[key], dict) and isinstance(value, dict):
            settings[key].update(value)  # Merge the new values into the existing nested dict
        else:
            settings[key] = value  # Just replace if it's not a dict

        with open(self.settings_file, "w") as file:
            json.dump(settings, file, indent=4)  # Pretty-print for readability
    
    def load_preset(self):
        """Loads settings from JSON file, returns an empty dict if the file does not exist."""
        if os.path.exists(self.preset_file):
            try:
                with open(self.preset_file, "r") as file:
                    return json.load(file)
            except json.JSONDecodeError:
                print("Error: Corrupted settings file, resetting...")
                return {}
        return {}

    def save_preset(self, key, value):
        """Updates a single setting in the JSON file without overwriting other settings."""
        settings = self.load_preset()
        # Merge nested dictionaries if key exists and both values are dicts
        if key in settings and isinstance(settings[key], dict) and isinstance(value, dict):
            settings[key].update(value)  # Merge the new values into the existing nested dict
        else:
            settings[key] = value  # Just replace if it's not a dict

        with open(self.preset_file, "w") as file:
            json.dump(settings, file, indent=4)  # Pretty-print for readability
    
    def add_new_preset(self, name, copy):
        new_preset_file = os.path.join(self.preset_dir, f"{name}.json")

        # If the preset already exists, notify and return
        if os.path.exists(new_preset_file):
            return
        
        if copy:
            if os.path.exists(self.settings_file):
                try:
                    with open(self.settings_file, "r") as file:
                        preset_data = json.load(file)
                    with open(new_preset_file, "w") as new_file:
                        json.dump(preset_data, new_file, indent=4)
                except json.JSONDecodeError:
                    print("Error: Corrupted preset file, unable to copy.")
            else:
                print("Error: No current preset to copy from.")
        else:
            # Otherwise, create an empty preset file
            with open(new_preset_file, "w") as new_file:
                json.dump({}, new_file, indent=4)
    
    def delete_preset(self, preset):
        preset_file_path = os.path.join(self.preset_dir, f"{preset}.json")
        if os.path.exists(preset_file_path):
            os.remove(preset_file_path)
        else:
            print(f"Preset {preset} does not exist.")
