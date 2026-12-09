"""file_handler.py - the ONLY file that reads or writes JSON."""
import json
import os


class FileHandler:
    FILE_NAMES = ("patients.json", "doctors.json", "appointments.json")

    def __init__(self, data_folder=None):
        if data_folder is None:
            # data/ folder next to this file, wherever the project is run from
            base_folder = os.path.dirname(os.path.abspath(__file__))
            data_folder = os.path.join(base_folder, "data")
        self.data_folder = data_folder
        self.create_files_if_missing()

    def _path(self, file_name):
        return os.path.join(self.data_folder, file_name)

    def create_files_if_missing(self):
        """Creates data/ and the three JSON files (each holding []) if absent."""
        try:
            os.makedirs(self.data_folder, exist_ok=True)
            for file_name in self.FILE_NAMES:
                if not os.path.exists(self._path(file_name)):
                    self.save_records(file_name, [])
        except OSError as error:
            print(f"Error: could not create data files: {error}")

    def load_records(self, file_name):
        """Returns a list of records. Missing/empty/corrupt file -> []."""
        path = self._path(file_name)
        try:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read().strip()
            if content == "":                      # empty file
                return []
            data = json.loads(content)
            if not isinstance(data, list):
                raise ValueError("JSON file must contain a list")
            return data
        except FileNotFoundError:                  # file deleted while running
            self.save_records(file_name, [])
            return []
        except (json.JSONDecodeError, ValueError):
            # Keep the broken file as a backup so no data is silently lost.
            print(f"Warning: {file_name} is corrupted. Saved a backup copy.")
            try:
                os.replace(path, path + ".corrupt")
            except OSError:
                pass
            self.save_records(file_name, [])
            return []
        except OSError as error:
            print(f"Error: could not read {file_name}: {error}")
            return []

    def save_records(self, file_name, records):
        """Writes the full list to disk. Returns True on success."""
        path = self._path(file_name)
        temp_path = path + ".tmp"
        try:
            # Write to a temp file first, then swap it in. If the program
            # crashes mid-write, the old file stays intact.
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(records, file, indent=4)
            os.replace(temp_path, path)
            return True
        except (OSError, TypeError) as error:
            print(f"Error: could not save {file_name}: {error}")
            return False

    @staticmethod
    def generate_id(prefix, existing_ids):
        """Next unique ID: ('P', ['P001','P002']) -> 'P003'."""
        highest = 0
        for record_id in existing_ids:
            number_part = record_id[len(prefix):]
            if number_part.isdigit():
                highest = max(highest, int(number_part))
        return f"{prefix}{highest + 1:03d}"