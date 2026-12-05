
import streamlit as st
import plotly.graph_objects as go

from core import (
    calculate_monthly_contribution,
    progress_percent,
    format_currency,
    process_message
)


# ---------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="Savings Goal Planner",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------------------------------
# CUSTOM CSS
# ---------------------------------------

st.markdown("""
<style>

.block-container {
    padding-top: 1rem;
    padding-bottom: 1rem;
}

.dashboard-header {
    position: sticky;
    top: 0;
    background: #F5F8F6;
    z-index: 100;
    padding: 10px 0;
}

.chat-section {
    border: 1px solid #E5ECE8;
    border-radius: 12px;
    padding: 12px;
    background: white;
}

[data-testid="stChatInput"] {
    position: fixed;
    bottom: 35px;
    left: 280px;
    right: 30px;
    z-index: 999;
    background: white;
}

.footer {
    padding-top: 80px;
    text-align: center;
    color: #71827B;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------
# SESSION STATE INITIALIZATION
# ---------------------------------------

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


# ---------------------------------------
# CALCULATE CURRENT PLAN
# ---------------------------------------

monthly_savings = calculate_monthly_contribution(
    st.session_state.target,
    st.session_state.current,
    st.session_state.months
)

remaining = max(
    st.session_state.target - st.session_state.current,
    0
)

progress = progress_percent(
    st.session_state.target,
    st.session_state.current
)


# ---------------------------------------
# MAIN DASHBOARD
# ---------------------------------------

st.markdown(
    '<div class="main-title">💰 Savings Goal Planner</div>',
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


# ---------------------------------------
# KEY METRICS
# ---------------------------------------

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


# ---------------------------------------
# PROGRESS TRACKER
# ---------------------------------------

st.subheader("🎯 Your Savings Progress")

fig = go.Figure()

fig.add_trace(go.Bar(
    y=["Savings Goal"],
    x=[st.session_state.current],
    name="Saved",
    orientation="h",
    marker_color="#16845B",
    text=[f"₹{st.session_state.current:,.0f}"],
    textposition="inside"
))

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
    xaxis=dict(range=[0, max(st.session_state.target, 1)]),
    height=220,
    showlegend=True,
    legend=dict(orientation="h", y=-0.4),
    margin=dict(l=20, r=20, t=60, b=60)
)

st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------
# SAVINGS PLAN DETAILS
# ---------------------------------------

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


# ---------------------------------------
# CHAT INTERFACE
# ---------------------------------------

st.divider()

st.subheader("💬 Chat with Your Savings Assistant")

# Scrollable chat history
with st.container(height=350, border=True):

    for msg in st.session_state.messages:

        with st.chat_message(msg["role"]):
            st.write(msg["content"])


# Chat input
user_input = st.chat_input(
    "Example: Change my target to ₹150000"
)

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    response, new_target, new_current, new_months = process_message(
        user_input,
        st.session_state.target,
        st.session_state.current,
        st.session_state.months
    )

    # Update session state
    st.session_state.target = new_target
    st.session_state.current = new_current
    st.session_state.months = new_months

    # Recalculate plan
    monthly_savings = calculate_monthly_contribution(
        new_target,
        new_current,
        new_months
    )

    remaining = max(new_target - new_current, 0)

    # Add updated plan to chatbot response
    response += (
        "\n\n### Your Updated Savings Plan"
        f"\n- **Target:** {format_currency(new_target)}"
        f"\n- **Current Savings:** {format_currency(new_current)}"
        f"\n- **Remaining:** {format_currency(remaining)}"
        f"\n- **Monthly Contribution:** {format_currency(monthly_savings)}"
        f"\n- **Timeline:** {new_months} months"
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()


# ---------------------------------------
# FOOTER
# ---------------------------------------

st.markdown("""
<div class="footer">

    <div style="font-size:16px; margin-bottom:10px;">
        <span style="color:#2563EB; font-weight:bold;">
            💰 Savings Goal Planner
        </span>
        | Plan smarter. Save better.
    </div>

    <div style="margin-bottom:10px;">
        📊 Analytics &nbsp; | &nbsp;
        💡 Savings Tips &nbsp; | &nbsp;
    </div>

   <div style="font-size:11px;">
        🔒 Your savings journey, made simple.
    </div>

</div>
""", unsafe_allow_html=True)
