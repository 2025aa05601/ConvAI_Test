
import streamlit as st
import plotly.graph_objects as go

from core import (
    calculate_monthly_contribution,
    progress_percent,
    format_currency,
)


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SaveWise - Savings Goal Planner",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.stMainBlockContainer {
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
    max-width: 100%;
}

/* Sticky dashboard header */
.st-key-dashboard_header {
    position: sticky;
    top: 0;
    z-index: 9999;
    background-color: #F5F8F6;
    padding: 10px 5px;
    border-bottom: 1px solid #DDE5E0;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E2EAE5;
    padding: 12px;
    border-radius: 12px;
}

/* Sticky chat panel */
.st-key-chat_panel {
    position: sticky;
    top: 10px;
    background-color: #F8FAF9;
    border: 1px solid #DDE5E0;
    border-radius: 14px;
    padding: 15px;
}

/* Chat history */
.st-key-chat_history {
    border: 1px solid #E2EAE5;
    border-radius: 10px;
    padding: 10px;
    background-color: white;
}

/* Chat input form */
.st-key-chat_panel [data-testid="stForm"] {
    border: none;
    padding: 0;
}

/* Goal cards */
.goal-card {
    background-color: white;
    border: 1px solid #E2EAE5;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 12px;
}

/* Footer */
.footer {
    position: sticky;
    bottom: 0;
    z-index: 999;
    background-color: #F5F8F6;
    border-top: 1px solid #DDE5E0;
    text-align: center;
    padding: 10px;
    color: #64746B;
    font-size: 12px;
}

/* Mobile layout */
@media (max-width: 768px) {
    .st-key-dashboard_header,
    .st-key-chat_panel {
        position: relative;
        top: auto;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. SESSION STATE INITIALIZATION
# =========================================================

if "goals" not in st.session_state:
    st.session_state.goals = []

if "next_goal_id" not in st.session_state:
    st.session_state.next_goal_id = 1

if "active_goal_id" not in st.session_state:
    st.session_state.active_goal_id = None

if "chat_step" not in st.session_state:
    st.session_state.chat_step = (
        "goal_name" if not st.session_state.goals else "start"
    )

if "pending_goal_name" not in st.session_state:
    st.session_state.pending_goal_name = ""

if "selected_goal_id" not in st.session_state:
    st.session_state.selected_goal_id = None

if "update_field" not in st.session_state:
    st.session_state.update_field = None

if "messages" not in st.session_state:
    initial_message = (
        "Goal Name"
        if not st.session_state.goals
        else "Which goal would you like to update?"
    )

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": initial_message
        }
    ]

if "chat_input_version" not in st.session_state:
    st.session_state.chat_input_version = 0


# =========================================================
# 4. HELPER FUNCTIONS
# =========================================================

def get_goal_by_id(goal_id):
    """Find a goal using its unique ID."""

    return next(
        (
            goal for goal in st.session_state.goals
            if goal["id"] == goal_id
        ),
        None
    )


def get_goal_status(goal):
    """Return the current status of a savings goal."""

    if goal["current"] >= goal["target"]:
        return "Completed"

    elif goal["current"] > 0:
        return "In Progress"

    return "Not Started"


def get_goal_monthly_contribution(goal):
    """Calculate monthly contribution for an individual goal."""

    return calculate_monthly_contribution(
        goal["target"],
        goal["current"],
        goal["months"]
    )


def parse_amount(message):
    """Convert user-entered currency into a number."""

    cleaned = (
        message.replace(",", "")
        .replace("₹", "")
        .strip()
    )

    return float(cleaned)


def show_goal_summary(goal):
    """Create a summary of an individual goal."""

    monthly = get_goal_monthly_contribution(goal)

    progress = progress_percent(
        goal["target"],
        goal["current"]
    )

    return (
        f"**Goal:** {goal['name']}\n\n"
        f"**Target Amount:** {format_currency(goal['target'])}\n\n"
        f"**Savings Amount:** {format_currency(goal['current'])}\n\n"
        f"**Duration:** {goal['months']} months\n\n"
        f"**Monthly Contribution:** {format_currency(monthly)}\n\n"
        f"**Progress:** {progress:.1f}%\n\n"
        f"**Status:** {get_goal_status(goal)}"
    )


