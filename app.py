import streamlit as st
from datetime import date
import re
from core import calculate_monthly_contribution, progress_percent, parse_amount, parse_months, deadline_from_months, months_until
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Savings Goal Planner",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS
st.markdown("""
<style>

/* Main application */
.block-container {
    padding-top: 1rem;
    padding-bottom: 1rem;
}

/* Fixed dashboard header */
.dashboard-header {
    position: sticky;
    top: 0;
    background: #F5F8F6;
    z-index: 100;
    padding: 10px 0;
}

/* Chat area */
.chat-section {
    border: 1px solid #E5ECE8;
    border-radius: 12px;
    padding: 12px;
    background: white;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------

DEFAULTS = {
   "target": 100000.0,
   "current": 20000.0,
   "months": 8,
    "messages": [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 I am your Savings Goal Planner. "
                "Tell me your savings target, current savings, "
                "or the number of months you have to reach your goal."
            )
        }
    ]
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --------------------------------------------------
# CORE CALCULATION FUNCTIONS
# --------------------------------------------------

def calculate_monthly_savings(target, current, months):
    """Calculate the required monthly savings contribution."""

    remaining = max(target - current, 0)

    if months <= 0:
        return 0

    return remaining / months


def calculate_progress(target, current):
    """Calculate savings progress as a percentage."""

    if target <= 0:
        return 0

    return min((current / target) * 100, 100)


def format_currency(amount):
    """Format an amount in Indian Rupees."""

    return f"₹{amount:,.2f}"


def get_plan_status(target, current):
    if current >= target:
        return "Goal achieved! 🎉"

    return "Savings in progress"


# --------------------------------------------------
# INPUT PARSING
# --------------------------------------------------

def extract_amount(text):
    """Extract the first numeric amount from a message."""

    match = re.search(
        r"(?:₹|rs\.?|inr)?\s*([\d,]+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )

    if match:
        return float(match.group(1).replace(",", ""))

    return None


def process_message(message):
    """
    Interpret simple conversational commands and
    update the savings plan.
    """

    text = message.lower().strip()
    amount = extract_amount(message)

    if any(word in text for word in ["target", "goal"]):
        if amount is not None and amount > 0:
            st.session_state.target = amount
            return (
                f"Your savings target has been updated to "
                f"{format_currency(amount)}."
            )

        return "Please provide a valid positive target amount."

    elif any(word in text for word in [
        "current", "saved", "saving", "balance"
    ]):
        if amount is not None and amount >= 0:
            st.session_state.current = amount
            return (
                f"Your current savings have been updated to "
                f"{format_currency(amount)}."
            )

        return "Please provide a valid current savings amount."

    elif any(word in text for word in [
        "month", "months", "deadline", "time"
    ]):
        if amount is not None and amount > 0:
            if not amount.is_integer():
                return "Please enter the time period as a whole number of months."

            st.session_state.months = int(amount)
            return (
                f"Your savings timeline has been updated to "
                f"{int(amount)} months."
            )

        return "Please specify a valid number of months."

    elif any(word in text for word in [
        "calculate", "plan", "monthly", "contribution"
    ]):
        return "Here is your updated savings plan."

    elif any(word in text for word in [
        "help", "options"
    ]):
        return (
            "You can update your plan by sending messages such as:\n\n"
            "- Target 150000\n"
            "- Current savings 30000\n"
            "- Months 10\n"
            "- Calculate my monthly contribution"
        )

    else:
        return (
            "I can help update your savings target, current savings, "
            "or timeline. Type 'help' to see example commands."
        )


# --------------------------------------------------
# CALCULATE CURRENT PLAN
# --------------------------------------------------

monthly_savings = calculate_monthly_savings(
    st.session_state.target,
    st.session_state.current,
    st.session_state.months
)

remaining = max(
    st.session_state.target - st.session_state.current,
    0
)

progress = calculate_progress(
    st.session_state.target,
    st.session_state.current
)

# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

st.markdown(
    '<div class="main-title">'
    '💰 Savings Goal Planner'
    '</div>',
    unsafe_allow_html=True
)
st.header("💰 Savings Goal Planner")
st.markdown(
    '<div class="subtitle">'
    'Plan your savings, track your progress, and achieve your goals.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

# --------------------------------------------------
# KEY METRICS
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Monthly Savings Required",
        format_currency(monthly_savings)
    )

with col2:
    st.metric(
        "Remaining Savings",
        format_currency(remaining)
    )

with col3:
    st.metric(
        "Target Amount",
        format_currency(st.session_state.target)
    )

with col4:
    st.metric(
        "Goal Progress",
        f"{progress:.1f}%"
    )

# --------------------------------------------------
# PROGRESS TRACKER
# --------------------------------------------------

st.subheader("🎯 Your Savings Progress")

fig = go.Figure()

# Saved amount
fig.add_trace(go.Bar(
    y=["Savings Goal"],
    x=[st.session_state.current],
    name="Saved",
    orientation="h",
    marker_color="#16845B",
    text=[f"₹{st.session_state.current:,.0f}"],
    textposition="inside"
))

# Remaining amount
fig.add_trace(go.Bar(
    y=["Savings Goal"],
    x=[remaining],
    name="Remaining",
    orientation="h",
    marker_color="#E6EDE8",
    text=[f"₹{remaining:,.0f}"],
    textposition="inside"
))

fig.update_layout(
    barmode="stack",
    title=f"Savings Progress - {progress:.1f}% Completed",
    xaxis_title="Amount (₹)",
    yaxis_title="",
    xaxis=dict(range=[0, st.session_state.target]),
    height=220,
    showlegend=True,
    legend=dict(orientation="h", y=-0.4),
    margin=dict(l=20, r=20, t=60, b=60)
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# SAVINGS PLAN DETAILS
# --------------------------------------------------

st.subheader("📅 Your Monthly Savings Plan")

if remaining == 0:
    st.success(
        "Congratulations! You have already achieved your savings goal."
    )
else:
    st.write(
        f"To reach your goal in **{st.session_state.months} months**, "
        f"you need to save approximately "
        f"**{format_currency(monthly_savings)} per month**."
    )

    st.caption(
        "This estimate assumes equal monthly contributions and does "
        "not include interest or investment returns."
    )

# --------------------------------------------------
# CONVERSATIONAL CHAT INTERFACE
# --------------------------------------------------

st.divider()

st.subheader("💬 Chat with Your Savings Assistant")

# Only chat history scrolls
with st.container(height=350, border=True):
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Welcome! How can I help you?"}
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])


# Chat input remains outside the scrolling history
if prompt := st.chat_input("Ask your savings assistant..."):
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    # Replace this with your AI response logic
    response = "Let's review your savings goals and monthly targets."

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )

    st.rerun()
# Display conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Receive new user message
user_input = st.chat_input(
    "Example: Change my target to ₹150000"
)

if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Process user message
    response = process_message(user_input)

    # Recalculate the plan after processing
    monthly_savings = calculate_monthly_savings(
        st.session_state.target,
        st.session_state.current,
        st.session_state.months
    )

    remaining = max(
        st.session_state.target - st.session_state.current,
        0
    )

    # Add updated calculation to response
    response += (
        "\n\n### Your Updated Savings Plan"
        f"\n- **Target:** {format_currency(st.session_state.target)}"
        f"\n- **Current Savings:** {format_currency(st.session_state.current)}"
        f"\n- **Remaining:** {format_currency(remaining)}"
        f"\n- **Monthly Contribution:** {format_currency(monthly_savings)}"
        f"\n- **Timeline:** {st.session_state.months} months"
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Educational planning tool only. It does not provide "
    "investment recommendations or guarantee financial outcomes."
)
