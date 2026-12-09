"""validation.py - every input check in the project lives here.

Rule used by all validate_* functions:
    valid input   -> return the cleaned value
    invalid input -> return None
"""
import re
from datetime import datetime

DATE_FORMAT = "%d-%m-%Y"      # DD-MM-YYYY
TIME_FORMAT = "%H:%M"         # HH:MM (24-hour)
VALID_GENDERS = ("Male", "Female", "Other")


def validate_text(value):
    """Mandatory text field (specialization, reason...). Must not be empty."""
    value = value.strip()
    return value if value != "" else None


def validate_name(value):
    """Name: letters, spaces and dots only (so 'Dr. Rao' works)."""
    value = value.strip()
    if re.fullmatch(r"[A-Za-z][A-Za-z .]*", value):
        return value
    return None


def validate_age(value):
    """Age must be a positive whole number (1-120)."""
    value = value.strip()
    if value.isdigit() and 1 <= int(value) <= 120:
        return int(value)
    return None


def validate_gender(value):
    value = value.strip().capitalize()
    return value if value in VALID_GENDERS else None


def validate_mobile(value):
    """Exactly 10 digits."""
    value = value.strip()
    return value if value.isdigit() and len(value) == 10 else None


def validate_email(value):
    """Simple format check: something@domain.ext"""
    value = value.strip().lower()
    if re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", value):
        return value
    return None


def validate_date(value):
    """Returns a date object for DD-MM-YYYY, else None."""
    try:
        return datetime.strptime(value.strip(), DATE_FORMAT).date()
    except ValueError:
        return None


def validate_time(value):
    """Returns a time object for HH:MM, else None."""
    try:
        return datetime.strptime(value.strip(), TIME_FORMAT).time()
    except ValueError:
        return None


def is_not_in_past(appointment_date, appointment_time):
    """True if the date + time is now or later (rejects past dates/times)."""
    return datetime.combine(appointment_date, appointment_time) >= datetime.now()


def is_valid_slot_time(appointment_time):
    """Appointments are in 30-minute slots, so minutes must be 00 or 30."""
    return appointment_time.minute in (0, 30)


def parse_timings(value):
    """Turns '09:00-13:00' into (start_time, end_time), else None."""
    parts = value.strip().split("-")
    if len(parts) != 2:
        return None
    start, end = validate_time(parts[0]), validate_time(parts[1])
    if start is None or end is None or start >= end:
        return None
    return start, end


def validate_timings(value):
    """Validates doctor timings and returns them in clean 'HH:MM-HH:MM' form."""
    result = parse_timings(value)
    if result is None:
        return None
    start, end = result
    return f"{start.strftime(TIME_FORMAT)}-{end.strftime(TIME_FORMAT)}"


def is_time_within_timings(appointment_time, timings):
    """True if the time falls inside the doctor's available timings."""
    start, end = parse_timings(timings)
    return start <= appointment_time < end


def get_valid_input(prompt, validator, error_message, optional=False):
    """Keeps asking until the validator accepts the input.

    optional=True: pressing Enter (blank) returns None. Used in update
    screens, where blank means "keep the old value".
    """
    while True:
        raw = input(prompt)
        if optional and raw.strip() == "":
            return None
        result = validator(raw)
        if result is not None:
            return result
        print(f"  Invalid input: {error_message}")