# =========================================================
# 5. CHATBOT MESSAGE PROCESSING
# =========================================================

def handle_chat_message(user_input):

    message = user_input.strip()
    normalized = message.lower()

    if not message:
        return

    step = st.session_state.chat_step
    goals = st.session_state.goals

    response = ""

    # -----------------------------------------------------
    # STEP 1: START CONVERSATION
    # -----------------------------------------------------

    if step == "start":

        if not goals:
            st.session_state.chat_step = "goal_name"
            response = "Goal Name"

        else:

            goal_list = "\n".join(
                f"{index + 1}. {goal['name']}"
                for index, goal in enumerate(goals)
            )

            st.session_state.chat_step = "select_goal"

            response = (
                "Which goal would you like to update?\n\n"
                f"{goal_list}\n\n"
                "You can also type **New Goal** to create another goal."
            )

    # -----------------------------------------------------
    # STEP 2: NEW GOAL NAME
    # -----------------------------------------------------

    elif step == "goal_name":

        if not message:
            response = "Goal Name"

        else:
            st.session_state.pending_goal_name = message
            st.session_state.chat_step = "new_target"

            response = "Target Amount"

    # -----------------------------------------------------
    # STEP 3: NEW GOAL TARGET AMOUNT
    # -----------------------------------------------------

    elif step == "new_target":

        try:

            target = parse_amount(message)

            if target <= 0:

                response = (
                    "Please enter a target amount greater than zero."
                )

            else:

                new_goal = {
                    "id": st.session_state.next_goal_id,
                    "name": st.session_state.pending_goal_name,
                    "target": target,
                    "current": 0.0,
                    "months": 12
                }

                st.session_state.goals.append(new_goal)

                st.session_state.active_goal_id = new_goal["id"]

                st.session_state.next_goal_id += 1

                st.session_state.pending_goal_name = ""

                st.session_state.chat_step = "start"

                response = (
                    "🎉 **Your savings goal has been created!**\n\n"
                    + show_goal_summary(new_goal)
                )

        except ValueError:

            response = (
                "Please enter a valid target amount, "
                "for example ₹60000."
            )

    # -----------------------------------------------------
    # STEP 4: SELECT EXISTING GOAL OR CREATE NEW GOAL
    # -----------------------------------------------------

    elif step == "select_goal":

        if normalized in [
            "new",
            "new goal",
            "create new goal",
            "add goal"
        ]:

            st.session_state.chat_step = "goal_name"
            response = "Goal Name"

        else:

            selected = None

            # Select by number
            if message.isdigit():

                index = int(message) - 1

                if 0 <= index < len(goals):
                    selected = goals[index]

            # Select by exact goal name
            else:

                selected = next(
                    (
                        goal for goal in goals
                        if goal["name"].lower() == normalized
                    ),
                    None
                )

            if selected:

                st.session_state.selected_goal_id = selected["id"]

                st.session_state.active_goal_id = selected["id"]

                st.session_state.chat_step = "select_field"

                response = (
                    f"You selected **{selected['name']}**.\n\n"
                    "What would you like to update?\n\n"
                    "1. Target Amount\n"
                    "2. Savings Amount\n"
                    "3. Months"
                )

            else:

                response = (
                    "I couldn't find that goal. "
                    "Please enter a valid goal name or number."
                )

    # -----------------------------------------------------
    # STEP 5: SELECT FIELD TO UPDATE
    # -----------------------------------------------------

    elif step == "select_field":

        field_options = {
            "1": "target",
            "target": "target",
            "target amount": "target",

            "2": "current",
            "savings": "current",
            "savings amount": "current",

            "3": "months",
            "month": "months",
            "months": "months",
            "duration": "months"
        }

        field = field_options.get(normalized)

        if field:

            st.session_state.update_field = field

            st.session_state.chat_step = "update_value"

            prompts = {
                "target": "Target Amount",
                "current": "Savings Amount",
                "months": "Months"
            }

            response = prompts[field]

        else:

            response = (
                "Please select one of these:\n\n"
                "1. Target Amount\n"
                "2. Savings Amount\n"
                "3. Months"
            )

    # -----------------------------------------------------
    # STEP 6: UPDATE EXISTING GOAL
    # -----------------------------------------------------

    elif step == "update_value":

        goal = get_goal_by_id(
            st.session_state.selected_goal_id
        )

        if goal is None:

            st.session_state.chat_step = "start"
            st.session_state.selected_goal_id = None
            st.session_state.update_field = None

            response = "Please select a goal again."

        else:

            field = st.session_state.update_field

            try:

                value = parse_amount(message)

                update_successful = False

                # Update target amount
                if field == "target":

                    if value <= 0:

                        response = (
                            "Target amount must be greater than zero."
                        )

                    else:

                        goal["target"] = value
                        update_successful = True

                # Update savings amount
                elif field == "current":

                    if value < 0:

                        response = (
                            "Savings amount cannot be negative."
                        )

                    else:

                        goal["current"] = value
                        update_successful = True

                # Update duration
                elif field == "months":

                    if value <= 0 or not value.is_integer():

                        response = (
                            "Please enter a positive whole number "
                            "of months."
                        )

                    else:

                        goal["months"] = int(value)
                        update_successful = True

                if update_successful:

                    response = (
                        "✅ **Goal updated successfully!**\n\n"
                        + show_goal_summary(goal)
                    )

                    st.session_state.chat_step = "start"

                    st.session_state.selected_goal_id = None

                    st.session_state.update_field = None

            except ValueError:

                response = (
                    "Please enter a valid number."
                )

    # -----------------------------------------------------
    # SAVE ASSISTANT RESPONSE
    # -----------------------------------------------------

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })


