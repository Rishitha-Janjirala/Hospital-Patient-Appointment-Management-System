"""main.py - run this file to start the application:  python main.py"""
from file_handler import FileHandler
from patient import PatientManager
from doctor import DoctorManager
from appointment import AppointmentManager


def reports_menu(appointment_manager):
    """Reports submenu. The report logic lives in AppointmentManager."""
    while True:
        print("\n========== REPORTS ==========")
        print("1. Today's Appointments")
        print("2. Doctor-wise Appointment Report")
        print("3. Patient Appointment History")
        print("4. Cancelled Appointments Report")
        print("5. Available Doctor Slots")
        print("6. Back to Main Menu")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            appointment_manager.report_today()
        elif choice == "2":
            appointment_manager.report_doctor_wise()
        elif choice == "3":
            appointment_manager.report_patient_history()
        elif choice == "4":
            appointment_manager.report_cancelled()
        elif choice == "5":
            appointment_manager.report_available_slots()
        elif choice == "6":
            return
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


def main():
    # One FileHandler is shared by every manager.
    # Managers load their JSON data when they are created (application start).
    file_handler = FileHandler()
    patient_manager = PatientManager(file_handler)
    doctor_manager = DoctorManager(file_handler)
    # AppointmentManager needs the other two to check that IDs exist.
    appointment_manager = AppointmentManager(file_handler, patient_manager,
                                             doctor_manager)

    while True:
        print("\n========== HOSPITAL MANAGEMENT SYSTEM ==========\n")
        print("1. Patient Management")
        print("2. Doctor Management")
        print("3. Appointment Management")
        print("4. Reports")
        print("5. Exit")
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            patient_manager.menu()
        elif choice == "2":
            doctor_manager.menu()
        elif choice == "3":
            appointment_manager.menu()
        elif choice == "4":
            reports_menu(appointment_manager)
        elif choice == "5":
            print("\nThank you for using the Hospital Management System. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C is safe: every change is saved the moment it is made.
        print("\n\nProgram stopped. Your data is saved. Goodbye!")