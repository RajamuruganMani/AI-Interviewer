from datetime import datetime
from pathlib import Path

import streamlit as st

from components.styles import inject_global_styles
from utils.session import reset_interview_state


ASSET_DIR = Path(__file__).resolve().parent.parent / "assets" / "css"


def open_dashboard() -> None:
    if not st.session_state.get("auth_user") and not st.session_state.get("demo_access"):
        st.session_state.auth_page = True
        st.rerun()
        return
    st.session_state.auth_page = False
    if "screen" not in st.session_state:
        st.session_state.screen = "setup"
    st.switch_page("pages/dashboard.py")


def open_demo() -> None:
    reset_interview_state(st.session_state)
    st.session_state.pop("auth_user", None)
    st.session_state.demo_access = True
    st.session_state.auth_page = False
    st.switch_page("pages/dashboard.py")


def icon(name: str) -> str:
    icons = {
        "document": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h7l4 4v14H7z"/><path d="M14 3v5h5M10 12h5M10 16h5"/></svg>',
        "briefcase": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="12" rx="2"/><path d="M9 7V5h6v2M3 12h18M10 12v2h4v-2"/></svg>',
        "video": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/></svg>',
        "chat": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/></svg>',
        "chart": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>',
        "roadmap": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="6" cy="17" r="2"/><circle cx="18" cy="7" r="2"/><path d="M8 17h3a3 3 0 0 0 3-3V12a3 3 0 0 1 3-3h1"/></svg>',
        "upload": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 16V4M7 9l5-5 5 5"/><path d="M5 16v4h14v-4"/></svg>',
        "profile": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="3"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/></svg>',
        "report": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v18H6zM9 15l2-2 2 2 3-5M9 17h6"/></svg>',
        "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/></svg>',
        "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="m14 14 6 6M7 10h6M10 7v6"/></svg>',
    }
    return icons[name]


