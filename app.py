from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


DATA_DEFAULT_PATH = Path(__file__).parent / "data" / "student-performance.csv"

# Fallback: if the default path doesn't exist, look next to app.py
if not DATA_DEFAULT_PATH.exists():
    _fallback = Path(__file__).parent / "student-performance.csv"
    if _fallback.exists():
        DATA_DEFAULT_PATH = _fallback


NUM_COLS = [
    "Hours Studied",
    "Previous Scores",
    "Sleep Hours",
    "Sample Question Papers Practiced",
    "Performance Index",
]


@dataclass(frozen=True)
class SegmentFilters:
    hours_range: tuple[int, int]
    prev_score_range: tuple[int, int]
    sleep_range: tuple[int, int]
    papers_range: tuple[int, int]
    extracurricular: str  # "All" | "Yes" | "No"


@st.cache_data(show_spinner=False)
def load_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)

    # Normalize the one categorical column.
    df["Extracurricular Activities"] = (
        df["Extracurricular Activities"].astype(str).str.strip().str.title()
    )

    # Ensure numeric columns are numeric (robustness for messy CSVs).
    for c in NUM_COLS:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.dropna(subset=NUM_COLS + ["Extracurricular Activities"]).reset_index(drop=True)
    return df


def apply_filters(df: pd.DataFrame, f: SegmentFilters) -> pd.DataFrame:
    out = df.copy()
    out = out[out["Hours Studied"].between(f.hours_range[0], f.hours_range[1])]
    out = out[out["Previous Scores"].between(f.prev_score_range[0], f.prev_score_range[1])]
    out = out[out["Sleep Hours"].between(f.sleep_range[0], f.sleep_range[1])]
    out = out[
        out["Sample Question Papers Practiced"].between(f.papers_range[0], f.papers_range[1])
    ]
    if f.extracurricular != "All":
        out = out[out["Extracurricular Activities"] == f.extracurricular]
    return out


def kpis(df: pd.DataFrame) -> dict[str, float]:
    if df.empty:
        return {
            "Students": 0,
            "Avg Performance": np.nan,
            "Median Performance": np.nan,
            "% Extracurricular (Yes)": np.nan,
        }
    return {
        "Students": float(len(df)),
        "Avg Performance": float(df["Performance Index"].mean()),
        "Median Performance": float(df["Performance Index"].median()),
        "% Extracurricular (Yes)": float(
            (df["Extracurricular Activities"] == "Yes").mean() * 100.0
        ),
    }


def fmt_num(x: float, decimals: int = 1) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    if float(x).is_integer():
        return f"{int(x):,}"
    return f"{x:,.{decimals}f}"


def segment_controls(df: pd.DataFrame, key: str, title: str) -> SegmentFilters:
    st.subheader(title)

    mins = {c: int(np.floor(df[c].min())) for c in NUM_COLS if c != "Performance Index"}
    maxs = {c: int(np.ceil(df[c].max())) for c in NUM_COLS if c != "Performance Index"}

    hours = st.slider(
        "Hours Studied",
        min_value=mins["Hours Studied"],
        max_value=maxs["Hours Studied"],
        value=(mins["Hours Studied"], maxs["Hours Studied"]),
        key=f"{key}_hours",
    )
    prev = st.slider(
        "Previous Scores",
        min_value=mins["Previous Scores"],
        max_value=maxs["Previous Scores"],
        value=(mins["Previous Scores"], maxs["Previous Scores"]),
        key=f"{key}_prev",
    )
    sleep = st.slider(
        "Sleep Hours",
        min_value=mins["Sleep Hours"],
        max_value=maxs["Sleep Hours"],
        value=(mins["Sleep Hours"], maxs["Sleep Hours"]),
        key=f"{key}_sleep",
    )
    papers = st.slider(
        "Sample Question Papers Practiced",
        min_value=mins["Sample Question Papers Practiced"],
        max_value=maxs["Sample Question Papers Practiced"],
        value=(mins["Sample Question Papers Practiced"], maxs["Sample Question Papers Practiced"]),
        key=f"{key}_papers",
    )
    extra = st.selectbox(
        "Extracurricular Activities",
        ["All", "Yes", "No"],
        index=0,
        key=f"{key}_extra",
    )

    return SegmentFilters(
        hours_range=hours,
        prev_score_range=prev,
        sleep_range=sleep,
        papers_range=papers,
        extracurricular=extra,
    )


