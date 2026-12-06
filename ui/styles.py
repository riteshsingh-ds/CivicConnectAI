"""
CivicConnect AI
Centralized Design System (Dark Navy, Glassmorphism, Neon Cyan & Violet)
"""

import streamlit as st


def load_css():
    """Load the global CivicConnect AI SaaS design system."""

    st.markdown(
        """
        <style>

        /* --------------------------------
           GLOBAL DESIGN SYSTEM
        -------------------------------- */

        @import url(
            'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap'
        );

        :root {
            --bg-main: #060d1b;
            --bg-card: rgba(15, 27, 51, 0.72);
            --bg-card-hover: rgba(20, 36, 68, 0.85);
            --neon-cyan: #22d3ee;
            --neon-violet: #a855f7;
            --indigo-glow: #818cf8;
            --text-main: #f1f5f9;
            --text-muted: #94a3b8;
            --border-glass: rgba(148, 163, 184, 0.18);
            --success: #22c55e;
            --warning: #f59e0b;
            --danger: #ef4444;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(34, 211, 238, 0.14), transparent 34%),
                radial-gradient(circle at 88% 16%, rgba(168, 85, 247, 0.14), transparent 36%),
                radial-gradient(circle at 75% 88%, rgba(56, 189, 248, 0.10), transparent 32%),
                var(--bg-main);
            color: var(--text-main);
        }

        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 3rem;
            max-width: 1450px;
        }

        /* --------------------------------
           SIDEBAR
        -------------------------------- */

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #081224 0%, #0d1a33 100%);
            border-right: 1px solid rgba(34, 211, 238, 0.18);
        }

        section[data-testid="stSidebar"] * {
            color: var(--text-main);
        }

        /* --------------------------------
           HEADINGS & TYPOGRAPHY
        -------------------------------- */

        h1, h2, h3 {
            font-family: 'Space Grotesk', 'Inter', sans-serif !important;
            color: var(--text-main) !important;
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }

        p, label {
            color: #cbd5e1;
        }

        /* --------------------------------
           HACKATHON MARQUEE
        -------------------------------- */

        .hackathon-marquee {
            width: 100%;
            overflow: hidden;
            white-space: nowrap;
            background: linear-gradient(
                90deg,
                rgba(34, 211, 238, 0.14),
                rgba(168, 85, 247, 0.16),
                rgba(34, 211, 238, 0.14)
            );
            border: 1px solid rgba(34, 211, 238, 0.30);
            border-radius: 12px;
            padding: 10px 0;
            margin-bottom: 18px;
            backdrop-filter: blur(10px);
        }

        .marquee-track {
            display: inline-flex;
            width: max-content;
            animation: marquee-right 26s linear infinite;
        }

        .marquee-text {
            display: inline-block;
            padding-right: 65px;
            color: #a5f3fc;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        @keyframes marquee-right {
            from { transform: translateX(-50%); }
            to { transform: translateX(0%); }
        }

        .hackathon-marquee:hover .marquee-track {
            animation-play-state: paused;
        }

        /* --------------------------------
           ANIMATED GLOWING BRAND HEADER
        -------------------------------- */

        @keyframes neon-pulse {
            0%, 100% {
                box-shadow:
                    0 0 18px rgba(34, 211, 238, 0.22),
                    0 0 36px rgba(168, 85, 247, 0.16),
                    inset 0 1px 0 rgba(255, 255, 255, 0.08);
                border-color: rgba(34, 211, 238, 0.45);
            }
            50% {
                box-shadow:
                    0 0 26px rgba(168, 85, 247, 0.30),
                    0 0 48px rgba(34, 211, 238, 0.24),
                    inset 0 1px 0 rgba(255, 255, 255, 0.12);
                border-color: rgba(168, 85, 247, 0.55);
            }
        }

        @keyframes title-shimmer {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        .brand-header {
            position: relative;
            padding: 24px 28px;
            margin-bottom: 24px;
            border-radius: 20px;
            border: 1px solid rgba(34, 211, 238, 0.42);
            background: linear-gradient(
                135deg,
                rgba(15, 27, 51, 0.88),
                rgba(22, 34, 68, 0.82),
                rgba(10, 19, 38, 0.94)
            );
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            animation: neon-pulse 4.5s ease-in-out infinite;
        }

        .brand-header-top {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
        }

        .brand-title {
            font-family: 'Space Grotesk', 'Inter', sans-serif;
            font-size: clamp(26px, 3.8vw, 40px);
            font-weight: 800;
            letter-spacing: -1px;
            background: linear-gradient(90deg, #ffffff, #22d3ee, #a855f7, #38bdf8);
            background-size: 220% 220%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: title-shimmer 6s ease infinite;
            line-height: 1.15;
        }

        .hackathon-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 7px 14px;
            border-radius: 999px;
            background: linear-gradient(
                90deg,
                rgba(34, 211, 238, 0.16),
                rgba(168, 85, 247, 0.20)
            );
            border: 1px solid rgba(34, 211, 238, 0.45);
            color: #e0f2fe;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            box-shadow: 0 0 14px rgba(34, 211, 238, 0.18);
        }

        .brand-subtitle {
            color: #cbd5e1;
            font-size: 15px;
            font-weight: 500;
            margin-top: 8px;
            letter-spacing: 0.2px;
        }

        .brand-problem-tag {
            color: #94a3b8;
            font-size: 12px;
            margin-top: 6px;
        }

        /* --------------------------------
           GLASSMORPHISM CARDS
        -------------------------------- */

        .glass-card {
            background: var(--bg-card);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid var(--border-glass);
            border-radius: 18px;
            padding: 20px;
            box-shadow:
                0 12px 30px rgba(0, 0, 0, 0.25),
                inset 0 1px 0 rgba(255, 255, 255, 0.05);
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        }

        .glass-card:hover {
            transform: translateY(-3px);
            background: var(--bg-card-hover);
            border-color: rgba(34, 211, 238, 0.50);
            box-shadow:
                0 18px 38px rgba(0, 0, 0, 0.34),
                0 0 22px rgba(34, 211, 238, 0.14);
        }

        /* --------------------------------
           BUTTONS
        -------------------------------- */

        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button {
            min-height: 42px;
            border-radius: 11px;
            color: #ffffff;
            font-weight: 600;
            letter-spacing: 0.2px;
            background: linear-gradient(135deg, #0284c7, #6366f1);
            border: 1px solid rgba(34, 211, 238, 0.40);
            box-shadow: 0 6px 18px rgba(34, 211, 238, 0.16);
            transition: all 0.18s ease;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover {
            transform: translateY(-2px);
            border-color: #22d3ee;
            box-shadow:
                0 10px 24px rgba(34, 211, 238, 0.26),
                0 0 14px rgba(168, 85, 247, 0.22);
        }

        .stButton > button:active,
        .stFormSubmitButton > button:active,
        .stDownloadButton > button:active {
            transform: translateY(1px);
        }

        .stButton > button:focus-visible,
        .stFormSubmitButton > button:focus-visible {
            outline: 2px solid #22d3ee;
            outline-offset: 2px;
        }

        /* --------------------------------
           INPUTS & CONTAINERS
        -------------------------------- */

        .stTextInput input,
        .stTextArea textarea,
        .stSelectbox div[data-baseweb="select"] {
            background-color: rgba(10, 20, 38, 0.90) !important;
            color: #f8fafc !important;
            border: 1px solid rgba(148, 163, 184, 0.26) !important;
            border-radius: 10px !important;
        }

        .stTextInput input:focus,
        .stTextArea textarea:focus {
            border-color: #22d3ee !important;
            box-shadow: 0 0 0 2px rgba(34, 211, 238, 0.18);
        }

        /* --------------------------------
           METRICS
        -------------------------------- */

        [data-testid="stMetric"] {
            background: linear-gradient(
                145deg,
                rgba(17, 31, 58, 0.85),
                rgba(10, 20, 38, 0.92)
            );
            backdrop-filter: blur(12px);
            padding: 16px 18px;
            border-radius: 15px;
            border: 1px solid rgba(34, 211, 238, 0.20);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.20);
        }

        [data-testid="stMetricValue"] {
            color: #22d3ee !important;
            font-weight: 800;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-glass);
            border-radius: 12px;
            overflow: hidden;
        }

        hr {
            border-color: rgba(148, 163, 184, 0.16);
        }

        [data-testid="stAlert"] {
            border-radius: 12px;
        }

        /* --------------------------------
           MOBILE & TABLET RESPONSIVENESS
        -------------------------------- */

        @media (max-width: 768px) {
            .block-container {
                padding-left: 0.9rem;
                padding-right: 0.9rem;
            }
            .brand-header {
                padding: 16px;
            }
            .glass-card {
                padding: 15px;
            }
            .marquee-text {
                font-size: 10px;
                letter-spacing: 1.4px;
            }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
                scroll-behavior: auto !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