def render() -> None:
    inject_global_styles()
    css = (ASSET_DIR / "landing.css").read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="landing-page">', unsafe_allow_html=True)

    st.markdown(
        """
        <header class="lp-header" aria-label="Main navigation">
          <div class="lp-nav">
            <a class="lp-brand" href="#home" aria-label="AI Interviewer home">
              <span class="lp-logo" aria-hidden="true"><span></span><span></span></span>
              <span>AI Interviewer</span>
            </a>
            <nav class="lp-desktop-nav" aria-label="Primary">
              <a href="#home">Home</a>
              <a href="#how-it-works">How It Works</a>
              <a href="#features">Features</a>
              <a href="#interview-modes">Interview Modes</a>
              <a href="#faq">FAQs</a>
            </nav>
            <details class="lp-mobile-menu">
              <summary aria-label="Open navigation menu"><span></span><span></span><span></span></summary>
              <nav aria-label="Mobile primary">
                <a href="#home">Home</a><a href="#how-it-works">How It Works</a>
                <a href="#features">Features</a><a href="#interview-modes">Interview Modes</a><a href="#faq">FAQs</a>
              </nav>
            </details>
          </div>
        </header>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="landing_actions"):
        hspacer, login_col, demo_col = st.columns([10, 1.4, 1])
        with hspacer:
            st.markdown('<span class="lp-header-spacer"></span>', unsafe_allow_html=True)
        with login_col:
            if st.button(
                "Dashboard" if st.session_state.get("auth_user") or st.session_state.get("demo_access") else "Log in",
                key="header_dashboard",
                type="primary",
                use_container_width=True,
            ):
                open_dashboard()
        with demo_col:
            if st.button("Try Demo", key="header_demo", use_container_width=True):
                open_demo()

    st.markdown('<main id="home">', unsafe_allow_html=True)
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        st.markdown(
            """
            <section class="lp-hero-copy">
              <div class="lp-eyebrow">AI-POWERED INTERVIEW PREPARATION</div>
              <h1>Your next <span>interview</span> starts here.</h1>
              <p>Prepare smarter, interview with confidence, and discover your potential. Practise personalised mock interviews powered by AI, receive actionable feedback, and build the skills that matter for your next career opportunity.</p>
            </section>
            """,
            unsafe_allow_html=True,
        )
        ca, cb = st.columns([1, 1])
        with ca:
            if st.button("Start your mock interview →", key="hero_primary", type="primary", use_container_width=True):
                open_dashboard()
        with cb:
            if st.button("Take a Demo →", key="hero_demo", use_container_width=True):
                open_demo()
        st.markdown(
            """
            <div class="lp-hero-highlights">
              <span>Resume-based questions</span><span>Text and video interviews</span><span>Personalised feedback</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="lp-product-preview" aria-label="Illustrative interview dashboard preview">
              <div class="lp-window-bar"><span></span><span></span><span></span><strong>Mock interview</strong></div>
              <div class="lp-preview-body">
                <div class="lp-preview-top"><div><small>Target role</small><strong>Software Engineer</strong></div><div class="lp-mini-progress"><span></span></div></div>
                <div class="lp-avatar-panel"><div class="lp-avatar"><span></span></div><div><small>AI Interviewer</small><strong>Question 3 of 5</strong></div></div>
                <div class="lp-question">“Can you explain a challenging project you have worked on and how you approached solving the problem?”</div>
                <div class="lp-response"><span>Your response</span><p>I started by understanding the requirements, then...</p></div>
                <div class="lp-preview-footer"><span><i></i> 04:32</span><span>Example interface</span></div>
              </div>
              <aside class="lp-floating-score"><strong>Illustrative score</strong><div><b>85</b><span>/100</span></div><small>Overall score</small></aside>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <section class="lp-highlight-strip" aria-label="Key capabilities">
          <div><span>01</span><strong>5-Minute Mock Interviews</strong></div>
          <div><span>02</span><strong>Resume-Based Questions</strong></div>
          <div><span>03</span><strong>Text & Video Modes</strong></div>
          <div><span>04</span><strong>Personalised AI Feedback</strong></div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <section class="lp-section" id="how-it-works">
          <div class="lp-section-heading"><div class="lp-eyebrow">HOW IT WORKS</div><h2>From preparation to confidence, in four simple steps.</h2><p>Everything you need to prepare for your next interview, without the complexity.</p></div>
          <div class="lp-process">
            <article><div class="lp-step-icon">{icon("profile")}</div><span>01</span><h3>Set Up Your Profile</h3><p>Enter your name and choose the job role you are preparing for.</p></article>
            <article><div class="lp-step-icon">{icon("upload")}</div><span>02</span><h3>Upload Your Resume</h3><p>Upload your resume and let AI understand your experience and skills.</p></article>
            <article><div class="lp-step-icon">{icon("chat")}</div><span>03</span><h3>Take Your Interview</h3><p>Choose text or video and answer personalised, role-specific questions.</p></article>
            <article><div class="lp-step-icon">{icon("report")}</div><span>04</span><h3>Get Your Results</h3><p>Receive a score, detailed feedback, skill gaps, and improvement guidance.</p></article>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <section class="lp-section lp-section-tinted" id="features">
          <div class="lp-section-heading"><div class="lp-eyebrow">CORE FEATURES</div><h2>Everything you need to interview better.</h2><p>Intelligent tools designed to help you identify your strengths, improve your weaknesses, and prepare for real interview situations.</p></div>
          <div class="lp-feature-grid">
            <article><div class="lp-feature-icon">{icon("search")}</div><h3>Intelligent Resume Analysis</h3><p>Understand your skills, experience, projects, and qualifications for a personalised interview.</p></article>
            <article><div class="lp-feature-icon">{icon("briefcase")}</div><h3>Role-Specific Questions</h3><p>Practise questions tailored to your desired role instead of answering generic prompts.</p></article>
            <article><div class="lp-feature-icon">{icon("video")}</div><h3>AI Video Interviewer</h3><p>Experience a realistic interview conversation with an interactive AI avatar.</p></article>
            <article><div class="lp-feature-icon">{icon("chat")}</div><h3>AI Text Interviews</h3><p>Use a conversational interview flow to develop clear, well-structured answers.</p></article>
            <article><div class="lp-feature-icon">{icon("chart")}</div><h3>Detailed Evaluation</h3><p>Review an interview scorecard, individual feedback, strengths, and next steps.</p></article>
            <article><div class="lp-feature-icon">{icon("roadmap")}</div><h3>Career Recommendations</h3><p>Discover missing skills and receive a practical project to strengthen your portfolio.</p></article>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="lp-section lp-modes" id="interview-modes">
          <div class="lp-section-heading"><div class="lp-eyebrow">INTERVIEW MODES</div><h2>Two ways to practise. One goal: confidence.</h2><p>Choose the interview experience that best matches your preparation style.</p></div>
          <div class="lp-mode-grid">
            <article class="lp-mode-panel">
              <div class="lp-mode-copy"><h3>Think clearly. Answer confidently.</h3><p>Practise through a conversational AI interviewer and develop clear, structured answers at your own pace.</p><ul><li>Conversational AI experience</li><li>Resume-specific questions</li><li>Written answer evaluation</li><li>Personalised feedback</li></ul></div>
              <div class="lp-chat-preview"><small>Text interview · Example</small><div class="lp-chat-ai">Tell me about a project you are proud of.</div><div class="lp-chat-user">I built a REST API that helped a team track support requests.</div><div class="lp-chat-ai lp-chat-short">Why did you choose that architecture?</div></div>
            </article>
            <article class="lp-mode-panel">
              <div class="lp-mode-copy"><h3>Experience a real interview conversation.</h3><p>Prepare for face-to-face interviews in a realistic environment with an interactive AI interviewer.</p><ul><li>Interactive AI video interviewer</li><li>Natural interview conversations</li><li>Role-specific questions</li><li>Detailed post-interview feedback</li></ul></div>
              <div class="lp-video-preview"><div class="lp-video-top"><span>AI Interviewer</span><b>03:41</b></div><div class="lp-video-avatar"><div><span></span></div></div><div class="lp-video-controls"><i></i><i></i><i></i></div><small>Illustrative video interface</small></div>
            </article>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    moda, modb = st.columns(2)
    with moda:
        if st.button("Start a text interview →", key="text_mode", use_container_width=True):
            open_dashboard()
    with modb:
        if st.button("Start a video interview →", key="video_mode", use_container_width=True):
            open_dashboard()

    st.markdown(
        """
        <section class="lp-section lp-score-section">
          <div class="lp-section-heading"><div class="lp-eyebrow">PERFORMANCE REPORT</div><h2>Don't just practise. Know where to improve.</h2><p>Turn every interview into a learning opportunity with personalised feedback and a clear understanding of your performance.</p></div>
          <div class="lp-score-layout">
            <div class="lp-scorecard">
              <div class="lp-scorecard-head"><div><small>Candidate</small><strong>Alex Morgan</strong></div><div><small>Target role</small><strong>Software Engineer</strong></div></div>
              <div class="lp-score-main"><div class="lp-ring"><b>85</b><span>/100</span></div><div><span>Overall score</span><strong>Good</strong><small>Example result</small></div></div>
              <div class="lp-bars">
                <div><span>Technical knowledge</span><b>88%</b><i><em style="width:88%"></em></i></div>
                <div><span>Communication</span><b>82%</b><i><em style="width:82%"></em></i></div>
                <div><span>Problem-solving</span><b>85%</b><i><em style="width:85%"></em></i></div>
                <div><span>Answer relevance</span><b>84%</b><i><em style="width:84%"></em></i></div>
              </div>
              <div class="lp-score-insights"><div><strong>Strengths</strong><p>Clear technical explanations</p><p>Structured project examples</p></div><div><strong>Improve</strong><p>Give more practical examples</p><p>Explain system design decisions</p></div></div>
            </div>
            <div class="lp-benefits">
              <article><span>01</span><div><h3>Understand your performance</h3><p>Receive a clear interview score and detailed evaluation of your answers.</p></div></article>
              <article><span>02</span><div><h3>Learn from every answer</h3><p>Identify what you did well and discover how to improve your responses.</p></div></article>
              <article><span>03</span><div><h3>Discover your skill gaps</h3><p>Understand which skills may be missing or require further development.</p></div></article>
              <article><span>04</span><div><h3>Build your next project</h3><p>Receive a practical project recommendation to strengthen your portfolio.</p></div></article>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Get your interview score →", key="score_cta", type="primary"):
        open_dashboard()

    st.markdown(
        """
        <section class="lp-section lp-growth">
          <div class="lp-section-heading"><div class="lp-eyebrow">CAREER DEVELOPMENT</div><h2>Your interview is only the beginning.</h2><p>Discover what to learn next and turn feedback into practical career development.</p></div>
          <div class="lp-growth-grid">
            <article><h3>Skills to Improve</h3><div class="lp-skill"><strong>REST API Development</strong><p>Design clear, reliable API endpoints.</p></div><div class="lp-skill"><strong>System Design</strong><p>Explain architecture and trade-offs.</p></div><div class="lp-skill"><strong>Database Optimisation</strong><p>Improve query and data model decisions.</p></div><div class="lp-skill"><strong>Unit Testing</strong><p>Build maintainable automated coverage.</p></div></article>
            <article><h3>Recommended Next Project</h3><div class="lp-project"><small>Illustrative recommendation</small><strong>Build a REST API with Authentication</strong><p>Develop a secure backend application with authentication, database integration, API endpoints, and automated tests.</p><div><span>API Development</span><span>Authentication</span><span>Database Design</span><span>Testing</span></div></div></article>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="lp-section lp-audience">
          <div class="lp-section-heading"><h2>Built for every stage of your career.</h2></div>
          <div class="lp-audience-grid">
            <article><span>01</span><h3>Students & Graduates</h3><p>Prepare for internships, campus placements, and your first professional job interview.</p></article>
            <article><span>02</span><h3>Job Seekers</h3><p>Practise role-specific questions and improve your confidence before real interviews.</p></article>
            <article><span>03</span><h3>Career Switchers</h3><p>Identify transferable skills, discover knowledge gaps, and prepare for a new career path.</p></article>
          </div>
        </section>
        <section class="lp-tech"><div><small>TECHNOLOGY</small><h2>Powered by modern AI technology.</h2><p>Combining intelligent language models, interactive AI avatars, and modern application development.</p></div><div class="lp-tech-list"><strong>Python</strong><strong>Streamlit</strong><strong>Groq</strong><strong>Beyond Presence</strong></div></section>
        """,
        unsafe_allow_html=True,
    )

    faq = [
        ("What is AI Interviewer?", "AI Interviewer is an AI-powered mock interview platform that helps students and job seekers practise personalised interviews and receive actionable performance feedback."),
        ("How does the AI personalise my interview?", "The application analyses your uploaded resume and selected job role to generate interview questions relevant to your skills, experience, and career goals."),
        ("What interview modes are available?", "You can choose between a text-based AI chatbot interview and an interactive AI video interview."),
        ("How long does an interview take?", "A typical mock interview is designed to take approximately five minutes, depending on the application's existing interview configuration."),
        ("What feedback will I receive?", "After completing your interview, you receive an overall score, individual answer feedback, identified skill gaps, and personalised recommendations for improvement."),
        ("Do I need previous interview experience?", "No. The platform is designed for students, graduates, job seekers, and individuals preparing for new career opportunities."),
        ("Is the interview score an official hiring assessment?", "No. The score is AI-generated guidance intended for interview practice and self-improvement. It does not guarantee employment or represent an official hiring decision."),
        ("How is my resume used?", "Your resume is used to personalise interview questions and identify relevant skills. Please ensure your use aligns with the existing application's privacy and data handling implementation."),
    ]
    faq_html = "".join(
        f'<details><summary>{question}<span aria-hidden="true"></span></summary><p>{answer}</p></details>'
        for question, answer in faq
    )
    st.markdown(
        f'<section class="lp-section lp-faq" id="faq"><div class="lp-section-heading"><div class="lp-eyebrow">SUPPORT</div><h2>Frequently asked questions</h2></div><div class="lp-faq-list">{faq_html}</div></section>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="lp-final-cta">
          <div><h2>Your dream job deserves better preparation.</h2><p>Take the first step towards a more confident interview. Practise with AI, discover your strengths, and know exactly what to improve.</p></div>
          <div><p class="lp-supporting-line">Personalised questions. Meaningful feedback. Better preparation.</p></div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Start your mock interview →", key="final_cta", use_container_width=False):
        open_dashboard()

    year = datetime.now().year
    st.markdown(
        f"""
        <footer class="lp-footer">
          <div class="lp-footer-grid">
            <div><a class="lp-brand lp-footer-brand" href="#home"><span class="lp-logo" aria-hidden="true"><span></span><span></span></span><span>AI Interviewer</span></a><p>AI-powered interview preparation designed to help you practise smarter, build confidence, and prepare for your next career opportunity.</p></div>
            <div><strong>Product</strong><a href="#home">Home</a><a href="#how-it-works">How It Works</a><a href="#features">Features</a><a href="#interview-modes">Interview Modes</a></div>
            <div><strong>Resources</strong><a href="#faq">FAQs</a><span>Interview Dashboard</span></div>
            <div><strong>Built With</strong><span>Python</span><span>Streamlit</span><span>Groq</span><span>Beyond Presence</span></div>
          </div>
          <div class="lp-footer-bottom"><span>© {year} AI Interviewer. All rights reserved.</span><span>Built to help the next generation of professionals succeed.</span></div>
        </footer>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</main></div>", unsafe_allow_html=True)
