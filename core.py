
import re
import calendar
from datetime import date


# ---------------------------------------
# SAVINGS CALCULATIONS
# ---------------------------------------

def calculate_monthly_contribution(target, current, months):
    remaining = max(target - current, 0)

    if months <= 0:
        return 0

    return remaining / months


def progress_percent(target, current):
    if target <= 0:
        return 0

    return min((current / target) * 100, 100)


def format_currency(amount):
    return f"₹{amount:,.2f}"


def get_plan_status(target, current):
    if current >= target:
        return "Goal achieved! 🎉"

    return "Savings in progress"


# ---------------------------------------
# INPUT PARSING
# ---------------------------------------

def parse_amount(text):
    match = re.search(
        r"(?:₹|rs\.?|inr)?\s*([\d,]+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )

    if match:
        try:
            return float(match.group(1).replace(",", ""))
        except ValueError:
            return None

    return None


def parse_months(text):
    amount = parse_amount(text)

    if amount is not None and amount > 0 and amount.is_integer():
        return int(amount)

    return None


# ---------------------------------------
# DEADLINE CALCULATIONS
# ---------------------------------------

def deadline_from_months(months, start_date=None):
    start_date = start_date or date.today()

    total_months = start_date.month - 1 + months
    year = start_date.year + total_months // 12
    month = total_months % 12 + 1

    day = min(
        start_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day)


def months_until(deadline, today=None):
    today = today or date.today()

    months = (
        (deadline.year - today.year) * 12
        + deadline.month - today.month
    )

    if deadline.day > today.day:
        months += 1

    return max(months, 0)


# ---------------------------------------
# CHATBOT MESSAGE PROCESSING
# ---------------------------------------

def process_message(message, target, current, months):

    text = message.lower().strip()
    amount = parse_amount(message)

    if any(word in text for word in ["target", "goal"]):

        if amount is not None and amount > 0:
            target = amount
            response = (
                f"Your savings target has been updated to "
                f"{format_currency(amount)}."
            )
        else:
            response = "Please provide a valid positive target amount."

    elif any(word in text for word in [
        "current", "saved", "saving", "balance"
    ]):

        if amount is not None and amount >= 0:
            current = amount
            response = (
                f"Your current savings have been updated to "
                f"{format_currency(amount)}."
            )
        else:
            response = "Please provide a valid current savings amount."

    elif any(word in text for word in [
        "month", "months", "deadline", "time"
    ]):

        new_months = parse_months(message)

        if new_months is not None:
            months = new_months
            response = (
                f"Your savings timeline has been updated to "
                f"{months} months."
            )
        else:
            response = "Please specify a valid whole number of months."

    elif any(word in text for word in [
        "calculate", "plan", "monthly", "contribution"
    ]):

        response = "Here is your updated savings plan."

    elif any(word in text for word in ["help", "options"]):

        response = (
            "You can update your savings plan by sending messages such as:\n\n"
            "- Target 150000\n"
            "- Current savings 30000\n"
            "- Months 10\n"
            "- Calculate my monthly contribution"
        )

    else:

        response = (
            "I can help update your savings target, current savings, "
            "or timeline. Type 'help' to see example commands."
        )

    return response, target, current, months
