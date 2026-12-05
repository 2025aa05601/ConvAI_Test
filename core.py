"""Core logic for the Savings Goal Planner. Uses deterministic rules and synthetic data."""
from __future__ import annotations
from datetime import date
import calendar
import re

def months_until(deadline: date, today: date | None = None) -> int:
    today = today or date.today()
    if deadline <= today:
        raise ValueError("Deadline must be in the future.")
    months = (deadline.year - today.year) * 12 + deadline.month - today.month
    if deadline.day > today.day:
        months += 1
    return max(1, months)

def calculate_monthly_contribution(target: float, current: float, months: int) -> float:
    if target <= 0:
        raise ValueError("Target amount must be greater than zero.")
    if current < 0:
        raise ValueError("Current savings cannot be negative.")
    if months <= 0:
        raise ValueError("Deadline must be at least one month away.")
    return round(max(0.0, target - current) / months, 2)

def progress_percent(target: float, current: float) -> float:
    if target <= 0:
        return 0.0
    return round(min(100.0, max(0.0, current / target * 100)), 1)

def parse_amount(text: str):
    # Supports ₹1,00,000, Rs 100000, INR 100000, and plain numeric amounts.
    cleaned = text.replace(",", "").replace("₹", "").replace("INR", "").replace("Rs.", "").replace("Rs", "")
    match = re.search(r"\d+(?:\.\d{1,2})?", cleaned)
    return float(match.group()) if match else None

def parse_months(text: str):
    m = re.search(r"(?:in\s*)?(\d+)\s*(?:months?|mos?)\b", text.lower())
    if m:
        return int(m.group(1))
    return None

def deadline_from_months(months: int, today: date | None = None) -> date:
    today = today or date.today()
    month_index = today.month - 1 + months
    year = today.year + month_index // 12
    month = month_index % 12 + 1
    day = min(today.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)
