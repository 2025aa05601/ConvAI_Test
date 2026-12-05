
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
    page_title="Savings Goal Planner",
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

if "goals" not in st.session_state:
    st.session_state.goals = []

if "next_goal_id" not in st.session_state:
    st.session_state.next_goal_id = 1

if "active_goal_id" not in st.session_state:
    st.session_state.active_goal_id = None

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 Welcome to Savings Goal Planner. "
                "I can help you manage your savings target, "
                "current savings and timeline. "
            )
        }
    ]

# =======================================
# ADD NEW SAVINGS GOAL
# =======================================

st.subheader("➕ Add a New Savings Goal")

with st.expander("Create a new goal", expanded=True):

    with st.form("add_goal_form", clear_on_submit=True):

        goal_name = st.text_input(
            "Goal Name",
            placeholder="Enter your goal name"
        )

        target_amount = st.number_input(
            "Target Amount (₹)",
            min_value=0,
            value=None,
            placeholder="Enter target amount"
        )

        current_amount = st.number_input(
            "Current Savings (₹)",
            min_value=0,
            value=None,
            placeholder="Enter current savings"
        )

        months = st.number_input(
            "Deadline (months)",
            min_value=1,
            value=None,
            placeholder="Enter number of months"
        )

        submitted = st.form_submit_button(
            "Add Savings Goal",
            use_container_width=True
        )

        if submitted:

            if not goal_name.strip():
                st.error("Please enter a goal name.")

            elif target_amount is None or target_amount <= 0:
                st.error("Please enter a valid target amount.")

            elif current_amount is None:
                st.error("Please enter your current savings.")

            elif current_amount > target_amount:
                st.error("Current savings cannot exceed target.")

            elif months is None:
                st.error("Please enter your savings timeline.")

            else:

                new_goal = {
                    "id": st.session_state.next_goal_id,
                    "name": goal_name.strip(),
                    "target": target_amount,
                    "current": current_amount,
                    "months": months
                }

                st.session_state.goals.append(new_goal)

                st.session_state.active_goal_id = new_goal["id"]

                st.session_state.next_goal_id += 1

                st.success("Savings goal added successfully!")

                st.rerun()

# =======================================
# CURRENT SAVINGS CALCULATIONS
# =======================================

if st.session_state.goals:

    total_target = sum(
        goal["target"] for goal in st.session_state.goals
    )

    total_current = sum(
        goal["current"] for goal in st.session_state.goals
    )

    total_remaining = max(
        total_target - total_current,
        0
    )

    total_monthly = sum(
        calculate_monthly_contribution(
            goal["target"],
            goal["current"],
            goal["months"]
        )
        for goal in st.session_state.goals
    )

else:

    total_target = None
    total_current = None
    total_remaining = None
    total_monthly = None

# =======================================
# STICKY DASHBOARD HEADER
# =======================================

