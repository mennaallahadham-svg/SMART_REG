
# =========================================
# SMART REG - SIMULATION CONFIGURATION
# =========================================


def get_positive_integer(message, default):

    while True:

        value = input(
            f"{message} [{default}]: "
        ).strip()

        if value == "":
            return default

        try:
            number = int(value)

            if number > 0:
                return number

            print("Please enter a number greater than zero.")

        except ValueError:
            print("Invalid input! Please enter a whole number.")


def get_positive_float(message, default):

    while True:

        value = input(
            f"{message} [{default}]: "
        ).strip()

        if value == "":
            return default

        try:
            number = float(value)

            if number > 0:
                return number

            print("Please enter a number greater than zero.")

        except ValueError:
            print("Invalid input! Please enter a valid number.")


def get_yes_no(message, default=True):

    default_text = "Y/n" if default else "y/N"

    while True:

        value = input(
            f"{message} ({default_text}): "
        ).strip().lower()

        if value == "":
            return default

        if value in ["y", "yes"]:
            return True

        if value in ["n", "no"]:
            return False

        print("Please enter Y or N.")


# =========================================
# GET ALL SIMULATION SETTINGS
# =========================================

def get_simulation_config():

    print("\n===================================")
    print("   SMART REG CONFIGURATION")
    print("===================================")

    print("\n--- GENERAL SETTINGS ---")

    student_count = get_positive_integer(
        "Number of students",
        5
    )

    arrival_interval = get_positive_float(
        "Arrival interval in minutes",
        2
    )

    print("\n--- RECEPTION OFFICE ---")

    reception_employees = get_positive_integer(
        "Reception employees",
        2
    )

    reception_service_time = get_positive_float(
        "Reception service time",
        2
    )

    print("\n--- REGISTRATION OFFICE ---")

    registration_employees = get_positive_integer(
        "Registration employees",
        2
    )

    registration_service_time = get_positive_float(
        "Registration service time",
        5
    )

    print("\n--- PAYMENT OFFICE ---")

    payment_employees = get_positive_integer(
        "Payment employees",
        1
    )

    payment_service_time = get_positive_float(
        "Payment service time",
        3
    )

    print("\n--- CONFIRMATION OFFICE ---")

    confirmation_employees = get_positive_integer(
        "Confirmation employees",
        1
    )

    confirmation_service_time = get_positive_float(
        "Confirmation service time",
        1
    )

    print("\n--- SIMULATION EVENTS ---")

    enable_events = get_yes_no(
        "Enable dynamic events?",
        True
    )

    rush_students = 0

    if enable_events:

        rush_students = get_positive_integer(
            "Number of additional rush students",
            3
        )

    config = {

        "student_count": student_count,
        "arrival_interval": arrival_interval,

        "reception_employees": reception_employees,
        "reception_service_time": reception_service_time,

        "registration_employees": registration_employees,
        "registration_service_time": registration_service_time,

        "payment_employees": payment_employees,
        "payment_service_time": payment_service_time,

        "confirmation_employees": confirmation_employees,
        "confirmation_service_time": confirmation_service_time,

        "enable_events": enable_events,
        "rush_students": rush_students

    }

    print("\n===================================")
    print("   CONFIGURATION COMPLETED")
    print("===================================")

    return config


# =========================================
# TEST
# =========================================

if __name__ == "__main__":

    settings = get_simulation_config()

    print("\n===== YOUR SELECTED SETTINGS =====")

    for key, value in settings.items():

        print(f"{key}: {value}")

    print("\nConfiguration loaded successfully!")
