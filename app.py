import re
import tempfile
from pathlib import Path

import streamlit as st
from faster_whisper import WhisperModel

st.set_page_config(page_title="Interview Coach", layout="wide")

st.markdown(
    """
    <style>
    :root {
      --earl-grey-bg: #FFFFFF;
      --earl-grey-surface: #F8FBFF;
      --earl-grey-text: #172B45;
      --earl-grey-accent: #3A6EA5;
      --earl-grey-accent-hover: #315F8F;
      --earl-grey-border: #E4EBF3;
    }
    .stApp {
      background: var(--earl-grey-bg);
      color: var(--earl-grey-text);
    }
    [data-testid="stAppViewContainer"] > .main .block-container {
      max-width: 100% !important;
      padding-left: 0 !important;
      padding-right: 0 !important;
      padding-top: 0 !important;
      padding-bottom: 0 !important;
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    textarea {
      background: var(--earl-grey-surface) !important;
      color: var(--earl-grey-text) !important;
      border: 1px solid var(--earl-grey-border) !important;
    }
    .stButton > button {
      background-color: var(--earl-grey-accent) !important;
      color: white !important;
      border: 1px solid var(--earl-grey-accent) !important;
    }
    .stButton > button:hover {
      background-color: var(--earl-grey-accent-hover) !important;
    }
    section[data-testid="stSidebar"] {
      background: #ECE6DC !important;
      border-right: 1px solid var(--earl-grey-border);
    }
    .stTabs [data-baseweb="tab-list"] {
      background: #ECE6DC;
      border: 1px solid var(--earl-grey-border);
      border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
      color: var(--earl-grey-text) !important;
    }
    a, a:visited {
      color: var(--earl-grey-accent) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_landing_page():
    st.markdown(
        """
        <style>
        .lp-shell {
          background: #FFFFFF;
        }
        .lp-hero {
          border-radius: 0;
          overflow: hidden;
          min-height: calc(100vh - 76px);
          margin-top: 0;
          width: 100vw;
          margin-left: calc(50% - 50vw);
          margin-right: calc(50% - 50vw);
          position: relative;
          display: flex;
          align-items: center;
          justify-content: center;
          background: url("https://images.unsplash.com/photo-1587614382346-4ec70e388b28?auto=format&fit=crop&w=1800&q=80") center/cover no-repeat;
        }
        .lp-hero::before {
          content: "";
          position: absolute;
          inset: 0;
          background:
            linear-gradient(180deg, rgba(15, 23, 42, 0.46) 0%, rgba(15, 23, 42, 0.38) 100%),
            linear-gradient(90deg, rgba(15, 23, 42, 0.14) 0%, rgba(15, 23, 42, 0.08) 42%, rgba(15, 23, 42, 0.12) 100%);
          pointer-events: none;
        }
        .lp-hero-inner {
          position: relative;
          z-index: 1;
          padding: 64px 28px;
          max-width: 860px;
          color: #FFFFFF;
          text-align: center;
        }
        .lp-eyebrow {
          display: inline-block;
          margin-bottom: 16px;
          padding: 8px 14px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.12);
          border: 1px solid rgba(255, 255, 255, 0.22);
          font-size: 13px;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          font-weight: 700;
          backdrop-filter: blur(4px);
          text-shadow: 0 1px 2px rgba(7, 16, 28, 0.18);
        }
        .lp-hero-inner h1 {
          margin: 0 0 16px;
          font-size: 58px;
          letter-spacing: -0.03em;
          line-height: 1.02;
          font-weight: 800;
          text-shadow: 0 2px 12px rgba(8, 18, 32, 0.24);
        }
        .lp-hero-inner p {
          margin: 0 auto 24px;
          max-width: 720px;
          font-size: 20px;
          line-height: 1.6;
          opacity: 0.96;
          text-shadow: 0 1px 8px rgba(8, 18, 32, 0.22);
        }
        .lp-hero-actions {
          display: flex;
          justify-content: center;
          gap: 14px;
          flex-wrap: wrap;
          margin-bottom: 26px;
        }
        .lp-cta-note {
          display: flex;
          justify-content: center;
          gap: 22px;
          flex-wrap: wrap;
          font-size: 14px;
          opacity: 0.92;
        }
        .lp-section {
          max-width: 1180px;
          margin: 0 auto;
          padding: 76px 24px;
        }
        .lp-split {
          display: grid;
          grid-template-columns: minmax(0, 1.5fr) minmax(320px, 0.9fr);
          gap: 28px;
          align-items: start;
        }
        .lp-kicker {
          margin: 0 0 10px;
          font-size: 13px;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          font-weight: 700;
          color: #3A6EA5;
        }
        .lp-title {
          margin: 0 0 14px;
          font-size: 40px;
          line-height: 1.08;
          color: #172B45;
          letter-spacing: -0.03em;
        }
        .lp-lead {
          margin: 0 0 20px;
          color: #52606D;
          line-height: 1.7;
          font-size: 18px;
          max-width: 700px;
        }
        .lp-benefit-grid {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 12px 18px;
          margin-top: 26px;
        }
        .lp-benefit {
          display: flex;
          align-items: flex-start;
          gap: 10px;
          padding: 16px 18px;
          border: 1px solid #E4EBF3;
          border-radius: 16px;
          background: #FFFFFF;
          box-shadow: 0 8px 28px rgba(31, 53, 82, 0.05);
          color: #23364A;
          font-size: 15px;
          line-height: 1.55;
        }
        .lp-benefit-mark {
          flex: 0 0 24px;
          width: 24px;
          height: 24px;
          border-radius: 999px;
          background: #EFF5FB;
          color: #3A6EA5;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          font-size: 13px;
          font-weight: 700;
        }
        .lp-side-card {
          background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%);
          border: 1px solid #E4EBF3;
          border-radius: 22px;
          padding: 24px;
          box-shadow: 0 18px 40px rgba(31, 53, 82, 0.08);
        }
        .lp-side-card h3 {
          margin: 0 0 10px;
          color: #172B45;
          font-size: 24px;
        }
        .lp-side-card p {
          margin: 0 0 16px;
          color: #52606D;
          line-height: 1.65;
          font-size: 15px;
        }
        .lp-side-list {
          margin: 0 0 18px;
          padding-left: 18px;
          color: #23364A;
          line-height: 1.65;
          font-size: 15px;
        }
        .lp-step-wrap {
          background: #F8FBFF;
          border-top: 1px solid #E4EBF3;
          border-bottom: 1px solid #E4EBF3;
        }
        .lp-step-grid {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 18px;
        }
        .lp-step-card {
          background: #FFFFFF;
          border: 1px solid #E4EBF3;
          border-radius: 18px;
          padding: 24px;
          box-shadow: 0 12px 32px rgba(31, 53, 82, 0.05);
        }
        .lp-step-number {
          width: 38px;
          height: 38px;
          border-radius: 12px;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          background: #3A6EA5;
          color: #FFFFFF;
          font-size: 16px;
          font-weight: 700;
          margin-bottom: 14px;
        }
        .lp-step-card h3 {
          margin: 0 0 8px;
          font-size: 21px;
          color: #172B45;
        }
        .lp-step-card p {
          margin: 0;
          color: #52606D;
          line-height: 1.65;
          font-size: 15px;
        }
        .lp-card-row {
          display: grid;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 18px;
        }
        .lp-feature-card {
          background: #FFFFFF;
          border: 1px solid #E4EBF3;
          border-radius: 18px;
          padding: 22px;
          box-shadow: 0 12px 32px rgba(31, 53, 82, 0.05);
        }
        .lp-feature-card h3 {
          margin: 0 0 8px;
          font-size: 20px;
          color: #172B45;
        }
        .lp-feature-card p {
          margin: 0;
          color: #52606D;
          line-height: 1.65;
          font-size: 15px;
        }
        .lp-testimonial {
          width: 100vw;
          margin-left: calc(50% - 50vw);
          margin-right: calc(50% - 50vw);
          background: linear-gradient(180deg, #FFFFFF 0%, #FFF8EE 100%);
          border-top: 1px solid #F1E0BE;
          border-bottom: 1px solid #F1E0BE;
        }
        .lp-testimonial-inner {
          max-width: 1000px;
          margin: 0 auto;
          padding: 72px 24px;
        }
        .lp-quote-card {
          background: #FFFFFF;
          border: 1px solid #F0E0BA;
          border-radius: 22px;
          padding: 30px;
          box-shadow: 0 18px 40px rgba(40, 46, 66, 0.06);
        }
        .lp-testimonial-quote {
          text-align: left;
          color: #172B45;
          font-size: 28px;
          line-height: 1.5;
          font-weight: 600;
          margin: 0;
        }
        .lp-testimonial-meta {
          display: flex;
          justify-content: space-between;
          gap: 16px;
          align-items: end;
          margin-top: 22px;
          padding-top: 18px;
          border-top: 1px solid #F4E6C8;
        }
        .lp-testimonial-person {
          color: #172B45;
          font-size: 17px;
          font-weight: 600;
        }
        .lp-testimonial-role {
          color: #7A7A7A;
          font-size: 14px;
          margin-top: 4px;
        }
        .lp-testimonial-tag {
          display: inline-flex;
          align-items: center;
          border-radius: 999px;
          background: #FFF5DD;
          color: #9B6B00;
          padding: 8px 12px;
          font-size: 13px;
          font-weight: 700;
          white-space: nowrap;
        }
        .lp-hero-note {
          margin-top: 16px;
          font-size: 13px;
          opacity: 0.85;
        }
        @media (max-width: 1100px) {
          .lp-card-row {
            grid-template-columns: repeat(2, minmax(0, 1fr));
          }
          .lp-split {
            grid-template-columns: 1fr;
          }
          .lp-step-grid {
            grid-template-columns: 1fr;
          }
          .lp-hero-inner h1 { font-size: 48px; }
        }
        @media (max-width: 900px) {
          .lp-benefit-grid {
            grid-template-columns: 1fr;
          }
          .lp-testimonial-meta {
            flex-direction: column;
            align-items: flex-start;
          }
          .lp-hero { min-height: calc(100vh - 70px); }
          .lp-hero-inner { padding: 52px 22px; }
          .lp-hero-inner h1 { font-size: 38px; }
          .lp-hero-inner p { font-size: 18px; }
          .lp-section { padding: 58px 20px; }
          .lp-title { font-size: 32px; }
          .lp-testimonial-quote { font-size: 24px; }
        }
        </style>
        <div class="lp-shell">
          <div class="lp-hero">
            <div class="lp-hero-inner">
              <div class="lp-eyebrow">Interview practice built for clarity</div>
              <h1>Practice interviews with structured coaching and calmer feedback.</h1>
              <p>
                Interview Coach helps neurodivergent job seekers prepare with guided practice, AI-informed feedback,
                and clear steps that reduce uncertainty before interview day.
              </p>
              <div class="lp-hero-actions">
                <div id="lp-primary-cta"></div>
              </div>
              <div class="lp-cta-note">
                <span>Practice answers at your own pace</span>
                <span>Get structured feedback without masking pressure</span>
                <span>Build confidence before the real interview</span>
              </div>
              <div class="lp-hero-note">
                Recommended hero image direction: laptop interview practice, recruiter conversation, or a mock interview setup rather than a generic office meeting.
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cta_col_left, cta_col_mid, cta_col_right = st.columns([1.4, 1.2, 1.4])
    with cta_col_mid:
        if st.button("Start Practicing Now", key="hero_start_preparing", use_container_width=True):
            st.session_state["current_page"] = "preparation"
            st.query_params["route"] = "preparation-framework"
            st.rerun()

    st.markdown('<section class="lp-section">', unsafe_allow_html=True)
    st.markdown('<div class="lp-split">', unsafe_allow_html=True)
    with st.container():
        left_col, right_col = st.columns([1.55, 0.95], gap="large")
        with left_col:
            st.markdown(
                """
                <p class="lp-kicker">How Interview Coach helps</p>
                <h2 class="lp-title">A clearer interview process for people who prepare best with structure.</h2>
                <p class="lp-lead">
                  Traditional interview advice often assumes one communication style, one pace, and one way of showing confidence.
                  Interview Coach gives users a more practical path: clear preparation steps, guided answer building, and feedback that stays supportive and specific.
                </p>
                <div class="lp-benefit-grid">
                  <div class="lp-benefit"><span class="lp-benefit-mark">1</span><span>Reduce interview anxiety with predictable preparation steps.</span></div>
                  <div class="lp-benefit"><span class="lp-benefit-mark">2</span><span>Build stronger responses using clear prompts and structure.</span></div>
                  <div class="lp-benefit"><span class="lp-benefit-mark">3</span><span>Practice common questions before the real interview.</span></div>
                  <div class="lp-benefit"><span class="lp-benefit-mark">4</span><span>Understand expectations without relying on guesswork.</span></div>
                  <div class="lp-benefit"><span class="lp-benefit-mark">5</span><span>Improve pacing, clarity, and delivery with optional review tools.</span></div>
                  <div class="lp-benefit"><span class="lp-benefit-mark">6</span><span>Prepare resumes and supporting materials with role-specific guidance.</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with right_col:
            st.markdown(
                """
                <div class="lp-side-card">
                  <h3>What users can start with</h3>
                  <p>Interview Coach is designed to feel like a tool you can use immediately, not a long resource list to sort through first.</p>
                  <ul class="lp-side-list">
                    <li>Choose a role and interview question.</li>
                    <li>Practice by text, audio, or video.</li>
                    <li>Get supportive feedback that focuses on clarity and structure.</li>
                    <li>Save stronger answers and reuse your best examples.</li>
                  </ul>
                  <p>Best next step: start with the Preparation Framework, then move into practice once your structure feels clear.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</section>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="lp-step-wrap">
          <section class="lp-section">
            <p class="lp-kicker">How it works</p>
            <h2 class="lp-title">Three steps from uncertainty to interview readiness.</h2>
            <div class="lp-step-grid">
              <div class="lp-step-card">
                <div class="lp-step-number">1</div>
                <h3>Prepare with structure</h3>
                <p>Use the preparation framework to map out timing, logistics, and what to expect before interview day.</p>
              </div>
              <div class="lp-step-card">
                <div class="lp-step-number">2</div>
                <h3>Build stronger answers</h3>
                <p>Practice common questions with guided prompts, sample answers, and role-specific support.</p>
              </div>
              <div class="lp-step-card">
                <div class="lp-step-number">3</div>
                <h3>Review and improve</h3>
                <p>Use feedback tools to strengthen clarity, examples, pacing, and overall interview confidence.</p>
              </div>
            </div>
          </section>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="lp-section">
          <p class="lp-kicker">Core tools</p>
          <h2 class="lp-title">Everything important is grouped into a few clear tools.</h2>
          <div class="lp-card-row">
            <div class="lp-feature-card">
              <h3>Preparation Framework</h3>
              <p>A structured timeline for interview planning, regulation, logistics, and readiness.</p>
            </div>
            <div class="lp-feature-card">
              <h3>Practice Lab</h3>
              <p>Text, video, and voice practice tools that make answers easier to build and refine.</p>
            </div>
            <div class="lp-feature-card">
              <h3>Interview Skills</h3>
              <p>Support for nonverbal presentation, delivery, and other practical interview habits.</p>
            </div>
            <div class="lp-feature-card">
              <h3>Resume Analyzer</h3>
              <p>Role-aware resume feedback to strengthen clarity, keywords, and employer alignment.</p>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="lp-testimonial">
          <div class="lp-testimonial-inner">
            <div class="lp-quote-card">
              <p class="lp-testimonial-quote">
                “Interview Coach helped me stop guessing what interviewers wanted. I could practice one step at a time, shape my answers more clearly, and go into interviews feeling prepared instead of overwhelmed.”
              </p>
              <div class="lp-testimonial-meta">
                <div>
                  <div class="lp-testimonial-person">Nina R.</div>
                  <div class="lp-testimonial-role">Job seeker using structured interview practice</div>
                </div>
                <div class="lp-testimonial-tag">Supportive feedback only</div>
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


MENU_ITEMS = [
    ("Preparation Framework", "preparation", "preparation-framework"),
    ("Text Practice", "text_practice", "text-practice"),
    ("Video and Voice Practice", "video_voice", "video-voice-practice"),
    ("Attire and Nonverbal Coach", "attire_nonverbal", "attire-nonverbal"),
    ("AI Resume Analyzer", "resume_analyzer", "resume-analyzer"),
    ("Support Resources", "support_resources", "support-resources"),
]

MENU_GROUPS = {
    "Preparation Tools": [
        ("Preparation Framework", "preparation", "preparation-framework"),
        ("Text Practice", "text_practice", "text-practice"),
        ("Video and Voice Practice", "video_voice", "video-voice-practice"),
    ],
    "Interview Skills": [
        ("Attire and Nonverbal Coach", "attire_nonverbal", "attire-nonverbal"),
        ("AI Resume Analyzer", "resume_analyzer", "resume-analyzer"),
    ],
    "Resources": [
        ("Support Resources", "support_resources", "support-resources"),
    ],
}

SLUG_TO_PAGE = {"home": "home", **{slug: page_key for _, page_key, slug in MENU_ITEMS}}
PAGE_TO_SLUG = {v: k for k, v in SLUG_TO_PAGE.items()}


def navigate_to(page_key: str):
    slug = PAGE_TO_SLUG.get(page_key, "home")
    st.session_state["current_page"] = page_key
    st.session_state["menu_open"] = False
    st.query_params["route"] = slug
    st.rerun()


def render_minimal_header():
    route = st.query_params.get("route", "home")
    if isinstance(route, list):
        route = route[0] if route else "home"
    route = str(route).strip().strip("/")

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "home"
    if "menu_open" not in st.session_state:
        st.session_state["menu_open"] = False
    if route in SLUG_TO_PAGE:
        st.session_state["current_page"] = SLUG_TO_PAGE[route]
    current_slug = PAGE_TO_SLUG.get(st.session_state["current_page"], "home")

    desktop_nav_html = """
        <nav class="ic-nav-group" aria-label="Main navigation">
          <a class="ic-nav-link" href="?route=preparation-framework" target="_self">Preparation</a>
          <a class="ic-nav-link" href="?route=text-practice" target="_self">Practice Lab</a>
          <a class="ic-nav-link" href="?route=attire-nonverbal" target="_self">Interview Skills</a>
          <a class="ic-nav-link" href="?route=resume-analyzer" target="_self">Resume</a>
          <a class="ic-nav-link" href="?route=support-resources" target="_self">Resources</a>
          <a class="ic-nav-cta" href="?route=preparation-framework" target="_self">Start Practicing</a>
        </nav>
    """
    header_html = """
        <style>
        [data-testid="stAppViewContainer"] > .main .block-container {
          padding-top: 0 !important;
        }
        .ic-header-shell {
          position: sticky;
          top: 0;
          z-index: 1000;
          background: rgba(255, 255, 255, 0.92);
          backdrop-filter: blur(10px);
          padding: 10px 16px 8px;
          margin-bottom: 4px;
        }
        .ic-header-main {
          max-width: 1180px;
          margin: 0 auto;
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 18px;
          background: rgba(255, 255, 255, 0.94);
          border: 1px solid #E4EBF3;
          border-radius: 16px;
          padding: 10px 16px;
          box-shadow: 0 10px 28px rgba(31, 53, 82, 0.06);
        }
        .ic-logo-wrap {
          display: flex;
          align-items: center;
          gap: 10px;
        }
        .ic-logo-mark {
          width: 36px;
          height: 36px;
          border-radius: 10px;
          background: #3A6EA5;
          position: relative;
          flex: 0 0 36px;
          overflow: hidden;
        }
        .ic-logo-mark::after {
          content: "";
          position: absolute;
          right: -2px;
          bottom: -2px;
          width: 20px;
          height: 20px;
          background: #D4A64A;
          border-top-left-radius: 16px;
        }
        .ic-logo-check {
          position: absolute;
          left: 7px;
          top: 3px;
          color: #F5F1EB;
          font-size: 16px;
          font-weight: 700;
          z-index: 2;
        }
        .ic-brand-block {
          display: flex;
          flex-direction: column;
          gap: 0;
        }
        .ic-brand-name {
          margin: 0;
          font-size: 20px;
          font-weight: 700;
          line-height: 1.0;
          color: #172B45;
        }
        .ic-brand-tag {
          margin: 1px 0 0;
          color: #7A7A7A;
          font-size: 11px;
          line-height: 1.15;
        }
        .ic-nav-group {
          display: flex;
          align-items: center;
          gap: 18px;
          margin-left: auto;
        }
        .ic-nav-link {
          color: #23364A !important;
          text-decoration: none !important;
          font-size: 13px;
          font-weight: 600;
          line-height: 1;
          letter-spacing: 0.01em;
          white-space: nowrap;
        }
        .ic-nav-link:hover {
          color: #3A6EA5 !important;
          text-decoration: underline !important;
        }
        .ic-nav-cta {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          min-height: 32px;
          padding: 0 11px;
          border-radius: 9px;
          border: 1px solid #D3E0EE;
          background: #F7FAFD;
          color: #2F5F92 !important;
          text-decoration: none !important;
          font-size: 13px;
          font-weight: 700;
          white-space: nowrap;
        }
        .ic-nav-cta:hover {
          background: #EDF4FB;
          border-color: #AFC7E1;
          color: #244F7C !important;
        }
        .ic-menu-panel {
          border: 1px solid #E4EBF3;
          background: #FFFFFF;
          border-radius: 18px;
          padding: 16px;
          max-width: 1180px;
          margin: 6px auto 10px;
          margin-bottom: 10px;
          box-shadow: 0 18px 40px rgba(31, 53, 82, 0.08);
        }
        .ic-menu-heading {
          margin: 0 0 8px;
          font-size: 14px;
          font-weight: 700;
          color: #172B45;
        }
        .ic-mobile-only {
          display: none;
        }
        @media (max-width: 980px) {
          .ic-header-main {
            padding: 10px 12px;
          }
          .ic-brand-tag {
            display: none;
          }
          .ic-nav-group {
            display: none;
          }
          .ic-mobile-only {
            display: inline-flex;
            margin-left: auto;
          }
        }
        </style>
        """
    st.markdown(header_html, unsafe_allow_html=True)

    st.markdown('<div class="ic-header-shell"><div class="ic-header-main">', unsafe_allow_html=True)
    logo_col, nav_col, menu_col = st.columns([4.6, 7.8, 0.6], gap="small")
    with logo_col:
        st.markdown(
            """
            <div class="ic-logo-wrap">
              <div class="ic-logo-mark"><span class="ic-logo-check">✓</span></div>
              <div class="ic-brand-block">
                <p class="ic-brand-name">Interview Coach</p>
                <p class="ic-brand-tag">Structured support for confident interviews</p>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_col:
        st.markdown(desktop_nav_html, unsafe_allow_html=True)
    with menu_col:
        st.markdown('<div class="ic-mobile-only">', unsafe_allow_html=True)
        if st.button("☰", key="nav_menu_toggle"):
            st.session_state["menu_open"] = not st.session_state["menu_open"]
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div></div>', unsafe_allow_html=True)

    if st.session_state.get("menu_open"):
        st.markdown('<div class="ic-menu-panel">', unsafe_allow_html=True)
        menu_head_left, menu_head_right = st.columns([8, 1], gap="small")
        with menu_head_left:
            st.markdown('<p class="ic-menu-heading">All features</p>', unsafe_allow_html=True)
        with menu_head_right:
            if st.button("X", key="nav_menu_close"):
                st.session_state["menu_open"] = False
                st.query_params["route"] = current_slug
                st.rerun()

        menu_cols = st.columns(3, gap="large")
        with menu_cols[0]:
            st.markdown('<p class="ic-menu-heading">Preparation Tools</p>', unsafe_allow_html=True)
            if st.button("Preparation Framework", key="menu_preparation_framework"):
                navigate_to("preparation")
            if st.button("Text Practice", key="menu_text_practice"):
                navigate_to("text_practice")
            if st.button("Video & Voice Practice", key="menu_video_voice"):
                navigate_to("video_voice")
        with menu_cols[1]:
            st.markdown('<p class="ic-menu-heading">Interview Skills</p>', unsafe_allow_html=True)
            if st.button("Attire & Nonverbal Coach", key="menu_attire_nonverbal"):
                navigate_to("attire_nonverbal")
            if st.button("AI Resume Analyzer", key="menu_resume_analyzer"):
                navigate_to("resume_analyzer")
        with menu_cols[2]:
            st.markdown('<p class="ic-menu-heading">Resources</p>', unsafe_allow_html=True)
            if st.button("Support Resources", key="menu_support_resources"):
                navigate_to("support_resources")
        st.markdown("</div>", unsafe_allow_html=True)


QUESTION_GROUPS = {
    "Warm-Up / Low Pressure": [
        "What kind of tasks do you enjoy working on?",
        "What type of environment helps you feel comfortable at work?",
        "What helps you start your day feeling prepared?",
    ],
    "Strength-Based": [
        "What tasks do you feel naturally good at?",
        "What topics or activities do you get deeply focused on?",
        "What is a detail you often notice that others do not?",
        "When do you feel most confident in your abilities?",
    ],
    "Support & Accommodations": [
        "What supports help you do your best work?",
        "Are there any communication styles that work better for you?",
        "What adjustments make tasks easier or less overwhelming?",
        "How do you prefer instructions to be given (written, verbal, visual)?",
    ],
    "Executive Function Support": [
        "How do you keep track of your tasks or schedule?",
        "What tools help you stay organized?",
        "What helps you stay on track when you get distracted?",
        "How do you break large tasks into smaller steps?",
    ],
    "Sensory-Friendly": [
        "What kind of workspace (quiet, structured, low-stimulation) helps you work best?",
        "Are there sensory environments that make focusing easier or harder?",
    ],
    "Communication": [
        "How do you prefer to communicate with coworkers?",
        "What helps you communicate clearly?",
        "What helps you feel comfortable speaking up when you need help?",
    ],
    "Stress & Emotional Regulation": [
        "What helps you manage overwhelm at work?",
        "How do you reset when you feel stuck or overstimulated?",
        "What signs tell you you need a break?",
    ],
    "Teamwork (without masking)": [
        "How do you like collaborating with others?",
        "What helps you feel included in a team?",
        "How can teammates best support your working style?",
    ],
    "Routine & Predictability": [
        "What routines help you stay focused and productive?",
        "Do you prefer predictable or flexible task schedules?",
        "How do you adapt when routine changes unexpectedly?",
    ],
    "Work Style & Needs": [
        "Do you prefer working independently or with others?",
        "What kind of instructions help you start a task confidently?",
        "What types of tasks drain your energy the fastest?",
    ],
    "Values & Culture Fit": [
        "What values help you feel safe and respected at work?",
        "What does a supportive workplace look like to you?",
    ],
    "Closing Questions": [
        "Is there anything important you want employers to understand about how you work?",
        "Do you have questions about how the company supports different working styles?",
    ],
    "Tricky Questions": [
        "Tell me about yourself.",
        "What is your biggest weakness?",
        "Where do you see yourself in 5 years?",
        "How do you handle conflict?",
        "Describe a time you dealt with stress.",
    ],
}


def build_question_options():
    options = []
    for group, items in QUESTION_GROUPS.items():
        for q in items:
            options.append(f"{group} — {q}")
    return options


QUESTION_OPTIONS = build_question_options()


def normalize_question_label(question_label):
    if " — " in question_label:
        return question_label.split(" — ", 1)[1].strip()
    return question_label.strip()

FILLERS = {"um", "uh", "like", "actually", "basically", "you know"}
ACTION_WORDS = {"built", "created", "led", "organized", "improved", "managed", "delivered", "solved", "implemented"}
RESULT_WORDS = {"result", "improved", "increased", "reduced", "%", "faster", "on time", "completed"}


@st.cache_resource
def load_model():
    return WhisperModel("tiny", device="cpu", compute_type="int8")


def transcribe_local(file_bytes, filename):
    ext = Path(filename).suffix.lower() or ".mp4"
    with tempfile.TemporaryDirectory() as td:
        file_path = Path(td) / ("upload" + ext)
        file_path.write_bytes(file_bytes)
        model = load_model()
        segments, _ = model.transcribe(str(file_path), vad_filter=True, beam_size=1)
        text = " ".join(seg.text.strip() for seg in segments).strip()
    return text


def analyze_answer(answer):
    return {"overall_score": 0}


def _clip_sentence(text, limit=110):
    cleaned = " ".join(text.strip().split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


def _extract_question_terms(question):
    stop_words = {
        "what", "when", "where", "which", "about", "would", "could", "should", "your",
        "have", "with", "this", "that", "from", "into", "been", "tell", "describe",
        "time", "work", "role", "used", "they", "them", "their", "there",
    }
    return [w for w in re.findall(r"\b[a-z']+\b", question.lower()) if len(w) > 3 and w not in stop_words]


def build_improved_answer(question, answer):
    sentences = [s.strip() for s in re.split(r"[.!?]+", answer.strip()) if s.strip()]
    lead = sentences[0] if sentences else "I would answer this by explaining a real example from my experience."
    detail = sentences[1] if len(sentences) > 1 else "In that situation, I focused on staying organized, communicating clearly, and taking action instead of staying general."
    result_sentence = next(
        (s for s in sentences if re.search(r"\d|improv|reduc|result|on time|completed|faster|better", s.lower())),
        None,
    )
    if not result_sentence:
        result_sentence = "That example would be stronger if I added the result, such as what improved, what was completed, or what impact my actions had."

    if "tell me about yourself" in question.lower():
        improved = (
            f"{lead}. I would add a short example to show how that appears in practice. "
            f"For example, {detail[0].lower() + detail[1:] if detail else 'I have handled projects by staying organized and communicating clearly'}. "
            f"As a result, {result_sentence[0].lower() + result_sentence[1:] if result_sentence else 'I was able to contribute reliable work and support the team effectively'}."
        )
    else:
        improved = (
            f"{lead}. In that example, {detail[0].lower() + detail[1:] if detail else 'I took clear action and stayed focused on the goal'}. "
            f"As a result, {result_sentence[0].lower() + result_sentence[1:] if result_sentence else 'the outcome showed the value of my approach'}."
        )
    return " ".join(improved.split())


def analyze_answer_detailed(question, answer):
    text = answer.strip()
    lower = text.lower()
    words = re.findall(r"\b[\w']+\b", lower)
    word_count = len(words)
    filler_count = sum(1 for w in words if w in FILLERS)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    first_sentence = _clip_sentence(sentences[0]) if sentences else ""
    question_terms = _extract_question_terms(question)
    overlap_terms = [term for term in question_terms if term in lower]

    has_context = any(k in lower for k in ["when", "during", "in my last", "at my", "one time", "previous", "situation"])
    has_action = any(k in lower for k in ["i created", "i built", "i led", "i solved", "i organized", "i improved", "i managed", "i delivered"])
    has_result = any(k in lower for k in ["as a result", "result", "improved", "increased", "reduced", "completed", "on time", "%"])
    has_number = bool(re.search(r"\d", text))
    has_example = any(k in lower for k in ["for example", "for instance", "one time", "in one project", "in my last role"]) or has_context
    slang_hits = [w for w in ["stuff", "things", "kinda", "sort of", "super"] if w in lower]

    clarity = 12
    clarity_reason = "Your answer is understandable overall."
    if word_count < 30:
        clarity = 10
        clarity_reason = f"Your answer is short, so the main point is present but underdeveloped. For example, \"{first_sentence}\" ends before the listener gets enough context."
    elif len(sentences) >= 3 and filler_count <= 2:
        clarity = 17
        clarity_reason = f"Your answer is fairly clear because it moves through complete ideas rather than fragments. The opening, \"{first_sentence}\", gives the interviewer a usable starting point."
    elif filler_count > 3:
        clarity = 13
        clarity_reason = f"The main idea is there, but filler words reduce clarity. The answer would sound more confident if you paused instead of adding filler."

    structure = 8
    structure_reason = "The answer has some flow, but the structure is still loose."
    structure_parts = int(has_context) + int(has_action) + int(has_result)
    if structure_parts == 3:
        structure = 18
        structure_reason = "You include context, action, and result, which gives the answer a strong interview-ready shape."
    elif structure_parts == 2:
        structure = 14
        structure_reason = "You include two parts of a strong answer, but one piece is still missing. Adding an explicit result would make the story more complete." if not has_result else "You include context and outcome, but the middle action step needs to be more explicit."
    elif structure_parts == 1:
        structure = 9
        structure_reason = f"Right now the answer stays mostly at one level. \"{first_sentence}\" sounds more like a statement than a full example with beginning, action, and outcome."

    relevance = 11
    relevance_reason = "The answer is connected to the question, but the link is not very explicit yet."
    if overlap_terms:
        relevance = 17 if len(overlap_terms) >= 2 else 15
        relevance_reason = f"You are generally answering the question because your response touches on {', '.join(overlap_terms[:3])}. Make that connection even more explicit in the first sentence."
    elif "tell me about yourself" in question.lower() and word_count >= 20:
        relevance = 15
        relevance_reason = "For a \"tell me about yourself\" question, your response stays in the right area, but it would be stronger if you tied your strengths directly to work or school."

    specificity = 8
    specificity_reason = "The answer stays fairly general and would be stronger with a concrete example."
    if has_example and has_result and has_number:
        specificity = 18
        specificity_reason = "You include a real example and measurable impact, which makes the answer specific and believable."
    elif has_example and (has_result or has_number):
        specificity = 15
        specificity_reason = "You provide a real example, which helps. Adding one clearer measurable outcome would make the impact stronger."
    elif has_example:
        specificity = 12
        specificity_reason = "You reference an example, but the details are still broad. Add exactly what you did and what changed because of it."

    professionalism = 14
    professionalism_reason = "The tone is appropriate, but it can sound more polished with tighter wording."
    if filler_count <= 2 and not slang_hits:
        professionalism = 17
        professionalism_reason = "Your tone is professional and steady. The wording stays appropriate for an interview setting."
    elif slang_hits:
        professionalism = 12
        professionalism_reason = f"Some wording sounds casual for an interview, especially terms like {', '.join(slang_hits[:2])}. More direct wording would sound more polished."

    overall = clarity + structure + relevance + specificity + professionalism

    strengths = []
    if first_sentence:
        strengths.append(f'You give the interviewer a usable opening with "{first_sentence}".')
    if has_action:
        strengths.append("You describe actions you took instead of only describing traits.")
    if has_result or has_number:
        strengths.append("You include outcome language, which helps the answer sound more credible and job-relevant.")
    if not strengths:
        strengths.append("You stay on the topic instead of drifting away from the interview question.")

    improvements = []
    if not has_example:
        improvements.append("You need a real example. Right now the answer stays broad, so the interviewer cannot clearly picture what you did.")
    if not has_result:
        improvements.append("You do not explain the outcome of your actions. Add what improved, what was completed, or what impact you had.")
    if word_count < 40:
        improvements.append("The answer ends too early. Add one or two more sentences so the interviewer can understand the situation, your action, and the result.")
    if not has_action:
        improvements.append("Your answer needs stronger ownership language. Use direct phrases like \"I organized,\" \"I solved,\" or \"I improved.\"")
    improvements = improvements[:3]

    actions = []
    if not has_example:
        actions.append("Add one specific example from work, school, or a project instead of staying general.")
    if structure_parts < 3:
        actions.append("Use STAR structure: name the situation, explain your task, describe your action, and finish with the result.")
    if not has_result:
        actions.append("Add a result sentence that explains what changed because of your action.")
    if filler_count > 2:
        actions.append("Cut filler words by pausing between sentences rather than filling the silence.")
    if not actions:
        actions.append("Keep the same story, but tighten the wording so each sentence adds one clear piece of value.")

    return {
        "overall_score": overall,
        "breakdown": [
            {"label": "Clarity", "score": clarity, "reason": clarity_reason},
            {"label": "Structure", "score": structure, "reason": structure_reason},
            {"label": "Relevance", "score": relevance, "reason": relevance_reason},
            {"label": "Specificity", "score": specificity, "reason": specificity_reason},
            {"label": "Professionalism", "score": professionalism, "reason": professionalism_reason},
        ],
        "strengths": strengths[:3],
        "improvements": improvements,
        "actions": actions[:4],
        "improved_answer": build_improved_answer(question, answer),
        "word_count": word_count,
        "filler_count": filler_count,
    }


def render_feedback(feedback):
    st.markdown('<div class="tp-card">', unsafe_allow_html=True)
    st.markdown('<p class="tp-step-label">Step 3</p><h3 class="tp-card-title">Detailed feedback</h3>', unsafe_allow_html=True)
    m1, m2 = st.columns([1.2, 2.8], gap="large")
    with m1:
        st.metric("Overall Score", f"{feedback['overall_score']}/100")
        st.caption(f"Words: {feedback['word_count']} | Filler words: {feedback['filler_count']}")
    with m2:
        st.markdown("**Breakdown**")
        for item in feedback["breakdown"]:
            st.write(f"- {item['label']}: **{item['score']}/20** - {item['reason']}")

    st.markdown("**What is working**")
    for item in feedback["strengths"]:
        st.write(f"- {item}")

    st.markdown("**What needs improvement**")
    for item in feedback["improvements"]:
        st.write(f"- {item}")

    st.markdown("**How to improve**")
    for item in feedback["actions"]:
        st.write(f"- {item}")

    st.markdown("**Improved Answer**")
    st.markdown(f'<div class="tp-highlight-box">{feedback["improved_answer"]}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def analyze_answer_rubric(answer, question):
    text = answer.strip()
    lower = text.lower()
    words = re.findall(r"\b[\w']+\b", lower)
    word_count = len(words)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]

    if word_count < 15:
        clarity = 0
    elif word_count < 35:
        clarity = 1
    elif 35 <= word_count <= 220 and len(sentences) >= 2:
        clarity = 2
    else:
        clarity = 3

    q_words = [w for w in re.findall(r"\b[\w']+\b", question.lower()) if len(w) > 3]
    overlap = sum(1 for w in q_words if w in lower)
    if overlap == 0:
        relevance = 1 if word_count > 25 else 0
    elif overlap <= 1:
        relevance = 2
    else:
        relevance = 3

    has_context = any(k in lower for k in ["when", "in my previous", "at my", "during", "situation", "task"])
    has_action = any(k in lower for k in ["i did", "i created", "i led", "i organized", "i solved", "i implemented", "action"])
    has_result = any(k in lower for k in ["result", "as a result", "improved", "increased", "reduced", "%", "completed", "on time"])
    parts = int(has_context) + int(has_action) + int(has_result)
    if parts == 0:
        structure = 0
    elif parts == 1:
        structure = 1
    elif parts == 2:
        structure = 2
    else:
        structure = 3

    has_number = bool(re.search(r"\d", text))
    has_example_cue = any(k in lower for k in ["for example", "for instance", "one time", "in one project", "in my last role"])
    if not has_example_cue and not has_number:
        examples = 0
    elif has_example_cue and not has_number:
        examples = 1
    elif has_example_cue or has_number:
        examples = 2
    else:
        examples = 3
    if examples == 2 and has_example_cue and has_number and has_result:
        examples = 3

    insight_tokens = [
        "i work best", "what helps me", "i learned", "i noticed", "i prefer",
        "my strength", "my challenge", "support", "accommodation", "adjustment",
    ]
    insight_hits = sum(1 for t in insight_tokens if t in lower)
    if insight_hits == 0:
        insight = 0
    elif insight_hits == 1:
        insight = 1
    elif insight_hits <= 3:
        insight = 2
    else:
        insight = 3

    total = clarity + relevance + structure + examples + insight
    percentage = int((total / 15) * 100)
    star = round((total / 15) * 5, 1)

    if total >= 13:
        band = "Excellent Answer (strong clarity, strong example)"
    elif total >= 10:
        band = "Good Answer (some areas to refine)"
    elif total >= 7:
        band = "Developing (add structure or detail)"
    else:
        band = "Needs Practice (too vague or unclear)"

    return {
        "clarity": clarity,
        "relevance": relevance,
        "structure": structure,
        "examples": examples,
        "insight": insight,
        "total": total,
        "percentage": percentage,
        "star": star,
        "band": band,
    }


def render_rubric_feedback(rubric):
    st.subheader("Neurodivergent-Friendly Interview Rubric")
    st.caption("Scored on clarity, relevance, structure, examples, and self-awareness.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total", f"{rubric['total']}/15")
    c2.metric("Percentage", f"{rubric['percentage']}%")
    c3.metric("Stars", f"{rubric['star']}/5")

    st.write(f"Interpretation: **{rubric['band']}**")
    st.write("Category scores (0–3):")
    st.write(f"- Clarity of Answer: **{rubric['clarity']}**")
    st.write(f"- Relevance to Question: **{rubric['relevance']}**")
    st.write(f"- Structure (STAR / CAR): **{rubric['structure']}**")
    st.write(f"- Specific Examples: **{rubric['examples']}**")
    st.write(f"- Self-Awareness / Insight: **{rubric['insight']}**")


ROLE_CATEGORIES = {
    "Customer Service": [
        "Customer Service",
        "Retail Associate",
        "Call Center Representative",
        "Front Desk Receptionist",
        "Customer Support Associate",
        "Retail Team Member",
        "Remote Customer Support",
    ],
    "Office/Admin": [
        "Office Assistant",
        "Administrative Assistant",
        "Receptionist",
        "Data Entry Clerk",
        "Executive Assistant (Junior)",
        "Records Clerk",
        "Document Formatter",
        "Billing Assistant",
    ],
    "Education Support": [
        "Tutor",
        "Paraeducator",
        "Teacher's Aide",
        "Classroom Aide",
        "Childcare Assistant",
        "After-School Staff",
    ],
    "Healthcare Support": [
        "Caregiver",
        "Medical Assistant",
        "Home Health Aide",
        "Medical Receptionist",
        "Behavioral Technician",
        "Patient Scheduling Coordinator",
        "Medical Coder",
    ],
    "Technology (General)": [
        "IT Support",
        "IT Help Desk",
        "Tech Support",
        "Junior QA Tester",
        "QA Tester (Entry-Level)",
        "QA Manual Tester",
        "UX Tester",
        "Web Content Assistant",
        "Data Assistant",
        "Junior Data Analyst",
        "Digital Content Coordinator",
        "Cybersecurity Analyst Trainee",
        "Cloud Support Associate",
    ],
    "Creative": [
        "Social Media Assistant",
        "Design Assistant",
        "Content Creator",
        "Video Editor Assistant",
        "Graphic Design Production Assistant",
    ],
    "Warehouse / Logistics": [
        "Package Handler",
        "Inventory Associate",
        "Stocking Associate",
        "Warehouse Associate",
    ],
    "Hospitality": [
        "Barista",
        "Front Desk Hotel Assistant",
        "Hotel Assistant",
        "Food Service Worker",
    ],
    "Early Career / Internships": [
        "Marketing Intern",
        "HR Assistant",
        "Research Assistant",
        "Psychology Intern",
        "Social Work Assistant",
    ],
    "Neurodivergent-Friendly Structured Jobs": [
        "Library Assistant",
        "Archival Technician",
        "Lab Technician Support",
        "Operations Assistant",
        "Accounting Clerk",
        "Loan Processing Support",
    ],
    "General": ["General"],
}

ROLE_KEYWORDS = {
    "Customer Service": ["customer service", "communication", "problem solving", "ticketing", "crm", "empathy", "escalation", "sla"],
    "Retail Associate": ["retail", "point of sale", "cash handling", "inventory", "customer service", "merchandising", "upselling"],
    "Call Center Representative": ["call center", "customer service", "ticketing", "crm", "sla", "de-escalation", "documentation"],
    "Front Desk Receptionist": ["front desk", "scheduling", "phone etiquette", "customer service", "calendar", "greeting", "administrative support"],
    "Customer Support Associate": ["customer support", "ticketing", "crm", "troubleshooting", "communication", "escalation"],
    "Retail Team Member": ["retail", "stocking", "customer service", "cashier", "teamwork", "store operations"],
    "Remote Customer Support": ["remote", "customer support", "ticketing", "chat support", "email support", "crm", "communication"],
    "Office Assistant": ["office", "scheduling", "filing", "data entry", "microsoft office", "communication", "organization"],
    "Administrative Assistant": ["administrative support", "calendar management", "scheduling", "documentation", "microsoft office", "organization"],
    "Receptionist": ["reception", "phone", "scheduling", "visitor management", "communication", "administrative support"],
    "Data Entry Clerk": ["data entry", "accuracy", "excel", "records", "typing", "documentation", "organization"],
    "Executive Assistant (Junior)": ["calendar management", "meeting coordination", "travel", "communication", "confidentiality", "administrative support"],
    "Records Clerk": ["records", "filing", "documentation", "compliance", "accuracy", "data entry"],
    "Document Formatter": ["formatting", "word", "documentation", "proofreading", "style guide", "attention to detail"],
    "Billing Assistant": ["billing", "invoices", "accounts receivable", "excel", "accuracy", "data entry", "customer communication"],
    "Tutor": ["tutoring", "instruction", "lesson planning", "student support", "communication", "assessment"],
    "Paraeducator": ["classroom support", "student support", "behavior support", "instruction", "communication", "collaboration"],
    "Teacher's Aide": ["classroom aide", "student support", "instruction", "organization", "communication", "supervision"],
    "Classroom Aide": ["classroom", "student supervision", "learning support", "communication", "organization"],
    "Childcare Assistant": ["childcare", "safety", "supervision", "activity planning", "communication", "patience"],
    "After-School Staff": ["after-school", "youth support", "activity planning", "safety", "communication", "mentoring"],
    "Caregiver": ["caregiver", "patient care", "empathy", "daily living support", "documentation", "safety"],
    "Medical Assistant": ["medical assistant", "patient care", "vitals", "clinical support", "documentation", "hipaa"],
    "Home Health Aide": ["home health", "patient care", "daily living", "safety", "communication", "documentation"],
    "Medical Receptionist": ["medical reception", "scheduling", "insurance verification", "patient communication", "hipaa", "front desk"],
    "Behavioral Technician": ["behavioral", "aba", "data collection", "client support", "documentation", "intervention"],
    "Patient Scheduling Coordinator": ["patient scheduling", "calendar", "insurance", "communication", "ehr", "coordination"],
    "Medical Coder": ["medical coding", "icd-10", "cpt", "billing", "compliance", "accuracy", "ehr"],
    "IT Support": ["it support", "troubleshooting", "help desk", "ticketing", "hardware", "software", "customer service"],
    "IT Help Desk": ["help desk", "ticketing", "troubleshooting", "active directory", "password reset", "support"],
    "Tech Support": ["technical support", "troubleshooting", "customer communication", "ticketing", "problem solving"],
    "Junior QA Tester": ["qa", "test cases", "bug reports", "regression", "quality assurance", "documentation"],
    "QA Tester (Entry-Level)": ["qa", "manual testing", "test cases", "bug tracking", "regression testing"],
    "QA Manual Tester": ["manual testing", "test plans", "defect tracking", "quality assurance", "regression"],
    "UX Tester": ["usability testing", "user feedback", "accessibility", "test reports", "ux research"],
    "Web Content Assistant": ["web content", "cms", "editing", "seo", "content updates", "proofreading"],
    "Data Assistant": ["data entry", "excel", "reporting", "cleanup", "accuracy", "analysis"],
    "Junior Data Analyst": ["sql", "excel", "dashboard", "reporting", "data cleaning", "kpi", "analysis"],
    "Digital Content Coordinator": ["content calendar", "social media", "cms", "analytics", "copywriting", "coordination"],
    "Cybersecurity Analyst Trainee": ["security", "incident response", "siem", "vulnerability", "monitoring", "soc"],
    "Cloud Support Associate": ["cloud", "aws", "azure", "support", "ticketing", "troubleshooting", "monitoring"],
    "Social Media Assistant": ["social media", "content", "engagement", "analytics", "scheduling", "brand"],
    "Design Assistant": ["design", "layout", "branding", "adobe", "visual communication", "asset preparation"],
    "Content Creator": ["content creation", "video", "copywriting", "social media", "editing", "engagement"],
    "Video Editor Assistant": ["video editing", "premiere", "timeline", "captions", "asset management", "post-production"],
    "Graphic Design Production Assistant": ["graphic design", "production", "layout", "illustrator", "photoshop", "branding"],
    "Package Handler": ["package handling", "sorting", "safety", "warehouse", "physical stamina", "logistics"],
    "Inventory Associate": ["inventory", "stock control", "cycle counts", "warehouse", "accuracy", "organization"],
    "Stocking Associate": ["stocking", "inventory", "store operations", "organization", "teamwork"],
    "Warehouse Associate": ["warehouse", "picking", "packing", "inventory", "safety", "logistics"],
    "Barista": ["barista", "customer service", "point of sale", "cleanliness", "speed", "hospitality"],
    "Front Desk Hotel Assistant": ["front desk", "hospitality", "check-in", "reservation", "customer service", "communication"],
    "Hotel Assistant": ["hospitality", "guest support", "front desk", "housekeeping coordination", "service"],
    "Food Service Worker": ["food service", "customer service", "food safety", "teamwork", "cleanliness", "speed"],
    "Marketing Intern": ["marketing", "campaign", "social media", "analytics", "content", "research"],
    "HR Assistant": ["hr", "onboarding", "documentation", "employee records", "communication", "hris"],
    "Research Assistant": ["research", "data collection", "literature review", "analysis", "documentation", "reporting"],
    "Psychology Intern": ["psychology", "client support", "documentation", "research", "ethics", "observation"],
    "Social Work Assistant": ["social work", "case notes", "client support", "community resources", "documentation"],
    "Library Assistant": ["library", "cataloging", "circulation", "records", "organization", "customer service"],
    "Archival Technician": ["archival", "cataloging", "metadata", "records management", "preservation", "detail oriented"],
    "Lab Technician Support": ["lab support", "sample handling", "documentation", "safety", "equipment", "quality control"],
    "Operations Assistant": ["operations", "scheduling", "process support", "reporting", "coordination", "organization"],
    "Accounting Clerk": ["accounting", "reconciliation", "invoices", "data entry", "excel", "accuracy"],
    "Loan Processing Support": ["loan processing", "documentation", "compliance", "verification", "accuracy", "customer communication"],
    "General": ["communication", "teamwork", "organization", "problem solving", "initiative", "time management"],
}

COMMON_SKILLS = [
    "python", "sql", "excel", "tableau", "power bi", "project management", "communication", "leadership", "customer service",
    "analysis", "testing", "agile", "git", "public speaking", "data entry", "research", "problem solving", "organization",
]

WEAK_STARTERS = {
    "responsible for": "Led",
    "helped with": "Supported",
    "worked on": "Delivered",
    "did": "Executed",
    "made": "Built",
}


def extract_resume_text(uploaded_file):
    ext = Path(uploaded_file.name).suffix.lower()
    data = uploaded_file.getvalue()

    if ext in [".txt", ".md"]:
        return data.decode("utf-8", errors="ignore")

    if ext == ".pdf":
        try:
            from pypdf import PdfReader
        except Exception:
            raise RuntimeError("PDF parser missing. Install with: python3 -m pip install --user pypdf")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(data)
            tmp_path = tmp.name
        reader = PdfReader(tmp_path)
        return "\n".join((page.extract_text() or "") for page in reader.pages)

    if ext == ".docx":
        try:
            import docx
        except Exception:
            raise RuntimeError("DOCX parser missing. Install with: python3 -m pip install --user python-docx")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(data)
            tmp_path = tmp.name
        doc = docx.Document(tmp_path)
        return "\n".join(p.text for p in doc.paragraphs)

    raise RuntimeError("Unsupported resume format. Please upload .pdf, .docx, or .txt")


def ats_check(resume_text):
    text = resume_text.lower()
    checks = []
    checks.append(("Has contact info", bool(re.search(r"@|\\+?\\d[\\d\\s\\-\\(\\)]{7,}", text))))
    checks.append(("Has Experience section", "experience" in text))
    checks.append(("Has Skills section", "skills" in text))
    checks.append(("Has Education section", "education" in text))
    checks.append(("Reasonable length", 200 <= len(text) <= 12000))
    checks.append(("Avoids tables/charts indicators", "|" not in resume_text and "\t" not in resume_text))
    return checks


def suggest_bullets(resume_text):
    lines = [ln.strip() for ln in resume_text.splitlines() if ln.strip()]
    bullets = [ln for ln in lines if ln.startswith(("-", "•", "*"))]
    suggestions = []
    for b in bullets[:8]:
        b_clean = b.lstrip("-•* ").strip()
        improved = b_clean
        low = b_clean.lower()
        for weak, strong in WEAK_STARTERS.items():
            if low.startswith(weak):
                improved = strong + " " + b_clean[len(weak):].strip()
                break
        if not re.search(r"\d|%|\\$|increased|reduced|improved|faster|saved", improved.lower()):
            improved += " by adding measurable outcomes (%, time saved, quality impact)."
        suggestions.append((b_clean, improved))
    return suggestions


def analyze_resume(resume_text, target_role):
    text = resume_text.lower()
    role_keywords = ROLE_KEYWORDS.get(target_role, ROLE_KEYWORDS["General"])
    present_role_keywords = [k for k in role_keywords if k in text]
    missing_role_keywords = [k for k in role_keywords if k not in text]
    matched_skills = [s for s in COMMON_SKILLS if s in text]

    checks = ats_check(resume_text)
    ats_score = int(sum(1 for _, ok in checks if ok) / len(checks) * 100)

    return {
        "skills_to_highlight": matched_skills[:10],
        "role_keywords_found": present_role_keywords,
        "role_keywords_missing": missing_role_keywords[:8],
        "ats_score": ats_score,
        "ats_checks": checks,
        "bullet_suggestions": suggest_bullets(resume_text),
    }


def render_resume_analyzer():
    st.subheader("AI Resume Analyzer")
    st.write("Upload your resume and get role-focused suggestions.")

    category = st.selectbox(
        "Career category",
        list(ROLE_CATEGORIES.keys()),
        key="resume_category",
    )
    role = st.selectbox(
        "Target role",
        ROLE_CATEGORIES.get(category, ["General"]),
        key="resume_role",
    )
    resume_file = st.file_uploader(
        "Upload resume (.pdf, .docx, .txt)",
        type=["pdf", "docx", "txt"],
        key="resume_uploader",
    )

    if st.button("Analyze resume", key="analyze_resume_btn"):
        if resume_file is None:
            st.warning("Please upload a resume first.")
            return

        try:
            resume_text = extract_resume_text(resume_file)
            if not resume_text.strip():
                st.error("Could not read text from resume.")
                return
            result = analyze_resume(resume_text, role)
        except Exception as exc:
            st.error(str(exc))
            return

        st.metric("ATS-friendly score", f"{result['ats_score']}/100")

        st.write("Skills to highlight:")
        if result["skills_to_highlight"]:
            st.write(", ".join(result["skills_to_highlight"]))
        else:
            st.write("- Add a clear Skills section with relevant tools and strengths.")

        st.write("Role keyword matching:")
        st.write(f"- Found: {', '.join(result['role_keywords_found']) if result['role_keywords_found'] else 'None yet'}")
        st.write(
            f"- Missing (consider adding if true): {', '.join(result['role_keywords_missing']) if result['role_keywords_missing'] else 'Great coverage'}"
        )

        st.write("ATS checks:")
        for label, ok in result["ats_checks"]:
            st.write(f"- {'Pass' if ok else 'Review'}: {label}")

        st.write("Better bullet point phrasing:")
        if result["bullet_suggestions"]:
            for old, new in result["bullet_suggestions"]:
                st.write(f"- Current: {old}")
                st.write(f"  Suggested: {new}")
        else:
            st.write("- Add bullet points under experience to get rewrite suggestions.")


def render_tricky_question_builder():
    st.markdown("**Guided template builder**")
    tricky = st.selectbox(
        "Choose a tricky question",
        QUESTION_GROUPS["Tricky Questions"],
        key="tricky_question_select",
    )
    strength = st.text_input("Step 1: Pick a strength", key="tricky_strength")
    example = st.text_area("Step 2: Add an example", key="tricky_example", height=90)
    role_tie = st.text_input("Step 3: Tie it to job role", key="tricky_role_tie")

    if st.button("Build guided answer", key="build_tricky_answer"):
        if not (strength.strip() and example.strip() and role_tie.strip()):
            st.warning("Please complete all 3 steps.")
        else:
            draft = (
                f'For "{tricky}", one strong way to answer is: '
                f"My key strength is {strength.strip()}. "
                f"For example, {example.strip()} "
                f"This matters for this role because {role_tie.strip()}."
            )
            st.success("Structured draft answer")
            st.markdown(f'<div class="tp-highlight-box">{draft}</div>', unsafe_allow_html=True)

def nonverbal_tips(result, emotion_friendly):
    tips = []
    if emotion_friendly:
        if result["camera_facing"] < 60:
            tips.append("Try sitting more comfortably with the camera at eye level and your face centered.")
        if result["face_presence"] < 70:
            tips.append("You may find it helpful to improve lighting so your face stays visible throughout your answer.")
        if result["smile_ratio"] < 8:
            tips.append("If it feels natural, add a brief warm expression at the beginning or end.")
        if result["camera_facing"] < 60:
            tips.append("You may find it helpful to reduce movement; consider grounding your elbows.")
    else:
        if result["camera_facing"] < 60:
            tips.append("Move webcam to eye level and center your face in frame.")
        if result["face_presence"] < 70:
            tips.append("Improve lighting and keep full face visible throughout answer.")
        if result["smile_ratio"] < 8:
            tips.append("Add a brief natural smile at greeting and closing.")
        if result.get("lighting_status") == "too_dark":
            tips.append("Your face is too dark. Try facing a window or adding front light.")
        if result.get("camera_position_status") == "too_low":
            tips.append("Camera is too low. Raise your laptop or webcam.")
        if result.get("camera_position_status") == "too_high":
            tips.append("Camera is too high. Lower it to eye level.")
        if result.get("background_status") == "cluttered":
            tips.append("Background is cluttered and may distract interviewers.")

    if result["camera_facing"] >= 60 and result["face_presence"] >= 70:
        tips.append("Good on-camera presence. Keep this setup for interview day.")
        if emotion_friendly:
            tips.append("If helpful, keep your elbows grounded and pause between ideas to stay comfortable.")

    if emotion_friendly:
        if result.get("lighting_status") == "too_dark":
            tips.append("Your face is a little dark. You may find it helpful to face a window.")
        if result.get("camera_position_status") == "too_low":
            tips.append("Camera seems low. Try raising your laptop to eye level for easier eye contact.")
        if result.get("background_status") == "cluttered":
            tips.append("Your background has many visual items. A simpler background may reduce distraction.")

    return tips


def lighting_camera_messages(result, emotion_friendly):
    msgs = []
    if result.get("lighting_status") == "too_dark":
        if emotion_friendly:
            msgs.append("Your face is a little dark. You may find it helpful to face a window.")
        else:
            msgs.append("Your face is too dark — try facing a window.")
    elif result.get("lighting_status") == "too_bright":
        msgs.append("Lighting is very bright — reduce front light or avoid strong backlight.")

    if result.get("camera_position_status") == "too_low":
        if emotion_friendly:
            msgs.append("Camera seems low. Try raising your laptop for a more natural eye-level angle.")
        else:
            msgs.append("Camera is too low — raise your laptop.")
    elif result.get("camera_position_status") == "too_high":
        msgs.append("Camera is too high — lower your laptop/webcam closer to eye level.")

    if result.get("background_status") == "cluttered":
        if emotion_friendly:
            msgs.append("Your background has many visual items. A simpler background may reduce distraction.")
        else:
            msgs.append("Background is cluttered — might distract interviewers.")
    else:
        msgs.append("Background looks clean and interview-friendly.")

    return msgs


def _expand_to_length(text, length):
    if length == "Short":
        return text

    medium_add = (
        " In this role, I would apply the same approach by clarifying expectations early, "
        "prioritizing high-impact tasks, and giving regular updates so everyone stays aligned."
    )
    long_add = (
        " I also try to build trust by listening carefully, asking clarifying questions, and confirming next steps at the end of each discussion. "
        "That structure helps me stay calm, respond clearly, and adapt when priorities change. "
        "Overall, my goal is to deliver reliable work while maintaining strong communication and a positive team experience."
    )

    if length == "Medium":
        return text + medium_add
    return text + medium_add + long_add


def generate_sample_answer(question, tone, length):
    q = question.lower()

    if "tell me about yourself" in q:
        base = {
            "simple": (
                "I am a reliable and organized person who likes helping teams get work done clearly and on time. "
                "In school and work projects, I focus on communication, planning, and following through. "
                "I am excited about this role because it matches my strengths and gives me room to grow."
            ),
            "professional": (
                "Thank you for the question. I bring a structured work style, clear communication, and strong follow-through. "
                "In recent projects, I improved coordination by organizing tasks and timelines, which helped the team deliver consistently. "
                "For example, in one project with a tight deadline, I created a simple status workflow, clarified ownership, and flagged blockers early. "
                "As a result, the team reduced rework and completed key deliverables on time. "
                "I am interested in this role because it aligns with my strengths in execution, collaboration, and steady problem-solving."
            ),
            "friendly": (
                "Sure. I am someone who enjoys staying organized and making teamwork easier. "
                "I like turning messy tasks into clear steps and supporting people around me. "
                "I am interested in this role because it feels like a place where I can contribute and keep learning."
            ),
            "detailed": (
                "I would describe myself as organized, thoughtful, and consistent under pressure. "
                "In recent team assignments, I usually took responsibility for planning priorities, tracking progress, and keeping communication clear. "
                "That helped reduce confusion and improved delivery speed. "
                "In one example, I mapped tasks into weekly milestones, set checkpoints with teammates, and proactively resolved dependencies before deadlines became risky. "
                "This approach improved team visibility and reduced last-minute stress. "
                "I am now looking for a role where I can apply these strengths in a professional environment while continuing to develop my skills and deliver measurable impact."
            ),
        }
    elif "challenge" in q or "handled it" in q:
        base = {
            "simple": (
                "A challenge I faced was managing many tasks with the same deadline. "
                "I made a priority list, broke work into steps, and checked in with my team. "
                "We finished on time with good quality."
            ),
            "professional": (
                "One challenge I faced was balancing multiple high-priority tasks in a short timeline. "
                "I clarified priorities with stakeholders, created a step-by-step plan, and communicated progress early. "
                "I also grouped related work into focused blocks and addressed the highest-risk items first. "
                "As a result, we met the deadline, maintained quality standards, and avoided last-minute issues."
            ),
            "friendly": (
                "I once had several urgent tasks all at once, which was stressful at first. "
                "I paused, prioritized what mattered most, and asked quick clarifying questions. "
                "That helped me stay calm and get everything done on time."
            ),
            "detailed": (
                "A significant challenge was handling overlapping deadlines across several tasks. "
                "I first identified critical deliverables, then built a realistic timeline and shared it with teammates to align expectations. "
                "I also sent short progress updates to prevent surprises. "
                "When a dependency changed unexpectedly, I re-prioritized the plan and communicated the updated timeline immediately. "
                "This approach helped us deliver on time, reduced last-minute errors, and improved team confidence in our process."
            ),
        }
    else:
        base = {
            "simple": (
                "My approach is to stay clear, organized, and focused on results. "
                "I break problems into steps, communicate early, and complete tasks carefully."
            ),
            "professional": (
                "My approach is to combine structured planning with clear communication. "
                "I define priorities, execute consistently, and measure outcomes to improve future performance. "
                "When priorities shift, I adapt quickly by re-scoping tasks and keeping stakeholders informed."
            ),
            "friendly": (
                "I like to keep things practical: understand the goal, make a simple plan, and communicate along the way. "
                "That helps me stay steady and produce strong results."
            ),
            "detailed": (
                "I typically start by clarifying goals and constraints, then translate them into actionable steps with timelines. "
                "During execution, I monitor progress and communicate proactively so issues are solved early. "
                "I also review results after completion to capture lessons learned and improve future workflows. "
                "This helps maintain quality while meeting deadlines and building long-term reliability."
            ),
        }

    sample = base.get(tone, base["professional"])
    return _expand_to_length(sample, length)


def render_sample_answer_tool(question, key_prefix):
    st.markdown("**AI-generated example answer**")
    st.caption("Generate a stronger sample response and compare where it adds context, action, or result.")

    tone = st.selectbox(
        "Choose answer tone",
        ["Simple", "Professional", "Friendly", "Detailed"],
        key=f"{key_prefix}_tone",
    )
    length = st.selectbox(
        "Choose response length",
        ["Short", "Medium", "Long"],
        index=2,
        key=f"{key_prefix}_length",
    )
    tone_key = tone.lower()

    if st.button("Show me a strong example answer", key=f"{key_prefix}_example_btn"):
        sample = generate_sample_answer(question, tone_key, length)
        st.markdown(f"**Example Answer ({tone}, {length})**")
        st.markdown(f'<div class="tp-highlight-box">{sample}</div>', unsafe_allow_html=True)
        st.caption("Structure used: Context → Action → Result")


def render_pre_interview_checklist():
    st.markdown(
        """
        <style>
        .pf-shell {
          max-width: 1180px;
          margin: 0 auto;
          padding: 8px 22px 40px;
        }
        .pf-header {
          margin-bottom: 24px;
        }
        .pf-kicker {
          margin: 0 0 8px;
          color: #3A6EA5;
          text-transform: uppercase;
          letter-spacing: 0.08em;
          font-size: 12px;
          font-weight: 700;
        }
        .pf-title {
          margin: 0 0 10px;
          color: #172B45;
          font-size: 40px;
          line-height: 1.08;
          letter-spacing: -0.03em;
        }
        .pf-lead {
          margin: 0;
          color: #52606D;
          font-size: 17px;
          line-height: 1.7;
          max-width: 760px;
        }
        .pf-progress-card {
          background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%);
          border: 1px solid #E4EBF3;
          border-radius: 18px;
          padding: 18px 20px;
          margin-bottom: 24px;
          box-shadow: 0 14px 36px rgba(31, 53, 82, 0.06);
        }
        .pf-progress-label {
          margin: 0 0 8px;
          color: #172B45;
          font-size: 15px;
          font-weight: 700;
        }
        .pf-card {
          background: #FFFFFF;
          border: 1px solid #E4EBF3;
          border-radius: 20px;
          padding: 22px;
          box-shadow: 0 14px 36px rgba(31, 53, 82, 0.05);
          margin-bottom: 18px;
        }
        .pf-card-header {
          display: flex;
          justify-content: space-between;
          gap: 16px;
          align-items: start;
          margin-bottom: 10px;
        }
        .pf-card-title {
          margin: 0;
          color: #172B45;
          font-size: 26px;
          line-height: 1.15;
        }
        .pf-card-subtitle {
          margin: 6px 0 0;
          color: #6A7785;
          font-size: 14px;
          line-height: 1.45;
        }
        .pf-chip {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          white-space: nowrap;
          border-radius: 999px;
          padding: 8px 12px;
          background: #EFF5FB;
          color: #2F5F92;
          font-size: 12px;
          font-weight: 700;
        }
        .pf-divider {
          height: 1px;
          background: #E9EEF5;
          margin: 12px 0 14px;
        }
        .pf-subcard {
          background: #F8FBFF;
          border: 1px solid #E4EBF3;
          border-radius: 16px;
          padding: 18px;
          height: 100%;
        }
        .pf-subcard-title {
          margin: 0 0 8px;
          color: #172B45;
          font-size: 16px;
          font-weight: 700;
        }
        .pf-subcard-text {
          margin: 0;
          color: #52606D;
          font-size: 14px;
          line-height: 1.65;
        }
        .pf-example-label {
          display: inline-flex;
          align-items: center;
          border-radius: 999px;
          background: #FFF7E7;
          color: #9B6B00;
          padding: 6px 10px;
          font-size: 12px;
          font-weight: 700;
          margin-bottom: 10px;
        }
        .pf-action-note {
          background: #F7FAFC;
          border: 1px solid #E4EBF3;
          border-radius: 16px;
          padding: 16px 18px;
          margin-top: 12px;
        }
        .pf-action-note h4 {
          margin: 0 0 8px;
          color: #172B45;
          font-size: 16px;
        }
        .pf-action-note p {
          margin: 0;
          color: #52606D;
          line-height: 1.65;
          font-size: 14px;
        }
        .pf-ready {
          margin-top: 12px;
          background: #EEF8F1;
          border: 1px solid #CDE7D5;
          border-radius: 16px;
          padding: 16px 18px;
          color: #1F5A36;
          font-weight: 700;
        }
        @media (max-width: 900px) {
          .pf-shell {
            padding: 8px 14px 32px;
          }
          .pf-title {
            font-size: 32px;
          }
          .pf-card-header {
            flex-direction: column;
          }
        }
        </style>
        <div class="pf-shell">
          <div class="pf-header">
            <p class="pf-kicker">Preparation Framework</p>
            <h1 class="pf-title">Prepare in stages so the interview feels clearer and less overwhelming.</h1>
            <p class="pf-lead">This framework turns interview preparation into smaller, more predictable steps. Use it as a structured module rather than a last-minute checklist.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    week_checks = [
        st.session_state.get("wk_review_jd", False),
        st.session_state.get("wk_research_company", False),
        st.session_state.get("wk_star_stories", False),
        st.session_state.get("wk_tell_me", False),
        st.session_state.get("wk_time_timezone", False),
    ]
    day_checks = [
        st.session_state.get("d1_test_tech", False),
        st.session_state.get("d1_charge_devices", False),
        st.session_state.get("d1_print_resume", False),
        st.session_state.get("d1_outfit", False),
        st.session_state.get("d1_location_link", False),
    ]
    hour_checks = [
        st.session_state.get("h1_eat", False),
        st.session_state.get("h1_bathroom", False),
        st.session_state.get("h1_phone_silent", False),
        st.session_state.get("h1_lighting", False),
        st.session_state.get("h1_background", False),
        st.session_state.get("h1_close_tabs", False),
    ]
    ten_checks = [
        st.session_state.get("m10_open_link", False),
        st.session_state.get("m10_first_sentence", False),
        st.session_state.get("m10_breaths", False),
        st.session_state.get("m10_pause_reminder", False),
    ]
    progress_total = len(week_checks) + len(day_checks) + len(hour_checks) + len(ten_checks)
    progress_done = sum(week_checks + day_checks + hour_checks + ten_checks)

    st.markdown('<div class="pf-shell">', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="pf-progress-card">
          <p class="pf-progress-label">Checklist progress</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(progress_done / progress_total if progress_total else 0)
    st.caption(f"{progress_done} of {progress_total} preparation steps completed")

    st.markdown('<div class="pf-card">', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="pf-card-header">
          <div>
            <h3 class="pf-card-title">1 Week Before</h3>
            <p class="pf-card-subtitle">Build structure early so the interview feels less unpredictable.</p>
          </div>
          <div class="pf-chip">Preparation Mode</div>
        </div>
        <div class="pf-divider"></div>
        """,
        unsafe_allow_html=True,
    )
    st.checkbox("Review job description", key="wk_review_jd")
    st.checkbox("Research company", key="wk_research_company")
    st.checkbox("Prepare 3 STAR stories", key="wk_star_stories")
    st.checkbox("Practice “Tell me about yourself”", key="wk_tell_me")
    st.checkbox("Confirm interview time and timezone", key="wk_time_timezone")

    opt_col_1, opt_col_2 = st.columns(2)
    with opt_col_1:
        show_examples = st.checkbox("Show example answer", key="wk_show_examples")
    with opt_col_2:
        need_help = st.checkbox("Open answer builder", key="wk_need_help")

    if show_examples or need_help:
        detail_col_1, detail_col_2 = st.columns(2, gap="large")
        with detail_col_1:
            if show_examples:
                st.markdown(
                    """
                    <div class="pf-subcard">
                      <div class="pf-example-label">Example Answer</div>
                      <p class="pf-subcard-text">
                        <strong>Situation:</strong> Our team was missing internal deadlines.<br>
                        <strong>Task:</strong> I needed to improve coordination and reduce confusion.<br>
                        <strong>Action:</strong> I built a shared tracker and started short daily check-ins.<br>
                        <strong>Result:</strong> On-time delivery improved by 30 percent.
                      </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        with detail_col_2:
            if need_help:
                st.markdown(
                    """
                    <div class="pf-subcard">
                      <h4 class="pf-subcard-title">Answer Builder</h4>
                      <p class="pf-subcard-text">
                        1 sentence for context.<br>
                        2 sentences for what you did.<br>
                        1 sentence for the outcome or measurable result.
                      </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="pf-card">', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="pf-card-header">
          <div>
            <h3 class="pf-card-title">1 Day Before</h3>
            <p class="pf-card-subtitle">Reduce avoidable stress by checking logistics before the day starts.</p>
          </div>
          <div class="pf-chip">Reduce Uncertainty</div>
        </div>
        <div class="pf-divider"></div>
        """,
        unsafe_allow_html=True,
    )
    st.checkbox("Test tech setup", key="d1_test_tech")
    st.checkbox("Charge devices", key="d1_charge_devices")
    st.checkbox("Print resume", key="d1_print_resume")
    st.checkbox("Choose comfortable outfit", key="d1_outfit")
    st.checkbox("Confirm location or meeting link", key="d1_location_link")

    if st.button("Preview interview flow", key="preview_flow"):
        st.markdown(
            """
            <div class="pf-action-note">
              <h4>Likely interview flow</h4>
              <p>
                1. Greeting and introductions<br>
                2. Small talk and role overview<br>
                3. Background questions<br>
                4. Behavioral questions using STAR style<br>
                5. Your questions to the interviewer<br>
                6. Wrap-up and next steps
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="pf-card">', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="pf-card-header">
          <div>
            <h3 class="pf-card-title">1 Hour Before</h3>
            <p class="pf-card-subtitle">Support your body, environment, and attention before you begin.</p>
          </div>
          <div class="pf-chip">Body and Environment</div>
        </div>
        <div class="pf-divider"></div>
        """,
        unsafe_allow_html=True,
    )
    st.checkbox("Eat something light", key="h1_eat")
    st.checkbox("Bathroom break", key="h1_bathroom")
    st.checkbox("Set phone to silent", key="h1_phone_silent")
    st.checkbox("Adjust lighting", key="h1_lighting")
    st.checkbox("Check background", key="h1_background")
    st.checkbox("Close unnecessary tabs", key="h1_close_tabs")

    act_col_1, act_col_2 = st.columns(2, gap="large")
    with act_col_1:
        if st.button("2-Minute Breathing Exercise", key="breathing_btn", use_container_width=True):
            st.markdown(
                """
                <div class="pf-action-note">
                  <h4>2-minute breathing pattern</h4>
                  <p>
                    Inhale for 4 seconds.<br>
                    Hold for 4 seconds.<br>
                    Exhale for 6 seconds.<br>
                    Repeat for 6 to 8 cycles.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with act_col_2:
        if st.button("Confidence Script", key="confidence_btn", use_container_width=True):
            st.markdown(
                """
                <div class="pf-action-note">
                  <h4>Confidence script</h4>
                  <p>
                    I am prepared enough for this conversation.
                    I can pause, think, and answer clearly.
                    I do not need to be perfect.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="pf-card">', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="pf-card-header">
          <div>
            <h3 class="pf-card-title">10 Minutes Before</h3>
            <p class="pf-card-subtitle">Shift into calm mode and make the first few minutes easier.</p>
          </div>
          <div class="pf-chip">Calm Mode</div>
        </div>
        <div class="pf-divider"></div>
        """,
        unsafe_allow_html=True,
    )
    final_col_1, final_col_2 = st.columns(2, gap="large")
    with final_col_1:
        st.checkbox("Open meeting link early", key="m10_open_link")
        st.checkbox("Review first sentence", key="m10_first_sentence")
    with final_col_2:
        st.checkbox("Take 3 slow breaths", key="m10_breaths")
        st.checkbox("Remind yourself: “It’s okay to pause.”", key="m10_pause_reminder")
    st.markdown("</div>", unsafe_allow_html=True)

    week_checks = [
        st.session_state.get("wk_review_jd", False),
        st.session_state.get("wk_research_company", False),
        st.session_state.get("wk_star_stories", False),
        st.session_state.get("wk_tell_me", False),
        st.session_state.get("wk_time_timezone", False),
    ]
    day_checks = [
        st.session_state.get("d1_test_tech", False),
        st.session_state.get("d1_charge_devices", False),
        st.session_state.get("d1_print_resume", False),
        st.session_state.get("d1_outfit", False),
        st.session_state.get("d1_location_link", False),
    ]
    hour_checks = [
        st.session_state.get("h1_eat", False),
        st.session_state.get("h1_bathroom", False),
        st.session_state.get("h1_phone_silent", False),
        st.session_state.get("h1_lighting", False),
        st.session_state.get("h1_background", False),
        st.session_state.get("h1_close_tabs", False),
    ]
    ten_checks = [
        st.session_state.get("m10_open_link", False),
        st.session_state.get("m10_first_sentence", False),
        st.session_state.get("m10_breaths", False),
        st.session_state.get("m10_pause_reminder", False),
    ]
    all_done = all(week_checks + day_checks + hour_checks + ten_checks)
    progress_done = sum(week_checks + day_checks + hour_checks + ten_checks)
    st.progress(progress_done / progress_total if progress_total else 0)
    st.caption(f"{progress_done} of {progress_total} preparation steps completed")

    if all_done:
        st.markdown('<div class="pf-ready">You are prepared.</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def analyze_attire():
    st.write("Select what applies to your current outfit:")
    options = st.multiselect(
        "Attire checklist",
        [
            "Solid or low-pattern top",
            "Neutral/professional colors",
            "No distracting logos/text",
            "Grooming complete (hair/face neat)",
            "Good contrast with background",
            "Minimal noisy accessories",
        ],
    )

    score = int((len(options) / 6) * 100)
    st.metric("Attire Readiness", f"{score}/100")

    if score >= 80:
        st.success("Attire looks interview-ready.")
    elif score >= 50:
        st.info("Good baseline. Improve 1-2 items for a cleaner professional look.")
    else:
        st.warning("Make a few quick adjustments before interview.")

    missing = {
        "Solid or low-pattern top": "Switch to simpler patterns to reduce visual distraction.",
        "Neutral/professional colors": "Choose navy, black, gray, or earth tones.",
        "No distracting logos/text": "Avoid visible text/logos on camera.",
        "Grooming complete (hair/face neat)": "Quick grooming pass improves first impression.",
        "Good contrast with background": "Use clothing color that does not blend into background.",
        "Minimal noisy accessories": "Remove jingling jewelry or bright reflective items.",
    }

    st.write("Recommended changes:")
    for k, v in missing.items():
        if k not in options:
            st.write(f"- {v}")


def analyze_nonverbal_video(file_bytes, filename):
    try:
        import cv2
    except Exception:
        return None, "OpenCV missing. Run: python3 -m pip install --user opencv-python-headless"

    ext = Path(filename).suffix.lower() or ".mp4"
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / ("video" + ext)
        path.write_bytes(file_bytes)

        cap = cv2.VideoCapture(str(path))
        if not cap.isOpened():
            return None, "Could not open video file."

        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_smile.xml")

        total = 0
        face_frames = 0
        centered_frames = 0
        smile_frames = 0
        face_brightness_vals = []
        frame_brightness_vals = []
        face_center_y_ratio_vals = []
        bg_clutter_vals = []

        step = 5
        idx = 0
        max_frames = 250

        while cap.isOpened() and total < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            if idx % step != 0:
                idx += 1
                continue

            idx += 1
            total += 1

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frame_brightness_vals.append(float(gray.mean()))
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

            if len(faces) == 0:
                continue

            face_frames += 1
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])

            h_img, w_img = gray.shape
            cx = x + w / 2.0
            cy = y + h / 2.0
            face_center_y_ratio_vals.append(cy / h_img)
            if abs(cx - (w_img / 2.0)) <= (w_img * 0.2) and abs(cy - (h_img / 2.0)) <= (h_img * 0.2):
                centered_frames += 1

            roi = gray[y : y + h, x : x + w]
            if roi.size > 0:
                face_brightness_vals.append(float(roi.mean()))

            smiles = smile_cascade.detectMultiScale(roi, scaleFactor=1.7, minNeighbors=20, minSize=(25, 25))
            if len(smiles) > 0:
                smile_frames += 1

            # Background clutter heuristic: edge density outside face region.
            edges = cv2.Canny(gray, 80, 160)
            bg_mask = gray.copy()
            bg_mask[:] = 255
            cv2.rectangle(bg_mask, (x, y), (x + w, y + h), 0, -1)
            bg_edges = cv2.bitwise_and(edges, edges, mask=bg_mask)
            denom = max(1, cv2.countNonZero(bg_mask))
            bg_clutter_vals.append(float(cv2.countNonZero(bg_edges)) / float(denom))

        cap.release()

    if total == 0:
        return None, "No frames were read from the video."

    face_presence = int((face_frames / total) * 100)
    centered_ratio = int((centered_frames / face_frames) * 100) if face_frames else 0
    smile_ratio = int((smile_frames / face_frames) * 100) if face_frames else 0

    eye_contact_proxy = centered_ratio
    avg_face_brightness = int(sum(face_brightness_vals) / len(face_brightness_vals)) if face_brightness_vals else int(
        sum(frame_brightness_vals) / len(frame_brightness_vals)
    )
    avg_face_y_ratio = (
        float(sum(face_center_y_ratio_vals) / len(face_center_y_ratio_vals)) if face_center_y_ratio_vals else 0.5
    )
    avg_bg_clutter = float(sum(bg_clutter_vals) / len(bg_clutter_vals)) if bg_clutter_vals else 0.0

    if avg_face_brightness < 90:
        lighting_status = "too_dark"
    elif avg_face_brightness > 190:
        lighting_status = "too_bright"
    else:
        lighting_status = "good"

    if avg_face_y_ratio < 0.40:
        camera_position_status = "too_low"
    elif avg_face_y_ratio > 0.62:
        camera_position_status = "too_high"
    else:
        camera_position_status = "good"

    background_status = "cluttered" if avg_bg_clutter > 0.08 else "clean"

    if smile_ratio >= 20:
        expression = "Warm/positive"
    elif smile_ratio >= 8:
        expression = "Neutral-positive"
    else:
        expression = "Mostly neutral"

    return {
        "frames_sampled": total,
        "face_presence": face_presence,
        "camera_facing": centered_ratio,
        "eye_contact_proxy": eye_contact_proxy,
        "smile_ratio": smile_ratio,
        "expression_label": expression,
        "face_brightness": avg_face_brightness,
        "lighting_status": lighting_status,
        "face_vertical_ratio": round(avg_face_y_ratio, 2),
        "camera_position_status": camera_position_status,
        "background_clutter": round(avg_bg_clutter, 3),
        "background_status": background_status,
    }, None


st.divider()


def render_text_practice_page():
    st.markdown(
        """
        <style>
        .tp-shell {
          max-width: 1180px;
          margin: 0 auto;
          padding: 10px 22px 44px;
        }
        .tp-header {
          margin-bottom: 22px;
        }
        .tp-kicker {
          margin: 0 0 8px;
          color: #3A6EA5;
          text-transform: uppercase;
          letter-spacing: 0.08em;
          font-size: 12px;
          font-weight: 700;
        }
        .tp-title {
          margin: 0 0 10px;
          color: #172B45;
          font-size: 40px;
          line-height: 1.08;
          letter-spacing: -0.03em;
        }
        .tp-lead {
          margin: 0;
          color: #52606D;
          font-size: 17px;
          line-height: 1.7;
          max-width: 760px;
        }
        .tp-grid {
          display: grid;
          grid-template-columns: 1.05fr 0.95fr;
          gap: 18px;
          margin-bottom: 18px;
        }
        .tp-card {
          background: #FFFFFF;
          border: 1px solid #E4EBF3;
          border-radius: 20px;
          padding: 22px;
          box-shadow: 0 14px 36px rgba(31, 53, 82, 0.05);
          margin-bottom: 18px;
        }
        .tp-step-label {
          margin: 0 0 8px;
          color: #3A6EA5;
          text-transform: uppercase;
          letter-spacing: 0.08em;
          font-size: 12px;
          font-weight: 700;
        }
        .tp-card-title {
          margin: 0 0 10px;
          color: #172B45;
          font-size: 24px;
          line-height: 1.15;
        }
        .tp-card-text {
          margin: 0;
          color: #52606D;
          line-height: 1.65;
          font-size: 15px;
        }
        .tp-highlight-box {
          margin-top: 10px;
          padding: 16px 18px;
          border-radius: 16px;
          background: #F8FBFF;
          border: 1px solid #E4EBF3;
          color: #23364A;
          line-height: 1.7;
        }
        .tp-inline-note {
          margin-top: 12px;
          padding: 14px 16px;
          border-radius: 14px;
          background: #F7FAFC;
          border: 1px solid #E4EBF3;
          color: #52606D;
          font-size: 14px;
          line-height: 1.6;
        }
        @media (max-width: 980px) {
          .tp-shell {
            padding: 10px 14px 34px;
          }
          .tp-grid {
            grid-template-columns: 1fr;
          }
          .tp-title {
            font-size: 32px;
          }
        }
        </style>
        <div class="tp-shell">
          <div class="tp-header">
            <p class="tp-kicker">Practice Lab</p>
            <h1 class="tp-title">Practice one answer at a time and improve with detailed feedback.</h1>
            <p class="tp-lead">This workspace is designed to guide users through one structured flow: choose a question, write an answer, review personalized feedback, compare it with a stronger version, and improve it with a template.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="tp-shell">', unsafe_allow_html=True)
    st.markdown('<div class="tp-grid">', unsafe_allow_html=True)
    left_col, right_col = st.columns([1.05, 0.95], gap="large")
    with left_col:
        st.markdown('<div class="tp-card">', unsafe_allow_html=True)
        st.markdown('<p class="tp-step-label">Step 1</p><h3 class="tp-card-title">Choose an interview question</h3>', unsafe_allow_html=True)
        q1 = st.selectbox("Question", QUESTION_OPTIONS, key="tp_question")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="tp-card">', unsafe_allow_html=True)
        st.markdown('<p class="tp-step-label">Step 2</p><h3 class="tp-card-title">Write your answer</h3><p class="tp-card-text">Aim for a clear answer with context, action, and result. One real example is usually stronger than a general statement.</p>', unsafe_allow_html=True)
        a1 = st.text_area("Type your answer", key="tp_answer", height=220, label_visibility="collapsed", placeholder="Write your answer here...")
        if st.button("Get detailed feedback", key="tp_feedback_btn", type="primary", use_container_width=True):
            if a1.strip():
                q1_clean = normalize_question_label(q1)
                st.session_state["tab1_answered"] = True
                st.session_state["tab1_question"] = q1
                st.session_state["tab1_question_clean"] = q1_clean
                st.session_state["tab1_answer_text"] = a1.strip()
                st.session_state["tab1_feedback"] = analyze_answer_detailed(q1_clean, a1.strip())
            else:
                st.warning("Please type an answer first.")
        st.markdown("</div>", unsafe_allow_html=True)
    with right_col:
        st.markdown('<div class="tp-card">', unsafe_allow_html=True)
        st.markdown('<p class="tp-step-label">What strong answers usually include</p><h3 class="tp-card-title">Use this as your internal checklist</h3>', unsafe_allow_html=True)
        st.write("- A direct first sentence that answers the question")
        st.write("- One concrete example instead of broad traits")
        st.write("- Clear action words like built, led, improved, or organized")
        st.write("- A result sentence that explains your impact")
        st.markdown('<div class="tp-inline-note">If your answer feels vague, do not start over. Keep the same story and add more context, action, and result.</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.get("tab1_feedback"):
        render_feedback(st.session_state["tab1_feedback"])

        compare_col, template_col = st.columns(2, gap="large")
        with compare_col:
            st.markdown('<div class="tp-card">', unsafe_allow_html=True)
            st.markdown('<p class="tp-step-label">Step 4</p><h3 class="tp-card-title">Compare with a stronger example</h3><p class="tp-card-text">Generate a sample answer in different tones, then compare it with your own answer. Notice where the example adds structure, detail, or a clearer result.</p>', unsafe_allow_html=True)
            render_sample_answer_tool(st.session_state.get("tab1_question", q1), "tab1")
            st.markdown("</div>", unsafe_allow_html=True)
        with template_col:
            st.markdown('<div class="tp-card">', unsafe_allow_html=True)
            st.markdown('<p class="tp-step-label">Step 5</p><h3 class="tp-card-title">Improve using a guided template</h3><p class="tp-card-text">Use the builder below to turn a hard question into a more structured answer draft.</p>', unsafe_allow_html=True)
            render_tricky_question_builder()
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def render_video_voice_page():
    q2 = st.selectbox("Interview question", QUESTION_OPTIONS, key="q2")
    q2_clean = normalize_question_label(q2)
    uploaded = st.file_uploader(
        "Upload recording (.mp4, .mov, .webm, .wav, .mp3, .m4a)",
        type=["mp4", "mov", "webm", "mkv", "avi", "wav", "mp3", "m4a", "aac", "ogg", "flac"],
    )

    if st.button("Analyze recording", type="primary"):
        if uploaded is None:
            st.warning("Please upload a recording first.")
        else:
            try:
                with st.spinner("Transcribing locally..."):
                    transcript = transcribe_local(uploaded.getvalue(), uploaded.name)
                if not transcript:
                    st.error("No speech detected.")
                else:
                    st.subheader("Transcript")
                    st.write(transcript)
                    st.write(f"Question: **{q2_clean}**")
                    rubric = analyze_answer_rubric(transcript, q2_clean)
                    render_rubric_feedback(rubric)
                    st.session_state["tab2_answered"] = True
                    st.session_state["tab2_question"] = q2
            except Exception:
                st.error("Local transcription failed on this file format.")
                st.info("Try .m4a or .wav, or paste transcript manually below.")
                manual = st.text_area("Paste transcript", height=150)
                if manual.strip():
                    rubric = analyze_answer_rubric(manual.strip(), q2_clean)
                    render_rubric_feedback(rubric)
                    st.session_state["tab2_answered"] = True
                    st.session_state["tab2_question"] = q2
    if st.session_state.get("tab2_answered"):
        render_sample_answer_tool(st.session_state.get("tab2_question", q2), "tab2")


def render_attire_nonverbal_page():
    st.subheader("Attire Coaching")
    analyze_attire()

    st.subheader("Facial Expression + Camera Facing")
    emotion_friendly_mode = st.toggle("Emotion-Friendly Feedback Mode", value=True)
    st.write("Upload a short interview clip (10-60s) for nonverbal metrics.")
    clip = st.file_uploader(
        "Upload video for nonverbal analysis",
        type=["mp4", "mov", "webm", "mkv", "avi"],
        key="nonverbal_clip",
    )

    if st.button("Analyze nonverbal cues"):
        if clip is None:
            st.warning("Please upload a video clip first.")
        else:
            with st.spinner("Analyzing facial and camera-facing cues..."):
                result, err = analyze_nonverbal_video(clip.getvalue(), clip.name)

            if err:
                st.error(err)
            else:
                st.metric("Face visible", f"{result['face_presence']}%")
                st.metric("Camera facing", f"{result['camera_facing']}%")
                st.metric("Eye-contact proxy", f"{result['eye_contact_proxy']}%")
                st.metric("Smile ratio", f"{result['smile_ratio']}%")
                st.write(f"Facial expression trend: **{result['expression_label']}**")
                st.subheader("Lighting + Camera Position Checker")
                st.write(f"Face brightness: **{result['face_brightness']}** (0-255)")
                st.write(f"Camera vertical ratio: **{result['face_vertical_ratio']}**")
                st.write(f"Background clutter score: **{result['background_clutter']}**")

                for msg in lighting_camera_messages(result, emotion_friendly_mode):
                    st.write(f"- {msg}")

                st.write("Coaching tips:")
                for tip in nonverbal_tips(result, emotion_friendly_mode):
                    st.write(f"- {tip}")


def render_support_resources_page():
    st.subheader("Support Resources")
    st.write("Use these supports to make interview preparation more manageable.")
    st.write("- Request interview format details in advance (time, platform, number of interviewers).")
    st.write("- Ask for written questions or extra processing time when needed.")
    st.write("- Use your Preparation Framework checklist before each interview.")
    st.write("- Practice one question at a time and review your own pace, not perfection.")
    st.write("- Save your strongest sample answers and reuse their structure.")


render_minimal_header()

current_page = st.session_state.get("current_page", "home")
current_slug = PAGE_TO_SLUG.get(current_page, "home")
route_param = st.query_params.get("route", "home")
if isinstance(route_param, list):
    route_param = route_param[0] if route_param else "home"
if str(route_param).strip().strip("/") != current_slug:
    st.query_params["route"] = current_slug

if current_page == "home":
    render_landing_page()
elif current_page == "preparation":
    render_pre_interview_checklist()
elif current_page == "text_practice":
    render_text_practice_page()
elif current_page == "video_voice":
    render_video_voice_page()
elif current_page == "attire_nonverbal":
    render_attire_nonverbal_page()
elif current_page == "resume_analyzer":
    render_resume_analyzer()
elif current_page == "support_resources":
    render_support_resources_page()
else:
    render_landing_page()