# =========================================================
# 6. CALCULATE TOTAL DASHBOARD METRICS
# =========================================================

goals = st.session_state.goals

if goals:

    total_target = sum(
        goal["target"] for goal in goals
    )

    total_current = sum(
        goal["current"] for goal in goals
    )

    total_remaining = max(
        total_target - total_current,
        0
    )

    # Sum individual goal contributions
    total_monthly = sum(
        get_goal_monthly_contribution(goal)
        for goal in goals
    )

else:

    total_target = 0
    total_current = 0
    total_remaining = 0
    total_monthly = 0


# =========================================================
# 7. DASHBOARD HEADER
# =========================================================

with st.container(key="dashboard_header"):

    st.title("💰 SaveWise")

    st.caption(
        "Your personal savings goal planner"
    )

    if goals:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Target",
                format_currency(total_target)
            )

        with col2:
            st.metric(
                "Total Saved",
                format_currency(total_current)
            )

        with col3:
            st.metric(
                "Remaining",
                format_currency(total_remaining)
            )

        with col4:
            st.metric(
                "Monthly Contribution",
                format_currency(total_monthly)
            )

    else:

        st.info(
            "Start by creating your first savings goal "
            "through the SaveWise chat assistant."
        )


# =========================================================
# 8. MAIN DASHBOARD AND CHAT LAYOUT
# =========================================================

dashboard_col, chat_col = st.columns(
    [1.6, 1],
    gap="large"
)


# =========================================================
# 9. LEFT SIDE: SAVINGS DASHBOARD
# =========================================================

