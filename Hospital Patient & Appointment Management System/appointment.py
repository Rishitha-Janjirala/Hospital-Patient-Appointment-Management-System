"""appointment.py - Appointment (one record) and AppointmentManager
(booking rules, searches and reports)."""
from datetime import datetime, time

from file_handler import FileHandler
from validation import (get_valid_input, validate_text, validate_date,
                        validate_time, is_not_in_past, is_valid_slot_time,
                        is_time_within_timings, DATE_FORMAT, TIME_FORMAT)

# The three allowed statuses (constants avoid typing mistakes)
BOOKED = "Booked"
CANCELLED = "Cancelled"
COMPLETED = "Completed"


class Appointment:
    """Holds the data of ONE appointment.

    It stores only patient_id and doctor_id (not their full details),
    which links it to the Patient and Doctor records.
    """

    def __init__(self, appointment_id, patient_id, doctor_id,
                 date, time_text, status, reason):
        self.__appointment_id = appointment_id
        self.__patient_id = patient_id
        self.__doctor_id = doctor_id
        self.__date = date              # text "DD-MM-YYYY"
        self.__time = time_text         # text "HH:MM"
        self.__status = status
        self.__reason = reason

    # Read-only
    @property
    def appointment_id(self):
        return self.__appointment_id

    @property
    def patient_id(self):
        return self.__patient_id

    @property
    def doctor_id(self):
        return self.__doctor_id

    @property
    def reason(self):
        return self.__reason

    # Read + write (changed by reschedule / cancel / complete)
    @property
    def date(self):
        return self.__date

    @date.setter
    def date(self, value):
        self.__date = value

    @property
    def time(self):
        return self.__time

    @time.setter
    def time(self, value):
        self.__time = value

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        self.__status = value

    def get_datetime(self):
        """Date + time as one datetime object (used for sorting)."""
        try:
            return datetime.strptime(f"{self.__date} {self.__time}",
                                     f"{DATE_FORMAT} {TIME_FORMAT}")
        except ValueError:
            return datetime.max          # bad data goes to the end of the list

    def to_dict(self):
        return {
            "appointment_id": self.__appointment_id,
            "patient_id": self.__patient_id,
            "doctor_id": self.__doctor_id,
            "date": self.__date,
            "time": self.__time,
            "status": self.__status,
            "reason": self.__reason,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["appointment_id"], data["patient_id"],
                   data["doctor_id"], data["date"], data["time"],
                   data["status"], data["reason"])


