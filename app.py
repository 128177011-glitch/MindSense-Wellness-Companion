
import streamlit as st
import pandas as pd
import plotly.express as px
import time
import html
from pathlib import Path
from datetime import datetime

from mindsense_engine import predict_recording
from journal_storage import (
    initialize_database,
    save_checkin,
    get_all_checkins,
    clear_all_checkins
)

# ==================================================
# 1. CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="MindSense | Wellness Companion",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "eda.csv"

initialize_database()


# ==================================================
# 2. SESSION STATE
# ==================================================

defaults = {
    "mode": "home",
    "latest_suggestion": None,
    "welcome_shown": False,
    "custom_reminder": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# 3. VISUAL DESIGN
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Outfit:wght@400;500;600;700;800&display=swap');

:root {
    --background: #F7F8F3;
    --green: #365F43;
    --green-dark: #294D35;
    --green-soft: #E5F0E3;
    --text: #344B3B;
    --muted: #526B5B;
    --border: #D2E1D0;
}

.stApp {
    background-color: #F7F8F3;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}

/* TOP HEADER SPACING */

header[data-testid="stHeader"] {
    background: #F7F8F3 !important;
    height: 0rem !important;
    min-height: 0rem !important;
    z-index: 0 !important;
}

.stAppViewBlockContainer {
    padding-top: 3rem !important;
}

.block-container {
    max-width: 1350px;
    padding-top: 2.5rem !important;
    padding-bottom: 3rem;
}

/* GENERAL TEXT */

p, li {
    color: #344B3B !important;
    font-size: 18px !important;
    line-height: 1.85 !important;
}

.stCaption, [data-testid="stCaptionContainer"] {
    color: #526B5B !important;
    font-size: 15px !important;
}

h1, h2, h3, h4 {
    font-family: 'Outfit', sans-serif !important;
    color: #365F43 !important;
    font-weight: 750 !important;
}

h1 {
    font-size: 44px !important;
}

h2 {
    font-size: 33px !important;
}

h3 {
    font-size: 25px !important;
}

h4 {
    font-size: 21px !important;
}

/* BRAND HEADER */

.brand-name {
    color: #365F43 !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 31px !important;
    font-weight: 800 !important;
    line-height: 1.3 !important;
    padding-top: 4px;
}

.brand-subtitle {
    color: #526B5B !important;
    font-size: 15px !important;
    line-height: 1.5 !important;
}

.brand-status {
    background: #E5F1E4;
    color: #365F43 !important;
    border-radius: 30px;
    padding: 12px 16px;
    font-size: 14px !important;
    font-weight: 800;
    text-align: center;
    white-space: nowrap;
    margin-top: 8px;
}

.logo-circle {
    width: 55px;
    height: 55px;
    border-radius: 50%;
    background: #EAF2E7;
    border: 2px solid #C8DCC6;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
    line-height: 1;
}

/* NAVIGATION */

div[data-testid="stButton"] > button {
    background: #FFFFFF;
    color: #365F43 !important;
    border: 1px solid #C9DCC9;
    border-radius: 12px;
    min-height: 48px;
    font-size: 15px !important;
    font-weight: 750 !important;
}

div[data-testid="stButton"] > button:hover {
    background: #E9F2E7;
    border-color: #91B393;
    color: #294D35 !important;
}

div[data-testid="stButton"] > button[kind="primary"] {
    background: #638B6C;
    color: #FFFFFF !important;
    border: 1px solid #638B6C;
}

div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #4F7659;
    color: #FFFFFF !important;
}

/* HERO */

.hero-tag {
    color: #466F50;
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.hero-main {
    color: #365F43;
    font-family: 'Outfit', sans-serif;
    font-size: 51px;
    font-weight: 800;
    line-height: 1.25;
}

.hero-description {
    color: #344B3B;
    font-size: 21px;
    line-height: 1.85;
    max-width: 900px;
}

/* CARDS */

.section-card {
    background: #FFFFFF;
    border: 1px solid #D2E1D0;
    border-radius: 19px;
    padding: 25px;
    margin-bottom: 17px;
    box-shadow: 0 4px 16px rgba(54, 95, 67, 0.035);
}

.section-card h3 {
    color: #365F43 !important;
    font-size: 25px !important;
}

.section-card p {
    color: #344B3B !important;
    font-size: 18px !important;
}

/* NOTES */

.soft-note {
    background: #E8F1E6;
    border: 1px solid #C9DEC8;
    border-radius: 16px;
    padding: 21px;
    color: #345A3E;
    font-size: 18px;
    line-height: 1.85;
}

.lavender-note {
    background: #F0EDF7;
    border: 1px solid #DCD4EB;
    border-radius: 16px;
    padding: 21px;
    color: #51456D;
    font-size: 18px;
    line-height: 1.85;
}

.peach-note {
    background: #F9EEE5;
    border: 1px solid #EDDDCF;
    border-radius: 16px;
    padding: 21px;
    color: #70523D;
    font-size: 18px;
    line-height: 1.85;
}

/* METRICS */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCE8DA;
    border-radius: 16px;
    padding: 20px;
}

[data-testid="stMetricLabel"] {
    color: #405D48 !important;
    font-size: 16px !important;
}

[data-testid="stMetricValue"] {
    color: #365F43 !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 30px !important;
    font-weight: 800 !important;
}

/* INPUTS */

.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stSlider label,
.stSelectSlider label,
.stCheckbox label {
    color: #365F43 !important;
    font-size: 17px !important;
    font-weight: 750 !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div {
    background: #FFFFFF !important;
    border: 1px solid #BFD4BF !important;
    border-radius: 12px !important;
}

div[data-baseweb="select"] span,
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea {
    color: #294D35 !important;
    font-size: 17px !important;
}

input::placeholder,
textarea::placeholder {
    color: #718476 !important;
    opacity: 1 !important;
}

/* EXPANDERS */

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #DCE8DA;
    border-radius: 14px;
}

div[data-testid="stExpander"] summary {
    color: #365F43 !important;
    font-size: 17px !important;
    font-weight: 750 !important;
}

/* BREATHING ANIMATION */

.breathing-stage {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: linear-gradient(145deg, #F1F5ED, #F0EDF7);
    border: 1px solid #DCE7D9;
    border-radius: 24px;
    padding: 35px 15px;
    margin: 18px 0;
    min-height: 340px;
}

.breathing-orbit {
    width: 220px;
    height: 220px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(
        circle at 35% 30%,
        #DCEEDB 0%,
        #AFCFAF 48%,
        #8EAF9A 100%
    );
    box-shadow:
        0 0 0 12px rgba(142, 175, 154, 0.13),
        0 0 0 25px rgba(162, 138, 191, 0.09),
        0 12px 35px rgba(74, 112, 82, 0.16);
    animation: breathe-cycle 10s ease-in-out infinite;
}

.breathing-inner {
    width: 155px;
    height: 155px;
    border-radius: 50%;
    background: rgba(255,255,255,0.58);
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    color: #294D35;
    font-family: 'Outfit', sans-serif;
    font-size: 23px;
    font-weight: 800;
    padding: 15px;
}

.breathing-caption {
    color: #365F43;
    font-size: 17px;
    font-weight: 700;
    margin-top: 30px;
    text-align: center;
}

@keyframes breathe-cycle {
    0% {
        transform: scale(0.78);
    }

    40% {
        transform: scale(1.08);
    }

    100% {
        transform: scale(0.78);
    }
}

/* FOOTER */

.footer {
    text-align: center;
    color: #526B5B;
    font-size: 15px;
    line-height: 1.8;
    padding: 30px 0 8px;
}

/* MOBILE */

@media (max-width: 768px) {

    h1 {
        font-size: 35px !important;
    }

    h2 {
        font-size: 28px !important;
    }

    h3 {
        font-size: 23px !important;
    }

    p, li {
        font-size: 16px !important;
    }

    .hero-main {
        font-size: 35px;
    }

    .hero-description {
        font-size: 18px;
    }

    .brand-name {
        font-size: 23px !important;
    }

    .breathing-orbit {
        width: 190px;
        height: 190px;
    }

    .breathing-inner {
        width: 135px;
        height: 135px;
        font-size: 20px;
    }
}

@media (prefers-reduced-motion: reduce) {
    .breathing-orbit {
        animation: none;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 4. NAVIGATION AND HEADER
# ==================================================

def navigate_to(page):
    st.session_state.mode = page
    st.rerun()


def render_header():

    st.markdown(
        '<div style="height:12px;"></div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(
        [5, 1],
        vertical_alignment="center"
    )

    with left:

        logo_col, brand_col = st.columns(
            [0.8, 5],
            vertical_alignment="center"
        )

        with logo_col:
            st.markdown(
                '<div class="logo-circle">🌿</div>',
                unsafe_allow_html=True
            )

        with brand_col:

            st.markdown(
                '<div class="brand-name">MindSense</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="brand-subtitle">'
                'Your Personal Wellness Companion'
                '</div>',
                unsafe_allow_html=True
            )

    with right:

        st.markdown(
            '<div class="brand-status">● SYSTEM READY</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    pages = [
        ("🏠 Home", "home"),
        ("💚 Check-in", "checkin"),
        ("🌿 Relaxation", "relaxation"),
        ("📖 Journal", "journal"),
        ("⌚ Demo", "demo"),
        ("📡 Live", "live")
    ]

    columns = st.columns(6)

    for column, (label, page) in zip(columns, pages):

        with column:

            if st.button(
                label,
                key=f"navigation_{page}",
                use_container_width=True,
                type=(
                    "primary"
                    if st.session_state.mode == page
                    else "secondary"
                )
            ):
                navigate_to(page)

    st.markdown("---")


# ==================================================
# 5. WELCOME POPUP — UPDATED
# ==================================================

@st.dialog("A little welcome from MindSense 🌿")
def welcome_dialog():

    st.markdown(
        """
        <div style="text-align: center; padding-top: 8px;">
            <div style="font-size: 48px; margin-bottom: 12px;">
                🌷
            </div>
            <h2 style="
                color: #285943;
                font-size: 27px;
                font-weight: 700;
                margin-bottom: 12px;
            ">
                You made it here.
            </h2>
            <p style="
                color: #53665B;
                font-size: 15px;
                line-height: 1.7;
                margin-bottom: 22px;
            ">
                That's a lovely place to start. Take things gently.
                You don't have to figure everything out today.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "Let's take a gentle moment 💚",
        use_container_width=True,
        key="welcome_continue"
    ):
        st.session_state.welcome_shown = True
        st.rerun()


# ==================================================
# 6. DATA FUNCTIONS
# ==================================================

@st.cache_data
def load_data():

    if not DATA_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(DATA_PATH)


def get_recordings(data):

    if data.empty:
        return pd.DataFrame(
            columns=["username", "phase", "observations"]
        )

    return (
        data.groupby(["username", "phase"])
        .size()
        .reset_index(name="observations")
    )


def show_charts(recording):

    st.subheader("Physiological Recording")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.line(
            recording,
            x="time_sec",
            y="scl_avg",
            title="Skin Conductance Level",
            labels={
                "time_sec": "Time (seconds)",
                "scl_avg": "SCL"
            }
        )

        fig.update_traces(
            line=dict(color="#638B6C", width=3)
        )

        fig.update_layout(
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font_color="#344B3B",
            font_size=15
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.line(
            recording,
            x="time_sec",
            y="activation",
            title="Activation Pattern",
            labels={
                "time_sec": "Time (seconds)",
                "activation": "Activation"
            }
        )

        fig.update_traces(
            line=dict(color="#927BAF", width=3)
        )

        fig.update_layout(
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font_color="#344B3B",
            font_size=15
        )

        st.plotly_chart(fig, use_container_width=True)


def show_model_result(recording):

    try:

        result = predict_recording(recording)

        st.markdown("---")
        st.subheader("Experimental HMM Analysis")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Model Estimate",
            result["prediction"]
        )

        col2.metric(
            "Relaxation Likelihood",
            f'{result["relax_score"]:.3f}'
        )

        col3.metric(
            "Stress-Induction Likelihood",
            f'{result["stress_score"]:.3f}'
        )

        st.caption(
            f'Observations analysed: {result["observations"]}'
        )

        st.info(
            "This experimental model estimates which recording "
            "condition better matches the observed sequence. "
            "It is not a diagnosis or a measurement of a person's "
            "emotional state. The model has limited classification "
            "performance."
        )

    except Exception as error:

        st.error(
            f"Model analysis could not be completed: {error}"
        )


# ==================================================
# 7. WELLNESS SUGGESTIONS
# ==================================================

def get_wellness_suggestion(mood, intensity):

    suggestions = {

        "Happy": (
            "Celebrate this positive moment. Write down "
            "what made today feel good."
        ),

        "Calm": (
            "Enjoy this moment of calm. Consider taking "
            "a short walk or doing something peaceful."
        ),

        "Anxious": (
            "Try gentle breathing. Give yourself permission "
            "to take things one step at a time."
        ),

        "Stressed": (
            "Take a short break. Relax your shoulders, "
            "breathe slowly and focus on one manageable task."
        ),

        "Sad": (
            "Be kind to yourself. You might find it helpful "
            "to write your thoughts down or connect with someone."
        ),

        "Tired": (
            "Give yourself permission to rest. Drink some water "
            "and consider taking a screen break."
        ),

        "Overwhelmed": (
            "Pause for a moment. Choose just one small task "
            "to focus on."
        )
    }

    suggestion = suggestions.get(
        mood,
        "Take a moment for yourself."
    )

    if intensity == "Very intense":

        suggestion += (
            " If this feeling continues or becomes difficult "
            "to manage, consider reaching out to someone you "
            "trust or a qualified mental health professional."
        )

    return suggestion


def get_intensity_label(value):

    if value <= 33:
        return "A little"

    elif value <= 66:
        return "Moderately"

    return "Very intense"


# ==================================================
# 8. HOME PAGE
# ==================================================

def home_page():

    st.markdown(" ")

    st.markdown(
        '<div class="hero-tag">YOUR WELLNESS JOURNEY STARTS HERE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="hero-main">
            Understand your body.<br>
            Take a moment for yourself.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="hero-description">
            Explore your physiological patterns, reflect on how
            you feel, and discover supportive wellness activities
            through MindSense.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.title("Welcome to MindSense 🌿")

    st.write(
        "A personal wellness companion designed to encourage "
        "self-awareness, reflection and relaxation."
    )

    st.markdown("## Your Wellness Space")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="section-card">
            <h3>⌚ MindSense Band</h3>
            <p>
                Explore physiological recordings through our
                virtual wearable demonstration.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore Demo Mode",
            key="home_demo",
            use_container_width=True
        ):
            navigate_to("demo")

        if st.button(
            "Start Simulated Live Mode",
            key="home_live",
            use_container_width=True
        ):
            navigate_to("live")

    with col2:

        st.markdown("""
        <div class="section-card">
            <h3>💚 Daily Emotional Check-in</h3>
            <p>
                Reflect on your feelings and receive
                supportive wellness suggestions.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Start Emotional Check-in",
            key="home_checkin",
            use_container_width=True
        ):
            navigate_to("checkin")

        st.markdown("""
        <div class="section-card">
            <h3>🌿 Guided Relaxation</h3>
            <p>
                Practice mindful breathing and grounding
                exercises whenever you need a pause.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore Guided Relaxation",
            key="home_relax",
            use_container_width=True
        ):
            navigate_to("relaxation")

    st.markdown("""
    <div class="section-card">
        <h3>📖 My Wellness Journal</h3>
        <p>
            Revisit your emotional check-ins, personal
            reflections and wellness journey.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button(
        "Open My Wellness Journal",
        key="home_journal",
        use_container_width=True
    ):
        navigate_to("journal")

    # SUPPORT CENTRE

    st.markdown("---")

    st.title("💚 MindSense Support Centre")

    st.write(
        "Your well-being matters. Sometimes, taking care of "
        "yourself means reaching out to someone who can listen "
        "and provide professional support."
    )

    st.markdown("""
    <div class="lavender-note">
        <b>You do not have to manage everything alone.</b><br>
        Explore the support resources below whenever you need
        guidance or someone to talk to.
    </div>
    """, unsafe_allow_html=True)

    st.markdown(" ")

    support1, support2 = st.columns(2)

    with support1:

        st.subheader("🧑‍⚕️ Contact Your Therapist")

        st.write(
            "If you already have a therapist, psychologist or "
            "counsellor, consider contacting them to discuss "
            "your concerns and your wellness progress."
        )

        st.info(
            "You can also approach your college counsellor, "
            "student-wellness department or campus counselling "
            "centre for confidential guidance."
        )

        st.subheader("📅 Book a Counselling Appointment")

        st.write(
            "To arrange a counselling session, contact your "
            "college counselling centre or a qualified mental "
            "health professional."
        )

        st.markdown("""
        **Before booking, you can ask about:**

        - Available appointment dates and times.
        - Online or in-person counselling.
        - Session fees, if applicable.
        - Privacy and confidentiality.
        - How to prepare for your first session.
        """)

        st.caption(
            "MindSense does not currently provide therapist "
            "accounts or directly book appointments."
        )

    with support2:

        st.subheader("☎️ Mental-Health Support in India")

        st.markdown(
            """
            <h1 style="
                font-size: 43px;
                color: #365F43;
                margin: 0;
            ">
                14416
            </h1>
            """,
            unsafe_allow_html=True
        )

        st.write(
            "Tele-MANAS offers free, confidential, 24-hour "
            "mental-health support in India."
        )

        st.markdown(
            "[Visit the official Tele-MANAS website](https://telemanas.mohfw.gov.in/)"
        )

        st.markdown("---")

        st.subheader("🚨 Emergency Assistance")

        st.warning(
            "**Emergency number: 112 (India)**\n\n"
            "If you or someone else is in immediate danger, "
            "call 112 or go to the nearest hospital. "
            "Do not wait for MindSense to respond."
        )

        st.caption(
            "Tele-MANAS is a mental-health support service, "
            "not a replacement for emergency response."
        )

    st.markdown("---")

    st.subheader("A Note About MindSense")

    st.info(
        "MindSense is an educational wellness-support project. "
        "Its experimental physiological model does not diagnose "
        "mental-health conditions, determine a person's emotional "
        "state or replace professional care."
    )

    st.caption(
        "Seeking support is a positive step. "
        "You deserve care, understanding and support."
    )


# ==================================================
# 9. EMOTIONAL CHECK-IN
# ==================================================

def checkin_page():

    st.title("💚 Daily Emotional Check-in")

    st.write(
        "Take a moment to reflect on how you are feeling right now. "
        "There are no right or wrong answers."
    )

    st.markdown("""
    <div class="soft-note">
        Your feelings deserve attention. Take your time
        and answer in a way that feels comfortable.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### How are you feeling?")

    mood = st.selectbox(
        "Choose the feeling that best describes your current mood",
        [
            "Happy",
            "Calm",
            "Anxious",
            "Stressed",
            "Sad",
            "Tired",
            "Overwhelmed"
        ],
        key="checkin_mood"
    )

    st.markdown("### How intense is this feeling?")

    intensity_value = st.slider(
        "Move the slider to describe its intensity",
        min_value=0,
        max_value=100,
        value=50,
        step=1,
        key="checkin_intensity"
    )

    intensity = get_intensity_label(intensity_value)

    st.write(
        f"**Selected intensity:** {intensity} "
        f"({intensity_value}/100)"
    )

    st.markdown("### Your personal reflection")

    reflection = st.text_area(
        "Would you like to write anything about your day?",
        placeholder="Write anything you would like to remember...",
        height=140,
        key="checkin_reflection"
    )

    if st.button(
        "Save My Check-in 💚",
        use_container_width=True,
        type="primary"
    ):

        entry = {
            "date": datetime.now().strftime("%d-%m-%Y %H:%M"),
            "mood": mood,
            "intensity": intensity,
            "intensity_value": intensity_value,
            "reflection": reflection
        }

        try:

            save_checkin(entry)

            st.session_state.latest_suggestion = (
                get_wellness_suggestion(mood, intensity)
            )

            st.success(
                "Your check-in has been saved successfully."
            )

        except Exception as error:

            st.error(
                f"Could not save your check-in: {error}"
            )

    if st.session_state.latest_suggestion:

        st.markdown("### A little support for you 🌷")

        st.info(st.session_state.latest_suggestion)

        if st.button("Explore Relaxation Activities"):
            navigate_to("relaxation")


# ==================================================
# 10. WELLNESS JOURNAL
# ==================================================

def journal_page():

    st.title("📖 My Wellness Journal")

    st.write(
        "A personal space to revisit your feelings, "
        "reflections and wellness journey."
    )

    st.markdown("---")

    try:
        checkins = get_all_checkins()

    except Exception as error:

        st.error(f"Could not load your journal: {error}")
        return

    if not checkins:

        st.markdown("""
        <div class="section-card">
            <h2 style="text-align:center;">
                🌱 Your journal starts here
            </h2>
            <p style="text-align:center;">
                You haven't saved any emotional check-ins yet.
                Start by taking a moment to reflect on your day.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Create My First Check-in",
            use_container_width=True
        ):
            navigate_to("checkin")

        return

    journal_data = pd.DataFrame(checkins)

    total_checkins = len(journal_data)
    mood_counts = journal_data["mood"].value_counts()
    most_common_mood = mood_counts.index[0]

    reflection_count = int(
        journal_data["reflection"]
        .fillna("")
        .str.strip()
        .ne("")
        .sum()
    )

    st.subheader("Your Wellness Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Check-ins", total_checkins)
    col2.metric("Most Reported Mood", most_common_mood)
    col3.metric("Reflections Written", reflection_count)

    st.markdown("---")

    st.subheader("Your Mood Overview")

    mood_summary = (
        journal_data["mood"]
        .value_counts()
        .reset_index()
    )

    mood_summary.columns = ["Mood", "Check-ins"]

    fig = px.pie(
        mood_summary,
        names="Mood",
        values="Check-ins",
        title="Distribution of Your Recorded Moods",
        hole=0.48
    )

    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#344B3B",
        font_size=15,
        legend_title_text="Mood"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.subheader("Your Check-in History")

    for entry in checkins:

        with st.expander(
            f'💚 {entry["date"]} — {entry["mood"]}'
        ):

            st.write(f'**Mood:** {entry["mood"]}')
            st.write(f'**Intensity:** {entry["intensity"]}')

            st.write(
                f'**Intensity value:** '
                f'{entry["intensity_value"]}/100'
            )

            st.write("**Personal Reflection:**")

            reflection = entry.get("reflection", "") or ""

            if reflection.strip():
                st.write(reflection)
            else:
                st.caption("No reflection was added.")

    st.markdown("---")

    st.subheader("Journal Settings")

    st.warning(
        "Clearing your journal permanently deletes all saved "
        "check-ins from your local MindSense database."
    )

    confirm_clear = st.checkbox(
        "I understand that I want to permanently clear my journal.",
        key="confirm_clear_journal"
    )

    if st.button(
        "Clear My Journal History",
        disabled=not confirm_clear,
        use_container_width=True
    ):

        try:

            clear_all_checkins()
            st.session_state.latest_suggestion = None

            st.success("Your journal history has been cleared.")
            st.rerun()

        except Exception as error:

            st.error(f"Could not clear journal: {error}")


# ==================================================
# 11. GUIDED RELAXATION
# ==================================================

def relaxation_page():

    st.title("🌿 Guided Relaxation")

    st.write(
        "A gentle space to pause, breathe and reconnect "
        "with the present."
    )

    st.markdown("""
    <div class="lavender-note">
        <b>Take a moment for yourself.</b><br>
        There is no pressure to complete everything.
        Choose an activity that feels comfortable.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.subheader("1. Guided Breathing")

    st.write(
        "Follow a gentle breathing rhythm. Breathe naturally "
        "and stop if you feel uncomfortable."
    )

    st.markdown("""
    <div class="section-card">
        <h3 style="text-align:center;">
            Find Your Calm
        </h3>
        <p style="text-align:center;">
            Inhale for 4 seconds · Exhale for 6 seconds
        </p>
    </div>
    """, unsafe_allow_html=True)

    cycles = st.selectbox(
        "Choose the number of breathing cycles",
        [1, 2, 3, 4, 5],
        key="breathing_cycles"
    )

    st.markdown("""
    <div class="breathing-stage">
        <div class="breathing-orbit">
            <div class="breathing-inner">
                Breathe<br>gently
            </div>
        </div>
        <div class="breathing-caption">
            Let the circle guide your breathing rhythm
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button(
        "Start Guided Breathing",
        use_container_width=True,
        type="primary"
    ):

        progress = st.progress(0)
        instruction = st.empty()
        counter = st.empty()

        total_steps = cycles * 10

        for cycle in range(cycles):

            instruction.markdown(
                """
                <h2 style="text-align:center;color:#365F43;">
                    Breathe In 🌿
                </h2>
                <p style="text-align:center;">
                    Slowly breathe in through your nose.
                </p>
                """,
                unsafe_allow_html=True
            )

            for second in range(4):

                counter.markdown(
                    f"""
                    <h1 style="
                        text-align:center;
                        font-size:48px;
                        color:#365F43;
                    ">
                        {4-second}
                    </h1>
                    """,
                    unsafe_allow_html=True
                )

                progress.progress(
                    int(
                        (cycle * 10 + second + 1)
                        / total_steps * 100
                    )
                )

                time.sleep(1)

            instruction.markdown(
                """
                <h2 style="text-align:center;color:#78658F;">
                    Breathe Out 🍃
                </h2>
                <p style="text-align:center;">
                    Gently release your breath.
                </p>
                """,
                unsafe_allow_html=True
            )

            for second in range(6):

                counter.markdown(
                    f"""
                    <h1 style="
                        text-align:center;
                        font-size:48px;
                        color:#78658F;
                    ">
                        {6-second}
                    </h1>
                    """,
                    unsafe_allow_html=True
                )

                progress.progress(
                    int(
                        (cycle * 10 + 4 + second + 1)
                        / total_steps * 100
                    )
                )

                time.sleep(1)

        instruction.success(
            "Your breathing exercise is complete. "
            "Take a moment before continuing."
        )

        counter.empty()
        progress.empty()

    st.caption(
        "The circle follows a 4-second inhale and 6-second "
        "exhale rhythm. Follow your own comfortable pace."
    )

    st.markdown("---")

    st.subheader("2. 5-4-3-2-1 Grounding Exercise")

    st.write(
        "Notice your surroundings using your five senses."
    )

    grounding_steps = [
        ("5", "Things you can SEE",
         "Notice five things around you."),

        ("4", "Things you can FEEL",
         "Notice four physical sensations."),

        ("3", "Things you can HEAR",
         "Listen for three different sounds."),

        ("2", "Things you can SMELL",
         "Notice two scents around you."),

        ("1", "Thing you can TASTE",
         "Notice one taste in your mouth.")
    ]

    for number, heading, description in grounding_steps:

        with st.expander(f"{number} — {heading}"):

            st.write(description)

            st.text_input(
                "Your observation (optional)",
                key=f"grounding_{number}"
            )

    st.markdown("---")

    st.subheader("3. A Gentle Reminder 💚")

    messages = [
        "You do not have to figure everything out right now.",
        "Taking a break is also a productive choice.",
        "Small steps are still progress.",
        "It is okay to ask someone for support.",
        "Give yourself the same kindness you offer others.",
        "You are allowed to take things one moment at a time.",
        "Rest is not something you need to earn.",
        "You do not need to be perfect to be doing well.",
        "One difficult day does not define your whole journey.",
        "It is okay if all you did today was keep going.",
        "You can begin again whenever you are ready.",
        "Your pace is allowed to be different from everyone else's.",
        "You deserve patience, especially from yourself.",
        "You are more than what you accomplish today.",
        "A small moment of peace is worth noticing.",
        "You can pause without giving up.",
        "It is okay to make space for your own needs.",
        "You do not have to have all the answers today.",
        "Be gentle with yourself while you figure things out.",
        "You are allowed to ask for help."
    ]

    reminder_options = messages + [
        "Write my own reminder ✍️"
    ]

    selected_message = st.selectbox(
        "Choose a reminder",
        reminder_options,
        key="reminder_choice"
    )

    if selected_message == "Write my own reminder ✍️":

        custom_reminder = st.text_area(
            "Write a gentle reminder for yourself",
            value=st.session_state.custom_reminder,
            placeholder=(
                "Example: I am learning, growing and "
                "doing the best I can today."
            ),
            max_chars=250,
            height=110,
            key="custom_reminder_input"
        )

        st.session_state.custom_reminder = custom_reminder

        if custom_reminder.strip():

            displayed_message = custom_reminder.strip()

        else:

            displayed_message = (
                "Your words matter. Write a reminder "
                "that feels comforting to you."
            )

    else:

        displayed_message = selected_message

    safe_message = html.escape(displayed_message)

    st.markdown(
        f"""
        <div class="soft-note">
            <h3 style="
                text-align:center;
                color:#365F43;
                line-height:1.7;
            ">
                {safe_message}
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(
        "Your custom reminder stays available while you "
        "use MindSense in this session."
    )


# ==================================================
# 12. DEMO MODE
# ==================================================

def demo_page():

    st.title("⌚ MindSense Band — Demo Mode")

    st.write(
        "Explore actual historical EDA recordings "
        "from the research dataset."
    )

    data = load_data()

    if data.empty:

        st.error("EDA dataset not found. Check data/eda.csv.")
        return

    recordings = get_recordings(data)

    if recordings.empty:

        st.warning("No recordings available.")
        return

    recording_options = [
        f"{row.username} — {row.phase}"
        for row in recordings.itertuples()
    ]

    selected = st.selectbox(
        "Choose a research recording",
        recording_options
    )

    selected_index = recording_options.index(selected)
    selected_row = recordings.iloc[selected_index]

    recording = data[
        (data["username"] == selected_row["username"]) &
        (data["phase"] == selected_row["phase"])
    ].copy()

    recording = recording.sort_values(
        "time_sec",
        kind="stable"
    )

    st.markdown("### Recording Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Experimental Condition",
        selected_row["phase"]
    )

    col2.metric(
        "Observations",
        len(recording)
    )

    col3.metric(
        "Average SCL",
        f'{recording["scl_avg"].mean():.2f}'
    )

    show_charts(recording)

    if st.button(
        "Analyse Recording Using HMM",
        use_container_width=True,
        type="primary"
    ):

        show_model_result(recording)

    with st.expander("View Recording Data"):

        st.dataframe(
            recording,
            use_container_width=True
        )


# ==================================================
# 13. SIMULATED LIVE MODE
# ==================================================

def live_page():

    st.title("⌚ MindSense Band — Simulated Live Mode")

    st.markdown("""
    <div class="soft-note">
        <b>Wearable Simulation</b><br>
        Historical EDA readings are replayed gradually
        to demonstrate wearable-style monitoring.
        No physical wearable is connected.
    </div>
    """, unsafe_allow_html=True)

    data = load_data()

    if data.empty:

        st.error("EDA dataset not found.")
        return

    recordings = get_recordings(data)

    if recordings.empty:

        st.warning("No recordings available.")
        return

    recording_options = [
        f"{row.username} — {row.phase}"
        for row in recordings.itertuples()
    ]

    selected = st.selectbox(
        "Select a historical recording",
        recording_options
    )

    selected_index = recording_options.index(selected)
    selected_row = recordings.iloc[selected_index]

    recording = data[
        (data["username"] == selected_row["username"]) &
        (data["phase"] == selected_row["phase"])
    ].copy()

    recording = recording.sort_values(
        "time_sec"
    ).reset_index(drop=True)

    batch_size = st.select_slider(
        "Simulation speed",
        options=[5, 10, 20, 40, 80],
        value=10
    )

    if st.button(
        "Start Simulated Monitoring",
        use_container_width=True,
        type="primary"
    ):

        progress = st.progress(0)
        status = st.empty()
        metric_area = st.empty()
        chart_area = st.empty()

        total = len(recording)

        for start in range(0, total, batch_size):

            current = recording.iloc[:start + batch_size]
            latest = current.iloc[-1]

            with metric_area.container():

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Latest SCL",
                    f'{latest["scl_avg"]:.2f}'
                )

                col2.metric(
                    "Activation",
                    str(int(latest["activation"]))
                )

                col3.metric(
                    "Readings Received",
                    len(current)
                )

            fig = px.line(
                current,
                x="time_sec",
                y="scl_avg",
                title="Simulated EDA Monitoring",
                labels={
                    "time_sec": "Time (seconds)",
                    "scl_avg": "SCL"
                }
            )

            fig.update_traces(
                line=dict(color="#638B6C", width=3)
            )

            fig.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font_color="#344B3B",
                font_size=15
            )

            chart_area.plotly_chart(
                fig,
                use_container_width=True
            )

            progress.progress(
                min(100, int(len(current) / total * 100))
            )

            status.write(
                f"Replaying historical recording: "
                f"{len(current)} / {total}"
            )

            time.sleep(0.15)

        status.success("Recording replay completed.")

        show_model_result(recording)


# ==================================================
# 14. MAIN APPLICATION
# ==================================================

render_header()

if not st.session_state.welcome_shown:
    welcome_dialog()

if st.session_state.mode == "home":
    home_page()

elif st.session_state.mode == "checkin":
    checkin_page()

elif st.session_state.mode == "relaxation":
    relaxation_page()

elif st.session_state.mode == "journal":
    journal_page()

elif st.session_state.mode == "demo":
    demo_page()

elif st.session_state.mode == "live":
    live_page()


# ==================================================
# 15. FOOTER
# ==================================================

st.markdown("""
<div class="footer">
    <b>MindSense</b> · Your Personal Wellness Companion<br>
    A research-based student wellness project<br>
    Take a moment. Be kind to yourself. 🌿
</div>
""", unsafe_allow_html=True)

