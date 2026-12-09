"""doctor.py - Doctor (one record) and DoctorManager (all doctors + menu)."""
from file_handler import FileHandler
from validation import (get_valid_input, validate_name, validate_text,
                        validate_timings)

TIMINGS_HINT = "Use HH:MM-HH:MM in 24-hour time, e.g. 09:00-13:00."


class Doctor:
    """Holds the data of ONE doctor (private attributes + properties)."""

    def __init__(self, doctor_id, name, specialization, timings):
        self.__doctor_id = doctor_id
        self.__name = name
        self.__specialization = specialization
        self.__timings = timings          # stored like "09:00-13:00"

    @property
    def doctor_id(self):
        return self.__doctor_id

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = value

    @property
    def specialization(self):
        return self.__specialization

    @specialization.setter
    def specialization(self, value):
        self.__specialization = value

    @property
    def timings(self):
        return self.__timings

    @timings.setter
    def timings(self, value):
        self.__timings = value

    def to_dict(self):
        return {
            "doctor_id": self.__doctor_id,
            "name": self.__name,
            "specialization": self.__specialization,
            "timings": self.__timings,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["doctor_id"], data["name"],
                   data["specialization"], data["timings"])

    def display(self):
        print(f"Doctor ID      : {self.__doctor_id}")
        print(f"Name           : {self.__name}")
        print(f"Specialization : {self.__specialization}")
        print(f"Timings        : {self.__timings}")


class DoctorManager:
    """Keeps all doctors in memory and saves them to doctors.json."""

    FILE_NAME = "doctors.json"

    def __init__(self, file_handler):
        self.file_handler = file_handler
        self.doctors = self._load_doctors()

    # ---------- storage helpers ----------
    def _load_doctors(self):
        doctors = []
        for record in self.file_handler.load_records(self.FILE_NAME):
            try:
                doctors.append(Doctor.from_dict(record))
            except KeyError:
                print("Warning: skipped a doctor record with missing fields.")
        return doctors

    def _save(self):
        records = [doctor.to_dict() for doctor in self.doctors]
        return self.file_handler.save_records(self.FILE_NAME, records)

    # ---------- lookup (also used by appointment.py) ----------
    def find_doctor(self, doctor_id):
        """Returns the Doctor with this ID, or None."""
        doctor_id = doctor_id.strip().upper()
        for doctor in self.doctors:
            if doctor.doctor_id == doctor_id:
                return doctor
        return None

    # ---------- features ----------
    def add_doctor(self):
        print("\n========== ADD DOCTOR ==========\n")
        name = get_valid_input("Enter Doctor Name: ", validate_name,
                               "Use letters, spaces and dots only.")
        specialization = get_valid_input("Enter Specialization: ", validate_text,
                                         "Specialization cannot be empty.")
        timings = get_valid_input("Enter Available Timings (HH:MM-HH:MM): ",
                                  validate_timings, TIMINGS_HINT)

        doctor_id = FileHandler.generate_id(
            "D", [doctor.doctor_id for doctor in self.doctors])

        # Safety net: IDs must be unique
        if self.find_doctor(doctor_id) is not None:
            print("Error: duplicate Doctor ID. Doctor not added.")
            return

        new_doctor = Doctor(doctor_id, name, specialization, timings)
        self.doctors.append(new_doctor)

        if self._save():
            print("\nDoctor added successfully!")
            print(f"Doctor ID: {doctor_id}")
        else:
            self.doctors.remove(new_doctor)
            print("\nFailed to add doctor: data could not be saved.")

    def view_all_doctors(self):
        print("\n========== ALL DOCTORS ==========\n")
        if not self.doctors:
            print("No doctors added yet.")
            return
        print(f"{'ID':<8}{'Name':<22}{'Specialization':<20}Timings")
        print("-" * 62)
        for d in self.doctors:
            print(f"{d.doctor_id:<8}{d.name:<22}{d.specialization:<20}{d.timings}")

    def search_doctor(self):
        print("\n========== SEARCH DOCTOR ==========\n")
        doctor = self.find_doctor(input("Enter Doctor ID: "))
        if doctor is None:
            print("Doctor not found.")
        else:
            print()
            doctor.display()

    def update_doctor(self):
        print("\n========== UPDATE DOCTOR ==========\n")
        doctor = self.find_doctor(input("Enter Doctor ID: "))
        if doctor is None:
            print("Doctor not found.")
            return

        print()
        doctor.display()
        print("\nPress Enter to keep the current value.\n")

        name = get_valid_input(f"Name [{doctor.name}]: ", validate_name,
                               "Use letters, spaces and dots only.", optional=True)
        specialization = get_valid_input(
            f"Specialization [{doctor.specialization}]: ", validate_text,
            "Specialization cannot be empty.", optional=True)
        timings = get_valid_input(f"Timings [{doctor.timings}]: ",
                                  validate_timings, TIMINGS_HINT, optional=True)

        if name is not None:
            doctor.name = name
        if specialization is not None:
            doctor.specialization = specialization
        if timings is not None:
            doctor.timings = timings

        if self._save():
            print("\nDoctor updated successfully!")
        else:
            print("\nWarning: changes could not be saved to the file.")

    # ---------- submenu ----------
    def menu(self):
        while True:
            print("\n========== DOCTOR MANAGEMENT ==========")
            print("1. Add New Doctor")
            print("2. View All Doctors")
            print("3. Search Doctor by ID")
            print("4. Update Doctor Details")
            print("5. Back to Main Menu")
            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                self.add_doctor()
            elif choice == "2":
                self.view_all_doctors()
            elif choice == "3":
                self.search_doctor()
            elif choice == "4":
                self.update_doctor()
            elif choice == "5":
                return
            else:
                print("Invalid choice. Please enter a number from 1 to 5.")