class AppointmentManager:
    """Holds all appointments, enforces booking rules, produces reports."""

    FILE_NAME = "appointments.json"

    def __init__(self, file_handler, patient_manager, doctor_manager):
        self.file_handler = file_handler
        self.patient_manager = patient_manager      # to check patients exist
        self.doctor_manager = doctor_manager        # to check doctors exist
        self.appointments = self._load_appointments()

    # ---------- storage helpers ----------
    def _load_appointments(self):
        appointments = []
        for record in self.file_handler.load_records(self.FILE_NAME):
            try:
                appointments.append(Appointment.from_dict(record))
            except KeyError:
                print("Warning: skipped an appointment record with missing fields.")
        return appointments

    def _save(self):
        records = [appt.to_dict() for appt in self.appointments]
        return self.file_handler.save_records(self.FILE_NAME, records)

    # ---------- lookup and rule helpers ----------
    def find_appointment(self, appointment_id):
        appointment_id = appointment_id.strip().upper()
        for appt in self.appointments:
            if appt.appointment_id == appointment_id:
                return appt
        return None

    def _filter(self, patient_id=None, doctor_id=None, status=None):
        """Returns appointments matching every filter that was given."""
        result = []
        for appt in self.appointments:
            if patient_id and appt.patient_id != patient_id:
                continue
            if doctor_id and appt.doctor_id != doctor_id:
                continue
            if status and appt.status != status:
                continue
            result.append(appt)
        return result

    def is_slot_free(self, doctor_id, date_text, time_text, ignore_id=None):
        """Rules 6 and 7: only BOOKED appointments block a slot.
        Cancelled ones never do. ignore_id lets an appointment be
        rescheduled without clashing with itself."""
        for appt in self.appointments:
            if (appt.doctor_id == doctor_id and appt.date == date_text
                    and appt.time == time_text and appt.status == BOOKED
                    and appt.appointment_id != ignore_id):
                return False
        return True

    def _check_slot(self, doctor, date_obj, time_obj, ignore_id=None):
        """Returns an error message, or None if the slot can be used."""
        if not is_valid_slot_time(time_obj):
            return "Appointments are in 30-minute slots (use :00 or :30)."
        if not is_not_in_past(date_obj, time_obj):
            return "Past dates and times cannot be booked."
        if not is_time_within_timings(time_obj, doctor.timings):
            return f"The doctor is available only between {doctor.timings}."
        date_text = date_obj.strftime(DATE_FORMAT)
        time_text = time_obj.strftime(TIME_FORMAT)
        if not self.is_slot_free(doctor.doctor_id, date_text, time_text, ignore_id):
            return "The doctor already has a booked appointment at that time."
        return None

    def _ask_slot(self, doctor, ignore_id=None):
        """Asks for date and time until a valid free slot is entered.
        Returns (date_text, time_text), or None if the user types 0.
        Used by BOTH booking and rescheduling (no duplicated code)."""
        print(f"Doctor available: {doctor.timings}   (type 0 as the date to cancel)")
        while True:
            date_input = input("Enter Appointment Date (DD-MM-YYYY): ").strip()
            if date_input == "0":
                return None
            date_obj = validate_date(date_input)
            if date_obj is None:
                print("  Invalid date. Use DD-MM-YYYY, e.g. 10-12-2026.")
                continue

            time_obj = validate_time(input("Enter Appointment Time (HH:MM): "))
            if time_obj is None:
                print("  Invalid time. Use HH:MM in 24-hour format, e.g. 10:30.")
                continue

            error = self._check_slot(doctor, date_obj, time_obj, ignore_id)
            if error is not None:
                print(f"  {error}")
                continue

            return date_obj.strftime(DATE_FORMAT), time_obj.strftime(TIME_FORMAT)

    # ---------- display helpers ----------
    def _print_table(self, appointments):
        """One table format for every list in the project."""
        if not appointments:
            print("No appointments found.")
            return
        print(f"{'ID':<8}{'Patient':<9}{'Doctor':<9}{'Date':<12}"
              f"{'Time':<7}{'Status':<11}Reason")
        print("-" * 75)
        for appt in sorted(appointments, key=Appointment.get_datetime):
            print(f"{appt.appointment_id:<8}{appt.patient_id:<9}{appt.doctor_id:<9}"
                  f"{appt.date:<12}{appt.time:<7}{appt.status:<11}{appt.reason}")

    def _summary(self, appointments):
        """e.g. 'Booked: 2 | Completed: 1 | Cancelled: 0'"""
        booked = sum(1 for a in appointments if a.status == BOOKED)
        completed = sum(1 for a in appointments if a.status == COMPLETED)
        cancelled = sum(1 for a in appointments if a.status == CANCELLED)
        return f"Booked: {booked} | Completed: {completed} | Cancelled: {cancelled}"

    # ---------- appointment features ----------
    def book_appointment(self):
        print("\n========== BOOK APPOINTMENT ==========\n")

        # Rules 4 and 5: patient and doctor must exist
        patient = self.patient_manager.find_patient(input("Enter Patient ID: "))
        if patient is None:
            print("Patient not found. Please register the patient first.")
            return
        doctor = self.doctor_manager.find_doctor(input("Enter Doctor ID: "))
        if doctor is None:
            print("Doctor not found. Please add the doctor first.")
            return

        slot = self._ask_slot(doctor)
        if slot is None:
            print("Booking cancelled.")
            return
        date_text, time_text = slot

        reason = get_valid_input("Enter Reason for Visit: ", validate_text,
                                 "Reason cannot be empty.")

        appointment_id = FileHandler.generate_id(
            "A", [appt.appointment_id for appt in self.appointments])
        if self.find_appointment(appointment_id) is not None:   # uniqueness safety net
            print("Error: duplicate Appointment ID. Booking cancelled.")
            return

        new_appt = Appointment(appointment_id, patient.patient_id,
                               doctor.doctor_id, date_text, time_text,
                               BOOKED, reason)
        self.appointments.append(new_appt)

        if self._save():
            print("\nAppointment booked successfully!")
            print(f"Appointment ID: {appointment_id}")
        else:
            self.appointments.remove(new_appt)
            print("\nBooking failed: data could not be saved.")

    def view_all_appointments(self):
        print("\n========== ALL APPOINTMENTS ==========\n")
        self._print_table(self.appointments)

    def search_appointment(self):
        print("\n========== SEARCH APPOINTMENT ==========\n")
        appt = self.find_appointment(input("Enter Appointment ID: "))
        if appt is None:
            print("Appointment not found.")
            return

        patient = self.patient_manager.find_patient(appt.patient_id)
        doctor = self.doctor_manager.find_doctor(appt.doctor_id)
        patient_name = patient.name if patient else "Unknown"
        doctor_name = doctor.name if doctor else "Unknown"

        print()
        print(f"Appointment ID : {appt.appointment_id}")
        print(f"Patient        : {appt.patient_id} ({patient_name})")
        print(f"Doctor         : {appt.doctor_id} ({doctor_name})")
        print(f"Date           : {appt.date}")
        print(f"Time           : {appt.time}")
        print(f"Status         : {appt.status}")
        print(f"Reason         : {appt.reason}")

    def cancel_appointment(self):
        print("\n========== CANCEL APPOINTMENT ==========\n")
        appt = self.find_appointment(input("Enter Appointment ID: "))
        if appt is None:
            print("Appointment not found.")
            return
        if appt.status != BOOKED:
            print(f"Only booked appointments can be cancelled. "
                  f"This one is {appt.status}.")
            return

        print(f"\n{appt.appointment_id}: {appt.date} at {appt.time} "
              f"(Patient {appt.patient_id}, Doctor {appt.doctor_id})")
        if input("Cancel this appointment? (y/n): ").strip().lower() != "y":
            print("Cancellation aborted.")
            return

        appt.status = CANCELLED
        if self._save():
            print("\nAppointment cancelled successfully!")
            print("The time slot is now free for other patients.")
        else:
            appt.status = BOOKED         # undo, since it was not saved
            print("\nCancellation failed: data could not be saved.")

    def reschedule_appointment(self):
        print("\n========== RESCHEDULE APPOINTMENT ==========\n")
        appt = self.find_appointment(input("Enter Appointment ID: "))
        if appt is None:
            print("Appointment not found.")
            return
        if appt.status != BOOKED:
            print(f"Only booked appointments can be rescheduled. "
                  f"This one is {appt.status}.")
            return

        doctor = self.doctor_manager.find_doctor(appt.doctor_id)
        if doctor is None:
            print("Error: the doctor of this appointment no longer exists.")
            return

        print(f"Current slot: {appt.date} at {appt.time}\n")
        # Rule 8: the availability check runs again for the new slot
        slot = self._ask_slot(doctor, ignore_id=appt.appointment_id)
        if slot is None:
            print("Rescheduling cancelled.")
            return

        old_date, old_time = appt.date, appt.time
        appt.date, appt.time = slot

        if self._save():
            print("\nAppointment rescheduled successfully!")
            print(f"New slot: {appt.date} at {appt.time}")
        else:
            appt.date, appt.time = old_date, old_time    # undo
            print("\nRescheduling failed: data could not be saved.")

    def mark_completed(self):
        """Extra helper so the 'Completed' status can actually be used."""
        print("\n========== MARK APPOINTMENT COMPLETED ==========\n")
        appt = self.find_appointment(input("Enter Appointment ID: "))
        if appt is None:
            print("Appointment not found.")
            return
        if appt.status != BOOKED:
            print(f"Only booked appointments can be completed. "
                  f"This one is {appt.status}.")
            return

        appt.status = COMPLETED
        if self._save():
            print("\nAppointment marked as Completed.")
        else:
            appt.status = BOOKED
            print("\nUpdate failed: data could not be saved.")

    def view_by_patient(self):
        print("\n========== APPOINTMENTS BY PATIENT ==========\n")
        patient = self.patient_manager.find_patient(input("Enter Patient ID: "))
        if patient is None:
            print("Patient not found.")
            return
        print(f"\nAppointments of {patient.name} ({patient.patient_id})\n")
        self._print_table(self._filter(patient_id=patient.patient_id))

    def view_by_doctor(self):
        print("\n========== APPOINTMENTS BY DOCTOR ==========\n")
        doctor = self.doctor_manager.find_doctor(input("Enter Doctor ID: "))
        if doctor is None:
            print("Doctor not found.")
            return
        print(f"\nAppointments of {doctor.name} ({doctor.doctor_id})\n")
        self._print_table(self._filter(doctor_id=doctor.doctor_id))

    # ---------- reports (called from the Reports menu in main.py) ----------
    def report_today(self):
        """Today's appointments (cancelled ones are in their own report)."""
        print("\n========== TODAY'S APPOINTMENTS ==========\n")
        today_text = datetime.now().strftime(DATE_FORMAT)
        todays = [a for a in self.appointments
                  if a.date == today_text and a.status != CANCELLED]
        print(f"Date: {today_text}\n")
        self._print_table(todays)

    def report_doctor_wise(self):
        print("\n========== DOCTOR-WISE APPOINTMENT REPORT ==========")
        if not self.doctor_manager.doctors:
            print("\nNo doctors added yet.")
            return
        for doctor in self.doctor_manager.doctors:
            appts = self._filter(doctor_id=doctor.doctor_id)
            print(f"\n{doctor.name} ({doctor.doctor_id}) - {doctor.specialization}")
            self._print_table(appts)
            print(self._summary(appts))

    def report_patient_history(self):
        print("\n========== PATIENT APPOINTMENT HISTORY ==========\n")
        patient = self.patient_manager.find_patient(input("Enter Patient ID: "))
        if patient is None:
            print("Patient not found.")
            return
        appts = self._filter(patient_id=patient.patient_id)
        print()
        patient.display()
        print()
        self._print_table(appts)
        print(self._summary(appts))

    def report_cancelled(self):
        print("\n========== CANCELLED APPOINTMENTS ==========\n")
        self._print_table(self._filter(status=CANCELLED))

    def report_available_slots(self):
        print("\n========== AVAILABLE DOCTOR SLOTS ==========\n")
        doctor = self.doctor_manager.find_doctor(input("Enter Doctor ID: "))
        if doctor is None:
            print("Doctor not found.")
            return
        date_obj = get_valid_input("Enter Date (DD-MM-YYYY): ", validate_date,
                                   "Use DD-MM-YYYY, e.g. 10-12-2026.")
        date_text = date_obj.strftime(DATE_FORMAT)

        # Same 30-minute slots that booking accepts (:00 and :30)
        free_slots = []
        for hour in range(24):
            for minute in (0, 30):
                slot_time = time(hour, minute)
                if not is_time_within_timings(slot_time, doctor.timings):
                    continue
                slot_text = slot_time.strftime(TIME_FORMAT)
                if (is_not_in_past(date_obj, slot_time)
                        and self.is_slot_free(doctor.doctor_id, date_text, slot_text)):
                    free_slots.append(slot_text)

        print(f"\n{doctor.name} ({doctor.doctor_id}) on {date_text}")
        print(f"Working hours: {doctor.timings}\n")
        if not free_slots:
            print("No available slots on this date.")
            return
        print("Available slots:")
        for start in range(0, len(free_slots), 6):      # 6 slots per row
            print("   ".join(free_slots[start:start + 6]))

    # ---------- submenu ----------
    def menu(self):
        while True:
            print("\n========== APPOINTMENT MANAGEMENT ==========")
            print("1. Book Appointment")
            print("2. View All Appointments")
            print("3. Search Appointment by ID")
            print("4. Cancel Appointment")
            print("5. Reschedule Appointment")
            print("6. View Appointments by Patient ID")
            print("7. View Appointments by Doctor ID")
            print("8. Mark Appointment as Completed")
            print("9. Back to Main Menu")
            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                self.book_appointment()
            elif choice == "2":
                self.view_all_appointments()
            elif choice == "3":
                self.search_appointment()
            elif choice == "4":
                self.cancel_appointment()
            elif choice == "5":
                self.reschedule_appointment()
            elif choice == "6":
                self.view_by_patient()
            elif choice == "7":
                self.view_by_doctor()
            elif choice == "8":
                self.mark_completed()
            elif choice == "9":
                return
            else:
                print("Invalid choice. Please enter a number from 1 to 9.")

                