def main() -> None:
    st.set_page_config(page_title="Student Performance Dashboard", layout="wide")

    st.title("Student Performance Dashboard")
    st.caption(
        "Dataset: Hours studied, previous scores, extracurriculars, sleep, practice papers → performance index."
    )

    with st.sidebar:
        st.header("Data")
        csv_path = st.text_input("CSV path", value=str(DATA_DEFAULT_PATH))
        st.divider()
        st.header("Global filters")
        show_raw = st.checkbox("Show filtered raw table", value=False)

    df = load_data(csv_path)

    # ---------- Global filtering (interactive filters requirement) ----------
    st.subheader("Interactive Filters")
    c1, c2, c3, c4, c5 = st.columns([1.1, 1.1, 1.1, 1.3, 1.0])

    with c1:
        hours_g = st.slider(
            "Hours Studied (global)",
            int(np.floor(df["Hours Studied"].min())),
            int(np.ceil(df["Hours Studied"].max())),
            (int(np.floor(df["Hours Studied"].min())), int(np.ceil(df["Hours Studied"].max()))),
        )
    with c2:
        prev_g = st.slider(
            "Previous Scores (global)",
            int(np.floor(df["Previous Scores"].min())),
            int(np.ceil(df["Previous Scores"].max())),
            (
                int(np.floor(df["Previous Scores"].min())),
                int(np.ceil(df["Previous Scores"].max())),
            ),
        )
    with c3:
        sleep_g = st.slider(
            "Sleep Hours (global)",
            int(np.floor(df["Sleep Hours"].min())),
            int(np.ceil(df["Sleep Hours"].max())),
            (int(np.floor(df["Sleep Hours"].min())), int(np.ceil(df["Sleep Hours"].max()))),
        )
    with c4:
        papers_g = st.slider(
            "Sample Papers Practiced (global)",
            int(np.floor(df["Sample Question Papers Practiced"].min())),
            int(np.ceil(df["Sample Question Papers Practiced"].max())),
            (
                int(np.floor(df["Sample Question Papers Practiced"].min())),
                int(np.ceil(df["Sample Question Papers Practiced"].max())),
            ),
        )
    with c5:
        extra_g = st.selectbox("Extracurricular (global)", ["All", "Yes", "No"], index=0)

    global_filters = SegmentFilters(
        hours_range=hours_g,
        prev_score_range=prev_g,
        sleep_range=sleep_g,
        papers_range=papers_g,
        extracurricular=extra_g,
    )
    df_f = apply_filters(df, global_filters)

    # ---------- Summary KPIs requirement ----------
    st.subheader("Summary KPIs (after global filters)")
    k = kpis(df_f)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Students", fmt_num(k["Students"], 0))
    k2.metric("Avg Performance", fmt_num(k["Avg Performance"], 1))
    k3.metric("Median Performance", fmt_num(k["Median Performance"], 1))
    k4.metric("% Extracurricular (Yes)", f'{fmt_num(k["% Extracurricular (Yes)"], 1)}%')

    st.divider()

    # ---------- Main charts ----------
    left, right = st.columns([1.2, 1.0])
    with left:
        st.subheader("Performance distribution")
        fig = px.histogram(
            df_f,
            x="Performance Index",
            nbins=30,
            color="Extracurricular Activities",
            barmode="overlay",
            opacity=0.65,
            template="plotly_white",
        )
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True, key="perf_hist_global")

    with right:
        st.subheader("What correlates with performance?")
        corr = (
            df_f[NUM_COLS]
            .corr(numeric_only=True)["Performance Index"]
            .drop("Performance Index")
            .sort_values(ascending=False)
            .rename("Correlation")
            .to_frame()
        )
        st.dataframe(
            corr.style.format({"Correlation": "{:.3f}"}),
            use_container_width=True,
            height=260,
        )

        xvar = st.selectbox(
            "Scatter X-axis",
            ["Hours Studied", "Previous Scores", "Sleep Hours", "Sample Question Papers Practiced"],
            index=1,
        )
        show_fit = st.checkbox(
            "Show linear fit line (no statsmodels)",
            value=True,
            help="Adds a simple least-squares fit line computed with NumPy.",
        )
        fig2 = px.scatter(
            df_f,
            x=xvar,
            y="Performance Index",
            color="Extracurricular Activities",
            template="plotly_white",
            opacity=0.7,
        )
        if show_fit and len(df_f) >= 2:
            fit_df = df_f[[xvar, "Performance Index"]].dropna()
            if len(fit_df) >= 2:
                x = fit_df[xvar].to_numpy(dtype=float)
                y = fit_df["Performance Index"].to_numpy(dtype=float)
                m, b = np.polyfit(x, y, 1)
                x_line = np.linspace(float(np.min(x)), float(np.max(x)), 50)
                y_line = m * x_line + b
                fig2.add_trace(
                    go.Scatter(
                        x=x_line,
                        y=y_line,
                        mode="lines",
                        name="Linear fit",
                        line=dict(width=3),
                    )
                )
        fig2.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, use_container_width=True, key="perf_scatter_driver")

    if show_raw:
        st.subheader("Filtered table")
        st.dataframe(df_f, use_container_width=True, height=240)

    st.divider()

    # ---------- Comparison panel requirement ----------
    st.header("Comparison Panel (Group A vs Group B)")
    st.caption(
        "Define two segments using the same controls, then compare KPIs and distributions. "
        "Both segments are applied on top of the *global* filters above."
    )

    a_col, b_col = st.columns(2)
    with a_col:
        fa = segment_controls(df_f, key="A", title="Group A filters")
        dfa = apply_filters(df_f, fa)
    with b_col:
        fb = segment_controls(df_f, key="B", title="Group B filters")
        dfb = apply_filters(df_f, fb)

    ka = kpis(dfa)
    kb = kpis(dfb)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Students (A / B)", f'{fmt_num(ka["Students"], 0)} / {fmt_num(kb["Students"], 0)}')
    m2.metric(
        "Avg Performance (A / B)",
        f'{fmt_num(ka["Avg Performance"], 1)} / {fmt_num(kb["Avg Performance"], 1)}',
        delta=None
        if np.isnan(ka["Avg Performance"]) or np.isnan(kb["Avg Performance"])
        else f'{(ka["Avg Performance"] - kb["Avg Performance"]):+.1f}',
    )
    m3.metric(
        "Median Performance (A / B)",
        f'{fmt_num(ka["Median Performance"], 1)} / {fmt_num(kb["Median Performance"], 1)}',
        delta=None
        if np.isnan(ka["Median Performance"]) or np.isnan(kb["Median Performance"])
        else f'{(ka["Median Performance"] - kb["Median Performance"]):+.1f}',
    )
    m4.metric(
        "% Extracurricular Yes (A / B)",
        f'{fmt_num(ka["% Extracurricular (Yes)"], 1)}% / {fmt_num(kb["% Extracurricular (Yes)"], 1)}%',
        delta=None
        if np.isnan(ka["% Extracurricular (Yes)"]) or np.isnan(kb["% Extracurricular (Yes)"])
        else f'{(ka["% Extracurricular (Yes)"] - kb["% Extracurricular (Yes)"]):+.1f} pp',
    )

    cA, cB = st.columns(2)
    with cA:
        st.subheader("Group A: Performance distribution")
        figA = px.histogram(
            dfa,
            x="Performance Index",
            nbins=25,
            template="plotly_white",
            color="Extracurricular Activities",
            opacity=0.7,
        )
        figA.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(figA, use_container_width=True, key="perf_hist_group_a")
    with cB:
        st.subheader("Group B: Performance distribution")
        figB = px.histogram(
            dfb,
            x="Performance Index",
            nbins=25,
            template="plotly_white",
            color="Extracurricular Activities",
            opacity=0.7,
        )
        figB.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(figB, use_container_width=True, key="perf_hist_group_b")

    st.caption(
        "Tip: If a group becomes empty, widen one or more filters. "
        "The app shows '—' for KPIs when no records match."
    )


if __name__ == "__main__":
    main()

