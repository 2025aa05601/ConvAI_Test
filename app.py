
import streamlit as st
import plotly.graph_objects as go

from core import (
    calculate_monthly_contribution,
    progress_percent,
    format_currency,
    process_message,
    get_plan_status
)


# =======================================
# PAGE CONFIGURATION
# =======================================

st.set_page_config(
    page_title="SaveWise - Savings Planner",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =======================================
# CUSTOM CSS
# =======================================

st.markdown("""
<style>

/* Main page */
.stMainBlockContainer {
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
    max-width: 100%;
}

/* Dashboard header */
.st-key-dashboard_header {
    position: sticky;
    top: 0;
    z-index: 999;
    background: #F5F8F6;
    padding: 10px 5px;
    border-bottom: 1px solid #E5ECE8;
}

/* Dashboard metrics */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E5ECE8;
    padding: 10px;
    border-radius: 10px;
}

/* Right chat panel */
.st-key-chat_panel {
    position: sticky;
    top: 10px;
    align-self: flex-start;
    background: #F8FAF9;
    border: 1px solid #E5ECE8;
    border-radius: 14px;
    padding: 12px;
}

/* Chat history */
.st-key-chat_history {
    border-radius: 10px;
}

/* Chat input form */
.st-key-chat_panel [data-testid="stForm"] {
    background: white;
    border-radius: 10px;
    border: 1px solid #E5ECE8;
    padding: 8px;
}

/* Footer */
.footer {
    padding: 20px 10px;
    text-align: center;
    color: #71827B;
    border-top: 1px solid #E5ECE8;
}

/* Responsive spacing */
@media (max-width: 768px) {
    .st-key-dashboard_header {
        position: relative;
    }

    .st-key-chat_panel {
        position: relative;
    }
}

</style>
""", unsafe_allow_html=True)


# =======================================
# SESSION STATE
# =======================================

DEFAULTS = {
    "target": 100000.0,
    "current": 20000.0,
    "months": 8,
    "messages": [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 Welcome to SaveWise. "
                "I can help you manage your savings target, "
                "current savings and timeline. "
                "Type 'help' to see what I can do."
            )
        }
    ]
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =======================================
# CURRENT SAVINGS CALCULATIONS
# =======================================

target = st.session_state.target
current = st.session_state.current
months = st.session_state.months

monthly_savings = calculate_monthly_contribution(
    target, current, months
)

remaining = max(target - current, 0)

progress = progress_percent(target, current)

status = get_plan_status(target, current)


# =======================================
# STICKY DASHBOARD HEADER
# =======================================

with st.container(key="dashboard_header"):

    st.title("💰 Savings Goal Planner")

    st.caption(
        "Plan your savings, track your progress, "
        "and achieve your financial goals."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Monthly Savings",
            format_currency(monthly_savings)
        )

    with col2:
        st.metric(
            "Remaining",
            format_currency(remaining)
        )

    with col3:
        st.metric(
            "Target Amount",
            format_currency(target)
        )

    with col4:
        st.metric(
            "Goal Progress",
            f"{progress:.1f}%"
        )


# =======================================
# MAIN DASHBOARD + RIGHT CHAT PANEL
# =======================================

dashboard_col, chat_col = st.columns(
    [2.1, 1],
    gap="medium"
)


# =======================================
# LEFT SIDE: DASHBOARD
# =======================================

with dashboard_col:

    st.subheader("🎯 Your Savings Progress")

    # Progress chart
    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=["Savings Goal"],
        x=[current],
        name="Saved",
        orientation="h",
        marker_color="#16845B",
        text=[f"₹{current:,.0f}"],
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
        title=f"{progress:.1f}% Completed",
        xaxis_title="Amount (₹)",
        yaxis_title="",
        xaxis=dict(range=[0, max(target, 1)]),
        height=230,
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.4
        ),
        margin=dict(
            l=20,
            r=20,
            t=50,
            b=55
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    # Monthly plan
    st.subheader("📅 Your Monthly Savings Plan")

    if remaining == 0:

        st.success(
            "Congratulations! You have achieved your savings goal. 🎉"
        )

    else:

        st.write(
            f"To reach your goal in **{months} months**, "
            f"you need to save approximately "
            f"**{format_currency(monthly_savings)} per month**."
        )

        st.caption(
            "This estimate assumes equal monthly contributions "
            "and excludes interest or investment returns."
        )

    # Progress bar
    st.progress(progress / 100)

    st.caption(f"Current status: {status}")


# =======================================
# RIGHT SIDE: CHAT PANEL
# =======================================

with chat_col:

    with st.container(key="chat_panel"):

        st.subheader("💬 Savings Assistant")

        st.caption("Your personal savings planning assistant")

        # Scrollable chat history
        with st.container(
            height=420,
            key="chat_history",
            border=True
        ):

            for msg in st.session_state.messages:

                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # Message input form
        with st.form(
            "chat_form",
            clear_on_submit=True
        ):

            user_input = st.text_input(
                "Your message",
                placeholder="Example: Target 150000",
                label_visibility="collapsed"
            )

            send_button = st.form_submit_button(
                "Send ➤",
                use_container_width=True
            )

        # Process message
        if send_button and user_input.strip():

            # Store user message
            st.session_state.messages.append({
                "role": "user",
                "content": user_input
            })

            # Process chatbot response
            response, new_target, new_current, new_months = (
                process_message(
                    user_input,
                    st.session_state.target,
                    st.session_state.current,
                    st.session_state.months
                )
            )

            # Update session state
            st.session_state.target = new_target
            st.session_state.current = new_current
            st.session_state.months = new_months

            # Recalculate savings plan
            updated_monthly = calculate_monthly_contribution(
                new_target,
                new_current,
                new_months
            )

            updated_remaining = max(
                new_target - new_current,
                0
            )

            # Add updated plan to chatbot response
            response += (
                "\n\n### Updated Savings Plan"
                f"\n- **Target:** {format_currency(new_target)}"
                f"\n- **Current Savings:** {format_currency(new_current)}"
                f"\n- **Remaining:** {format_currency(updated_remaining)}"
                f"\n- **Monthly Contribution:** "
                f"{format_currency(updated_monthly)}"
                f"\n- **Timeline:** {new_months} months"
            )

            # Store assistant response
            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            # Refresh dashboard and chat
            st.rerun()


# =======================================
# DISCLAIMER
# =======================================

st.divider()

st.warning(
    "SaveWise is an educational savings planning tool. "
    "It does not provide professional financial or investment advice "
    "or guarantee financial outcomes.",
    icon="⚠️"
)


# =======================================
# FOOTER
# =======================================

st.html("""
<div class="footer">

    <div style="font-size:16px; margin-bottom:10px;">
        <b style="color:#2563EB;">💰 SaveWise</b>
        | Plan smarter. Save better.
    </div>

    <div style="margin-bottom:10px;">
        📊 Analytics &nbsp; | &nbsp;
        💡 Savings Tips
    </div>

    <div style="font-size:12px;">
        🔒 Your savings journey, made simple.
    </div>

    <div style="font-size:11px; margin-top:8px;">
        © 2026 SaveWise. All rights reserved.
    </div>

</div>
""")