with dashboard_col:

    st.subheader("📊 Savings Dashboard")

    if not goals:

        st.info(
            "No savings goals yet. "
            "Start a conversation with SaveWise to create one."
        )

    else:

        st.write(
            f"**You currently have {len(goals)} savings goal(s).**"
        )

        # Display each individual goal
        for goal in goals:

            target = goal["target"]
            current = goal["current"]
            months = goal["months"]

            remaining = max(
                target - current,
                0
            )

            monthly = get_goal_monthly_contribution(goal)

            progress = progress_percent(
                target,
                current
            )

            progress = max(
                0,
                min(progress, 100)
            )

            status = get_goal_status(goal)

            st.markdown(
                f'<div class="goal-card">',
                unsafe_allow_html=True
            )

            st.subheader(
                f"🎯 {goal['name']}"
            )

            # Status badge
            if status == "Completed":

                st.success("Completed")

            elif status == "In Progress":

                st.info("In Progress")

            else:

                st.warning("Not Started")

            # Goal metrics
            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Target Amount",
                    format_currency(target)
                )

            with col2:

                st.metric(
                    "Saved Amount",
                    format_currency(current)
                )

            with col3:

                st.metric(
                    "Monthly Contribution",
                    format_currency(monthly)
                )

            # Progress bar
            st.progress(
                progress / 100
            )

            st.caption(
                f"{progress:.1f}% completed | "
                f"{format_currency(remaining)} remaining | "
                f"{months} months"
            )

            # Individual goal chart
            chart_max = max(
                target,
                current,
                1
            )

            remaining_chart = max(
                target - current,
                0
            )

            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    name="Saved",
                    x=[current],
                    y=[goal["name"]],
                    orientation="h",
                    marker_color="#2E9D73"
                )
            )

            fig.add_trace(
                go.Bar(
                    name="Remaining",
                    x=[remaining_chart],
                    y=[goal["name"]],
                    orientation="h",
                    marker_color="#DDE8E1"
                )
            )

            fig.update_layout(
                barmode="stack",
                title=f"{progress:.1f}% Completed",
                xaxis_title="Amount (₹)",
                yaxis_title="",
                xaxis=dict(
                    range=[0, chart_max]
                ),
                height=180,
                showlegend=True,
                legend=dict(
                    orientation="h",
                    y=-0.5
                ),
                margin=dict(
                    l=10,
                    r=10,
                    t=45,
                    b=45
                ),
                plot_bgcolor="white",
                paper_bgcolor="white"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displayModeBar": False
                },
                key=f"goal_chart_{goal['id']}"
            )

            st.divider()


# =========================================================
# 10. RIGHT SIDE: CHAT ASSISTANT
# =========================================================

with chat_col:

    with st.container(key="chat_panel"):

        st.subheader("🤖 SaveWise Assistant")

        st.caption(
            "Create and manage your savings goals through conversation."
        )

        # -------------------------------------------------
        # CHAT HISTORY
        # -------------------------------------------------

        with st.container(
            height=420,
            key="chat_history"
        ):

            for chat in st.session_state.messages:

                with st.chat_message(chat["role"]):

                    st.markdown(
                        chat["content"]
                    )

        # -------------------------------------------------
        # CHAT INPUT FORM
        # -------------------------------------------------

        input_key = (
            f"chat_input_{st.session_state.chat_input_version}"
        )

        with st.form(
            key="chat_form",
            clear_on_submit=True
        ):

            user_input = st.text_input(
                "Your message",
                placeholder="Type your response here...",
                label_visibility="collapsed",
                key=input_key
            )

            submitted = st.form_submit_button(
                "Send ➤",
                use_container_width=True
            )

        # -------------------------------------------------
        # PROCESS USER MESSAGE
        # -------------------------------------------------

        if submitted and user_input.strip():

            st.session_state.messages.append({
                "role": "user",
                "content": user_input.strip()
            })

            handle_chat_message(
                user_input
            )

            # Create a fresh input widget on rerun
            st.session_state.chat_input_version += 1

            st.rerun()


# =========================================================
# 11. FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    © 2026 SaveWise | Plan your savings. Achieve your goals.
</div>
""", unsafe_allow_html=True)
