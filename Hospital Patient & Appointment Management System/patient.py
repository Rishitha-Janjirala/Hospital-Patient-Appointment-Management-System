"""patient.py - Patient (one record) and PatientManager (all patients + menu)."""
from file_handler import FileHandler
from validation import (get_valid_input, validate_name, validate_age,
                        validate_gender, validate_mobile, validate_email)


class Patient:
    """Holds the data of ONE patient.

    Attributes start with __ (private), so they can only be read or changed
    through the properties below. This is encapsulation.
    """

    def __init__(self, patient_id, name, age, gender, mobile, email):
        self.__patient_id = patient_id
        self.__name = name
        self.__age = age
        self.__gender = gender
        self.__mobile = mobile
        self.__email = email

    # Read-only: an ID must never change after creation
    @property
    def patient_id(self):
        return self.__patient_id

    # Read + write properties
    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = value

    @property
    def age(self):
        return self.__age

    @age.setter
    def age(self, value):
        self.__age = value

    @property
    def gender(self):
        return self.__gender

    @gender.setter
    def gender(self, value):
        self.__gender = value

    @property
    def mobile(self):
        return self.__mobile

    @mobile.setter
    def mobile(self, value):
        self.__mobile = value

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        self.__email = value

    def to_dict(self):
        """Object -> dictionary (so it can be saved as JSON)."""
        return {
            "patient_id": self.__patient_id,
            "name": self.__name,
            "age": self.__age,
            "gender": self.__gender,
            "mobile": self.__mobile,
            "email": self.__email,
        }

    @classmethod
    def from_dict(cls, data):
        """Dictionary (from JSON) -> Patient object."""
        return cls(data["patient_id"], data["name"], data["age"],
                   data["gender"], data["mobile"], data["email"])

    def display(self):
        print(f"Patient ID : {self.__patient_id}")
        print(f"Name       : {self.__name}")
        print(f"Age        : {self.__age}")
        print(f"Gender     : {self.__gender}")
        print(f"Mobile     : {self.__mobile}")
        print(f"Email      : {self.__email}")


class PatientManager:
    """Keeps all patients in memory and saves them to patients.json."""

    FILE_NAME = "patients.json"

    def __init__(self, file_handler):
        self.file_handler = file_handler
        self.patients = self._load_patients()

    # ---------- storage helpers ----------
    def _load_patients(self):
        patients = []
        for record in self.file_handler.load_records(self.FILE_NAME):
            try:
                patients.append(Patient.from_dict(record))
            except KeyError:
                print("Warning: skipped a patient record with missing fields.")
        return patients

    def _save(self):
        records = [patient.to_dict() for patient in self.patients]
        return self.file_handler.save_records(self.FILE_NAME, records)

    # ---------- lookup (also used by appointment.py) ----------
    def find_patient(self, patient_id):
        """Returns the Patient with this ID, or None."""
        patient_id = patient_id.strip().upper()
        for patient in self.patients:
            if patient.patient_id == patient_id:
                return patient
        return None

    # ---------- features ----------
    def register_patient(self):
        print("\n========== PATIENT REGISTRATION ==========\n")
        name = get_valid_input("Enter Patient Name: ", validate_name,
                               "Use letters, spaces and dots only.")
        age = get_valid_input("Enter Age: ", validate_age,
                              "Age must be a whole number from 1 to 120.")
        gender = get_valid_input("Enter Gender (Male/Female/Other): ",
                                 validate_gender, "Enter Male, Female or Other.")
        mobile = get_valid_input("Enter Mobile: ", validate_mobile,
                                 "Mobile number must be exactly 10 digits.")
        email = get_valid_input("Enter Email: ", validate_email,
                                "Enter a valid email like name@example.com.")

        patient_id = FileHandler.generate_id(
            "P", [patient.patient_id for patient in self.patients])

        # Safety net: IDs must be unique
        if self.find_patient(patient_id) is not None:
            print("Error: duplicate Patient ID. Registration cancelled.")
            return

        new_patient = Patient(patient_id, name, age, gender, mobile, email)
        self.patients.append(new_patient)

        if self._save():
            print("\nPatient registered successfully!")
            print(f"Patient ID: {patient_id}")
        else:
            self.patients.remove(new_patient)   # undo, since it was not saved
            print("\nRegistration failed: data could not be saved.")

    def view_all_patients(self):
        print("\n========== ALL PATIENTS ==========\n")
        if not self.patients:
            print("No patients registered yet.")
            return
        print(f"{'ID':<8}{'Name':<22}{'Age':<6}{'Gender':<9}{'Mobile':<13}Email")
        print("-" * 75)
        for p in self.patients:
            print(f"{p.patient_id:<8}{p.name:<22}{p.age:<6}{p.gender:<9}"
                  f"{p.mobile:<13}{p.email}")

    def search_patient(self):
        print("\n========== SEARCH PATIENT ==========\n")
        patient_id = input("Enter Patient ID: ")
        patient = self.find_patient(patient_id)
        if patient is None:
            print("Patient not found.")
        else:
            print()
            patient.display()

    def update_patient(self):
        print("\n========== UPDATE PATIENT ==========\n")
        patient = self.find_patient(input("Enter Patient ID: "))
        if patient is None:
            print("Patient not found.")
            return

        print()
        patient.display()
        print("\nPress Enter to keep the current value.\n")

        # optional=True -> blank input returns None, meaning "no change"
        name = get_valid_input(f"Name [{patient.name}]: ", validate_name,
                               "Use letters, spaces and dots only.", optional=True)
        age = get_valid_input(f"Age [{patient.age}]: ", validate_age,
                              "Age must be a whole number from 1 to 120.", optional=True)
        gender = get_valid_input(f"Gender [{patient.gender}]: ", validate_gender,
                                 "Enter Male, Female or Other.", optional=True)
        mobile = get_valid_input(f"Mobile [{patient.mobile}]: ", validate_mobile,
                                 "Mobile number must be exactly 10 digits.", optional=True)
        email = get_valid_input(f"Email [{patient.email}]: ", validate_email,
                                "Enter a valid email like name@example.com.", optional=True)

        if name is not None:
            patient.name = name
        if age is not None:
            patient.age = age
        if gender is not None:
            patient.gender = gender
        if mobile is not None:
            patient.mobile = mobile
        if email is not None:
            patient.email = email

        if self._save():
            print("\nPatient updated successfully!")
        else:
            print("\nWarning: changes could not be saved to the file.")

    # ---------- submenu ----------
    def menu(self):
        while True:
            print("\n========== PATIENT MANAGEMENT ==========")
            print("1. Register New Patient")
            print("2. View All Patients")
            print("3. Search Patient by ID")
            print("4. Update Patient Details")
            print("5. Back to Main Menu")
            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                self.register_patient()
            elif choice == "2":
                self.view_all_patients()
            elif choice == "3":
                self.search_patient()
            elif choice == "4":
                self.update_patient()
            elif choice == "5":
                return
            else:
                print("Invalid choice. Please enter a number from 1 to 5.")