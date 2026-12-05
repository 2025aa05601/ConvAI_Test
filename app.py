import streamlit as st
from datetime import date
import re
from core import calculate_monthly_contribution, progress_percent, parse_amount, parse_months, deadline_from_months, months_until

st.set_page_config(page_title="Savings Goal Planner", page_icon="🎯", layout="centered")
st.title("🎯 Savings Goal Planner")
st.caption("A conversational assistant to turn a savings target into a practical monthly plan.")

DEFAULT = {"target": None, "current": None, "deadline": None, "months": None}
if "slots" not in st.session_state:
    st.session_state.slots = DEFAULT.copy()
if "messages" not in st.session_state:
    st.session_state.messages = [{"role":"assistant","content":"Welcome! I can help you plan a savings goal. What is your target amount? (For example, ₹1,00,000)"}]

def reply(text):
    s = st.session_state.slots
    low = text.lower()
    amount = parse_amount(text)

    # Corrections are interpreted using explicit field words.
    if any(k in low for k in ["target", "goal", "want to save", "save ₹", "save rs"]):
        if amount is not None:
            s["target"] = amount
    elif any(k in low for k in ["already saved", "current savings", "saved so far", "i have saved"]):
        if amount is not None:
            s["current"] = amount
    elif any(k in low for k in ["change", "revise", "make it", "deadline", "months", "month"]):
        months = parse_months(text)
        if months is not None:
            s["months"] = months
            s["deadline"] = deadline_from_months(months)
        elif amount is not None and s["target"] is None:
            s["target"] = amount
    else:
        # Fill the next missing slot in a predictable order.
        if s["target"] is None and amount is not None:
            s["target"] = amount
        elif s["current"] is None and amount is not None:
            s["current"] = amount
        elif s["months"] is None:
            months = parse_months(text)
            if months is not None:
                s["months"] = months
                s["deadline"] = deadline_from_months(months)

    # Handle a natural-language deadline such as "in 8 months".
    months = parse_months(text)
    if months is not None and ("in " in low or "month" in low):
        s["months"] = months
        s["deadline"] = deadline_from_months(months)

    # Validation and clarification.
    if s["target"] is not None and s["target"] <= 0:
        s["target"] = None
        return "The target must be greater than zero. Please enter a valid target amount."
    if s["current"] is not None and s["current"] < 0:
        s["current"] = None
        return "Current savings cannot be negative. Please enter zero or a positive amount."
    if s["target"] is not None and s["current"] is not None and s["current"] > s["target"]:
        return f"You have entered current savings (₹{s['current']:,.2f}) greater than your target (₹{s['target']:,.2f}). Should I update the target or correct your current savings?"

    missing = [k for k in ["target","current","months"] if s[k] is None]
    if "target" in missing:
        return "What is your savings target amount?"
    if "current" in missing:
        return "How much have you already saved? Enter 0 if you are starting from scratch."
    if "months" in missing:
        return "By when do you want to reach the goal? You can say, for example, 'in 8 months'."

    monthly = calculate_monthly_contribution(s["target"], s["current"], s["months"])
    remaining = max(0, s["target"] - s["current"])
    pct = progress_percent(s["target"], s["current"])
    return (f"Here is your updated plan:\n\n"
            f"- **Target:** ₹{s['target']:,.2f}\n"
            f"- **Already saved:** ₹{s['current']:,.2f}\n"
            f"- **Remaining:** ₹{remaining:,.2f}\n"
            f"- **Time available:** {s['months']} months\n"
            f"- **Required monthly contribution:** **₹{monthly:,.2f}**\n"
            f"- **Current progress:** {pct}%\n\n"
            f"I’ll recalculate this plan whenever you change the target, current savings, or deadline. "
            f"This estimate assumes equal monthly contributions and no interest or investment returns.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Tell me your target, savings, deadline, or a correction…")
if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    answer = reply(prompt)
    st.session_state.messages.append({"role":"assistant","content":answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

with st.sidebar:
    st.subheader("Plan snapshot")
    s = st.session_state.slots
    st.metric("Target", f"₹{s['target']:,.0f}" if s["target"] is not None else "Not set")
    st.metric("Current savings", f"₹{s['current']:,.0f}" if s["current"] is not None else "Not set")
    st.metric("Deadline", f"{s['months']} months" if s["months"] is not None else "Not set")
    if all(s[k] is not None for k in ["target","current","months"]) and s["target"] >= s["current"] and s["months"] > 0:
        st.metric("Monthly contribution", f"₹{calculate_monthly_contribution(s['target'],s['current'],s['months']):,.2f}")
    if st.button("Start a new plan"):
        st.session_state.slots = DEFAULT.copy()
        st.session_state.messages = [{"role":"assistant","content":"Let's start again. What is your target amount?"}]
        st.rerun()