with st.container(key="dashboard_header"):

    st.title("💰 Savings Goal Planner")

    st.caption(
        "Plan your savings, track your progress, "
        "and achieve your financial goals."
    )

    if st.session_state.goals:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Target", format_currency(total_target))
        col2.metric("Total Saved", format_currency(total_current))
        col3.metric("Remaining Amount", format_currency(total_remaining))
        col4.metric("Monthly Savings Needed", format_currency(total_monthly))

    else:
        st.info("Create your first savings goal to view your dashboard.")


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

    if st.session_state.goals:

        # Get selected goal

        selected_goal = next(
            (
                goal for goal in st.session_state.goals
                if goal["id"] == st.session_state.active_goal_id
            ),
            st.session_state.goals[0]
        )

        target = selected_goal["target"]
        current = selected_goal["current"]
        months = selected_goal["months"]

        remaining = max(target - current, 0)

        progress = progress_percent(target, current)

        monthly_savings = calculate_monthly_contribution(
            target,
            current,
            months
        )

        status = get_plan_status(target, current)

        # Progress chart

        fig = go.Figure()

        fig.add_trace(go.Bar(
            y=["Savings Goal"],
            x=[current],
            name="Saved",
            orientation="h",
            marker_color="#16845B"
        ))

        fig.add_trace(go.Bar(
            y=["Savings Goal"],
            x=[remaining],
            name="Remaining",
            orientation="h",
            marker_color="#E6EDE8"
        ))

        fig.update_layout(
            barmode="stack",
            title=f"{progress:.1f}% Completed",
            xaxis_title="Amount (₹)",
            yaxis_title="",
            xaxis=dict(range=[0, max(target, 1)]),
            height=230,
            showlegend=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        # Monthly savings plan

        st.subheader("📅 Your Monthly Savings Plan")

        if remaining == 0:

            st.success("Congratulations! Goal achieved! 🎉")

        else:

            st.write(
                f"To reach **{selected_goal['name']}** "
                f"in **{months} months**, you need to save "
                f"approximately **{format_currency(monthly_savings)} "
                f"per month**."
            )

        st.caption(f"Current status: {status}")

    else:

        st.info(
            "Your savings progress chart will appear "
            "after you create your first savings goal."
        )

        st.subheader("📅 Your Monthly Savings Plan")

        st.info(
            "Create a savings goal to calculate your monthly savings plan."
        )
# =======================================
# RIGHT SIDE: CHAT PANEL
# =======================================

with chat_col:

    with st.container(key="chat_panel"):

        st.subheader("💬 Savings Assistant")

        st.caption("Your personal savings planning assistant")

        # Check whether goals exist

        if st.session_state.goals:

            # Select a goal

            goal_options = {
                goal["id"]: goal["name"]
                for goal in st.session_state.goals
            }

            if st.session_state.active_goal_id not in goal_options:

                st.session_state.active_goal_id = (
                    next(iter(goal_options))
                )

            selected_goal_id = st.selectbox(
                "Choose a goal",
                options=list(goal_options.keys()),
                format_func=lambda x: goal_options[x],
                key="active_goal_selector"
            )

            st.session_state.active_goal_id = selected_goal_id

            selected_goal = next(
                goal for goal in st.session_state.goals
                if goal["id"] == selected_goal_id
            )

            # Scrollable chat history

            with st.container(
                height=420,
                key="chat_history",
                border=True
            ):

                for msg in st.session_state.messages:

                    with st.chat_message(msg["role"]):
                        st.markdown(msg["content"])

            # Chat input

            with st.form("chat_form", clear_on_submit=True):

                user_input = st.text_input(
                    "Your message",
                    placeholder="Example: Target 150000",
                    label_visibility="collapsed"
                )

                send_button = st.form_submit_button(
                    "Send ➤",
                    use_container_width=True
                )

            # Process chatbot message

            if send_button and user_input.strip():

                st.session_state.messages.append({
                    "role": "user",
                    "content": user_input
                })

                # Pass selected goal values to core.py

                response, new_target, new_current, new_months = (
                    process_message(
                        user_input,
                        selected_goal["target"],
                        selected_goal["current"],
                        selected_goal["months"]
                    )
                )

                # Update selected goal only

                selected_goal["target"] = new_target
                selected_goal["current"] = new_current
                selected_goal["months"] = new_months

                # Calculate updated values

                updated_remaining = max(
                    new_target - new_current,
                    0
                )

                updated_monthly = calculate_monthly_contribution(
                    new_target,
                    new_current,
                    new_months
                )

                # Updated chatbot response

                response += (
                    f"\n\n### Updated Goal: {selected_goal['name']}"
                    f"\n- **Target:** {format_currency(new_target)}"
                    f"\n- **Current Savings:** {format_currency(new_current)}"
                    f"\n- **Remaining:** {format_currency(updated_remaining)}"
                    f"\n- **Monthly Contribution:** "
                    f"{format_currency(updated_monthly)}"
                    f"\n- **Timeline:** {new_months} months"
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response
                })

                st.rerun()

        else:

            st.info(
                "Create your first savings goal to start "
                "using the Savings Assistant."
            )

            with st.container(
                height=350,
                key="chat_history",
                border=True
            ):

                for msg in st.session_state.messages:

                    with st.chat_message(msg["role"]):
                        st.markdown(msg["content"])

# =======================================
# FOOTER
# =======================================
st.html("""
<div class="footer">

    <div style="font-size:16px; margin-bottom:10px;">
        <b style="color:#2563EB;">💰 Savings Goal Planner </b>
        | Plan smarter. Save better.
    </div>

    <div style="margin-bottom:10px;">
        📊 Analytics &nbsp; | &nbsp;
        💡 Savings Tips
    </div>  

</div>
""")
