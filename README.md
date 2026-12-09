# Hospital Patient & Appointment Management System

A menu-driven hospital management application built with Python and JSON file storage. It supports patient registration, doctor management, appointment scheduling, appointment updates, and operational reports through a command-line interface.

## Features

### Patient Management
- Register new patients.
- View all registered patients.
- Search for a patient using their Patient ID.
- Update patient details while keeping existing values when fields are left blank.
- Automatically generate unique patient IDs (`P001`, `P002`, ...).

### Doctor Management
- Add doctors with their specialization and available working hours.
- View all doctors.
- Search for a doctor using their Doctor ID.
- Update doctor details.
- Automatically generate unique doctor IDs (`D001`, `D002`, ...).

### Appointment Management
- Book appointments for registered patients with existing doctors.
- View all appointments and search by Appointment ID.
- Cancel booked appointments.
- Reschedule booked appointments.
- View appointments by patient or doctor.
- Mark booked appointments as completed.
- Automatically generate unique appointment IDs (`A001`, `A002`, ...).
- Validate appointment dates, times, doctor working hours, and slot availability.
- Use 30-minute appointment slots (`:00` and `:30`).
- Prevent booking in the past and prevent conflicting bookings for the same doctor.

### Reports
- Today's appointments (excluding cancelled appointments).
- Doctor-wise appointment report with status summaries.
- Patient appointment history.
- Cancelled appointments report.
- Available slots for a selected doctor and date.

## Technologies Used

- **Python 3**
- **JSON** for persistent local data storage
- **Python standard library** modules, including `json`, `os`, `re`, and `datetime`

No third-party Python packages are required by the project code.

## Project Structure

```text
Hospital Patient & Appointment Management System/
│
├── main.py                 # Application entry point and main menu
├── patient.py              # Patient model and patient-management operations
├── doctor.py               # Doctor model and doctor-management operations
├── appointment.py          # Appointment model, scheduling, and reports
├── file_handler.py         # Centralized JSON file read/write operations
├── validation.py           # Input validation and appointment-time rules
│
└── data/
    ├── patients.json       # Patient records
    ├── doctors.json        # Doctor records
    └── appointments.json   # Appointment records
```

## Requirements

- Python 3.8 or later (recommended).
- A terminal or command prompt.

Check your Python installation:

```bash
python --version
```

On some systems, use:

```bash
python3 --version
```

## How to Run

1. Download or clone the project.
2. Open a terminal in the project directory (the directory containing `main.py`).
3. Run:

```bash
python main.py
```

On systems where the Python command is `python3`:

```bash
python3 main.py
```

The application displays the main menu:

```text
========== HOSPITAL MANAGEMENT SYSTEM ==========

1. Patient Management
2. Doctor Management
3. Appointment Management
4. Reports
5. Exit
```

Choose an option by entering its corresponding number. Each management section has its own submenu.

## Input Formats and Validation

| Field | Expected format / rule |
|---|---|
| Patient and doctor names | Letters, spaces, and dots |
| Patient age | Whole number from 1 to 120 |
| Gender | Male, Female, or Other |
| Mobile number | Exactly 10 digits |
| Email | Standard email-like format, e.g. `name@example.com` |
| Doctor timings | 24-hour format: `HH:MM-HH:MM`, e.g. `09:00-17:00` |
| Appointment date | `DD-MM-YYYY`, e.g. `10-12-2026` |
| Appointment time | 24-hour format: `HH:MM`, e.g. `10:30` |
| Appointment slot interval | 30 minutes (`:00` or `:30`) |

The application repeatedly prompts for input when a value is invalid. During updates, pressing Enter keeps the current value.

## Data Storage

All records are stored locally in JSON files inside the `data/` directory:

- `patients.json`
- `doctors.json`
- `appointments.json`

The `FileHandler` class centralizes JSON file operations. It creates the data directory and missing JSON files when the application starts. Changes are saved to disk as they are made.

If a JSON file is empty, it is treated as an empty record list. If a file contains invalid JSON, the handler attempts to preserve it with a `.corrupt` extension before creating a fresh data file.

**Important:** These files contain the application's records. Back them up before manually editing or deleting them.

## Application Design

The project separates responsibilities across modules:

- **Model classes** (`Patient`, `Doctor`, and `Appointment`) represent individual records.
- **Manager classes** handle collections of records and the operations available in each module.
- **`FileHandler`** provides shared JSON persistence.
- **`validation.py`** contains reusable validation functions.
- **`main.py`** creates the managers, connects their dependencies, and runs the menus.

Patient and doctor records use private attributes with properties to control access. Their `to_dict()` and `from_dict()` methods convert between Python objects and JSON-compatible dictionaries.

## Appointment Statuses

Appointments use the following statuses:

- `Booked`
- `Completed`
- `Cancelled`

Only booked appointments can be cancelled, rescheduled, or marked as completed. Cancelling a booked appointment makes its time slot available again.

## Limitations

- This is a command-line application, not a web or mobile application.
- Data is stored in local JSON files; there is no database server or multi-user synchronization.
- The project does not include authentication or role-based access.
- Patient and appointment data should be treated as sample/local application data, not as a production medical-record system.

## Future Enhancements

Possible extensions include:

- A graphical or web-based user interface.
- Database integration (such as SQLite, MySQL, or PostgreSQL).
- User authentication and role-based permissions.
- More advanced appointment notifications and audit logs.
- Automated unit and integration tests.

## License

No license is specified for this project. Add a license file if you intend to distribute or reuse the project publicly.
