import json
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
RESULTS_PATH = (
    PROJECT_ROOT
    / "data"
    / "results"
    / "evaluation_results.json"
)

st.set_page_config(
    page_title="Ticket Triage Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(
                circle at 10% 5%,
                rgba(124, 58, 237, 0.18),
                transparent 27%
            ),
            radial-gradient(
                circle at 90% 8%,
                rgba(14, 165, 233, 0.13),
                transparent 25%
            ),
            linear-gradient(180deg, #080b14 0%, #0b1020 100%);
    }

    [data-testid="stHeader"] {
        background: rgba(8, 11, 20, 0.78);
        backdrop-filter: blur(14px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.1);
    }

    [data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                rgba(15, 23, 42, 0.98),
                rgba(8, 11, 20, 0.98)
            );
        border-right: 1px solid rgba(148, 163, 184, 0.12);
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.5rem;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(139, 92, 246, 0.34);
        border-radius: 22px;
        background:
            linear-gradient(
                135deg,
                rgba(30, 41, 59, 0.94),
                rgba(17, 24, 39, 0.84)
            );
        box-shadow:
            0 24px 70px rgba(0, 0, 0, 0.32),
            inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }

    .hero::after {
        content: "";
        position: absolute;
        width: 280px;
        height: 280px;
        right: -90px;
        top: -150px;
        border-radius: 50%;
        background: rgba(139, 92, 246, 0.24);
    }

    .eyebrow {
        position: relative;
        z-index: 1;
        margin-bottom: 0.75rem;
        color: #a78bfa;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hero h1 {
        position: relative;
        z-index: 1;
        margin: 0;
        color: #f8fafc;
        font-size: clamp(2.1rem, 4vw, 3.5rem);
        line-height: 1.05;
        letter-spacing: -0.045em;
    }

    .hero p {
        position: relative;
        z-index: 1;
        max-width: 780px;
        margin: 1rem 0 1.4rem;
        color: #aab5c5;
        font-size: 1.03rem;
        line-height: 1.65;
    }

    .pill {
        display: inline-block;
        position: relative;
        z-index: 1;
        margin: 0.2rem 0.35rem 0.2rem 0;
        padding: 0.42rem 0.78rem;
        color: #ddd6fe;
        background: rgba(139, 92, 246, 0.14);
        border: 1px solid rgba(167, 139, 250, 0.32);
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }

    [data-testid="stMetric"] {
        min-height: 126px;
        padding: 1.1rem 1.2rem;
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        background:
            linear-gradient(
                145deg,
                rgba(30, 41, 59, 0.88),
                rgba(15, 23, 42, 0.84)
            );
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
    }

    [data-testid="stMetricLabel"] {
        color: #94a3b8;
    }

    [data-testid="stMetricValue"] {
        color: #f8fafc;
    }

    [data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
    }

    [data-testid="stExpander"] {
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        background: rgba(15, 23, 42, 0.7);
    }

    .stAlert {
        border-radius: 14px;
    }

    div[data-baseweb="tab-list"] {
        gap: 0.4rem;
        padding: 0.35rem;
        border-radius: 12px;
        background: rgba(15, 23, 42, 0.7);
    }

    button[data-baseweb="tab"] {
        border-radius: 9px;
    }

    hr {
        border-color: rgba(148, 163, 184, 0.14);
    }
    </style>

    <section class="hero">
        <div class="eyebrow">Local AI Governance Lab</div>
        <h1>Ticket Triage Intelligence</h1>
        <p>
            Evaluating whether role-based multi-agent collaboration improves
            priority, ownership, SLA, and RACI decisions over a single-LLM
            baseline.
        </p>
        <span class="pill">CrewAI</span>
        <span class="pill">Ollama · Qwen3 4B</span>
        <span class="pill">Structured LLM Evaluation</span>
        <span class="pill">$0 API Cost</span>
    </section>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_results(path: str, modified_time: float) -> dict:
    del modified_time
    return json.loads(Path(path).read_text())


with st.sidebar:
    st.markdown("## Evaluation Lab")
    st.caption(
        "A local benchmark for comparing single-model and "
        "multi-agent ticket triage."
    )

    st.divider()
    st.markdown("#### Runtime")
    st.markdown("**Provider:** Ollama")
    st.markdown("**Model:** Qwen3 4B")
    st.markdown("**Inference:** Local")
    st.success("Zero API cost")

    st.divider()
    st.markdown("#### Evaluation dimensions")
    st.markdown(
        """
        - Category classification
        - Priority and SLA
        - Service ownership
        - RACI correctness
        - Structured-output validity
        - Response latency
        - Architecture call cost
        """
    )

    st.divider()

    if st.button(
        "Reload evaluation results",
        use_container_width=True,
    ):
        st.cache_data.clear()
        st.rerun()


if not RESULTS_PATH.exists():
    st.info(
        "The evaluation is currently running. The dashboard will become "
        "available after `evaluation_results.json` is generated."
    )

    status_columns = st.columns(3)
    status_columns[0].metric("Baseline calls/ticket", "1")
    status_columns[1].metric("CrewAI calls/ticket", "3")
    status_columns[2].metric("Local API cost", "$0.00")

    st.code(
        "uv run --env-file .env python "
        "-m ticket_triage.evaluation.runner --limit 2"
    )

    st.caption(
        "Leave the evaluation terminal running, then reload this page."
    )
    st.stop()


payload = load_results(
    str(RESULTS_PATH),
    RESULTS_PATH.stat().st_mtime,
)

metadata = payload.get("metadata", {})
results = payload.get("results", [])

if not results:
    st.warning("The result file exists but does not contain any runs.")
    st.stop()

frame = pd.json_normalize(results)

valid_mask = frame["valid_output"].fillna(False).astype(bool)
valid_frame = frame[valid_mask].copy()
failed_frame = frame[~valid_mask].copy()

valid_rate = 100 * valid_mask.mean()

with st.sidebar:
    st.divider()
    st.markdown("#### Current run")
    st.markdown(
        f"**Tickets:** {metadata.get('tickets_evaluated', 0)}"
    )
    st.markdown(
        f"**Generated:** {metadata.get('generated_at', 'Unknown')}"
    )

st.success(
    "Evaluation complete · "
    f"{int(valid_mask.sum())}/{len(frame)} valid structured outputs"
)

metric_columns = st.columns(4)

metric_columns[0].metric(
    "Tickets evaluated",
    metadata.get("tickets_evaluated", 0),
)

metric_columns[1].metric(
    "Valid outputs",
    f"{valid_rate:.0f}%",
)

metric_columns[2].metric(
    "Local API cost",
    "$0.00",
)

metric_columns[3].metric(
    "Model",
    metadata.get("model", "Unknown"),
)

st.divider()

overview_tab, ticket_tab, production_tab = st.tabs(
    [
        "Architecture Overview",
        "Ticket Explorer",
        "Production Lens",
    ]
)

with overview_tab:
    st.subheader("Architecture comparison")
    st.caption(
        "Quality, latency, and model-call trade-offs across both systems."
    )

    if valid_frame.empty:
        st.error("No valid evaluation results were produced.")
    else:
        summary = (
            valid_frame.groupby(
                "architecture",
                as_index=False,
            )
            .agg(
                runs=("ticket_id", "count"),
                core_accuracy=("core_accuracy", "mean"),
                raci_accuracy=("raci_accuracy", "mean"),
                overall_accuracy=("overall_accuracy", "mean"),
                exact_match_rate=("exact_match", "mean"),
                average_latency_seconds=(
                    "latency_seconds",
                    "mean",
                ),
                average_model_calls=("model_calls", "mean"),
                api_cost_usd=("api_cost_usd", "sum"),
            )
        )

        summary_display = summary.copy()

        percentage_columns = [
            "core_accuracy",
            "raci_accuracy",
            "overall_accuracy",
            "exact_match_rate",
        ]

        for column in percentage_columns:
            summary_display[column] = (
                summary_display[column] * 100
            ).round(1)

        summary_display["average_latency_seconds"] = (
            summary_display["average_latency_seconds"].round(2)
        )

        summary_display["average_model_calls"] = (
            summary_display["average_model_calls"].round(1)
        )

        summary_display = summary_display.rename(
            columns={
                "architecture": "Architecture",
                "runs": "Valid runs",
                "core_accuracy": "Core accuracy (%)",
                "raci_accuracy": "RACI accuracy (%)",
                "overall_accuracy": "Overall accuracy (%)",
                "exact_match_rate": "Exact match (%)",
                "average_latency_seconds": "Average latency (s)",
                "average_model_calls": "Calls/ticket",
                "api_cost_usd": "API cost ($)",
            }
        )

        st.dataframe(
            summary_display,
            use_container_width=True,
            hide_index=True,
        )

        accuracy_column, latency_column = st.columns(2)

        with accuracy_column:
            st.markdown("#### Accuracy profile")

            accuracy_chart = summary.set_index(
                "architecture"
            )[
                [
                    "core_accuracy",
                    "raci_accuracy",
                    "overall_accuracy",
                ]
            ]

            st.bar_chart(
                accuracy_chart,
                use_container_width=True,
                height=360,
            )

        with latency_column:
            st.markdown("#### Average latency")

            latency_chart = summary.set_index(
                "architecture"
            )[["average_latency_seconds"]]

            st.bar_chart(
                latency_chart,
                use_container_width=True,
                height=360,
            )

        calls_column, cost_column, validity_column = st.columns(3)

        baseline_calls = 1
        crew_calls = 3

        calls_column.metric(
            "CrewAI call multiplier",
            f"{crew_calls / baseline_calls:.1f}×",
            help=(
                "CrewAI invokes three specialist agents, while the "
                "baseline makes one model call."
            ),
        )

        cost_column.metric(
            "Measured API cost",
            "$0.00",
            help="Both architectures use local Ollama inference.",
        )

        validity_column.metric(
            "Structured validity",
            f"{valid_rate:.0f}%",
        )

    if not failed_frame.empty:
        st.divider()
        st.subheader("Failed evaluations")

        error_columns = [
            "ticket_id",
            "architecture",
            "error",
        ]

        st.dataframe(
            failed_frame[error_columns],
            use_container_width=True,
            hide_index=True,
        )


with ticket_tab:
    st.subheader("Ticket-level inspection")
    st.caption(
        "Compare each generated recommendation against its labeled answer."
    )

    ticket_ids = sorted(
        {
            result["ticket_id"]
            for result in results
        }
    )

    selected_ticket = st.selectbox(
        "Select ticket",
        ticket_ids,
    )

    selected_results = [
        result
        for result in results
        if result["ticket_id"] == selected_ticket
    ]

    for result in selected_results:
        architecture = result["architecture"].upper()

        with st.expander(
            f"{architecture} recommendation",
            expanded=True,
        ):
            if not result["valid_output"]:
                st.error(result.get("error", "Unknown evaluation error"))
                continue

            score_columns = st.columns(4)

            score_columns[0].metric(
                "Core accuracy",
                f"{100 * result['core_accuracy']:.0f}%",
            )

            score_columns[1].metric(
                "RACI accuracy",
                f"{100 * result['raci_accuracy']:.0f}%",
            )

            score_columns[2].metric(
                "Latency",
                f"{result['latency_seconds']:.2f}s",
            )

            score_columns[3].metric(
                "Model calls",
                result["model_calls"],
            )

            predicted_column, expected_column = st.columns(2)

            with predicted_column:
                st.markdown("#### Predicted")
                st.json(result["prediction"])

            with expected_column:
                st.markdown("#### Expected")
                st.json(result["expected"])

    if not valid_frame.empty:
        st.divider()
        st.markdown("#### All valid predictions")

        detail_columns = [
            "ticket_id",
            "architecture",
            "prediction.category",
            "prediction.priority",
            "prediction.owning_team",
            "prediction.sla_hours",
            "core_accuracy",
            "raci_accuracy",
            "overall_accuracy",
            "latency_seconds",
            "model_calls",
        ]

        existing_columns = [
            column
            for column in detail_columns
            if column in valid_frame.columns
        ]

        detail_frame = valid_frame[existing_columns].copy()

        for column in [
            "core_accuracy",
            "raci_accuracy",
            "overall_accuracy",
        ]:
            if column in detail_frame:
                detail_frame[column] = (
                    detail_frame[column] * 100
                ).round(1)

        st.dataframe(
            detail_frame,
            use_container_width=True,
            hide_index=True,
        )


with production_tab:
    st.subheader("From local prototype to production")
    st.caption(
        "How the architecture and cost model would change in a "
        "real operational environment."
    )

    production_columns = st.columns(3)

    production_columns[0].metric(
        "Local prototype",
        "$0 API cost",
        help="Inference runs on the developer's Mac through Ollama.",
    )

    production_columns[1].metric(
        "Baseline architecture",
        "1 call/ticket",
        help="Lowest latency and hosted-model cost.",
    )

    production_columns[2].metric(
        "CrewAI architecture",
        "3 calls/ticket",
        help="Higher cost in exchange for specialization and review.",
    )

    st.markdown("### Production decision framework")

    st.markdown(
        """
        **Use the single-LLM baseline when:**

        - Tickets are simple and consistently structured.
        - Low latency and inference cost are the primary concerns.
        - One prompt can reliably enforce the required policy.

        **Use the CrewAI workflow when:**

        - Impact, ownership, and governance require separate expertise.
        - The organization needs an explicit quality-review stage.
        - Better traceability or role separation justifies extra model calls.

        **Production components that could be integrated:**

        - Jira, ServiceNow, GitHub, Slack, or email ingestion
        - Managed LLM APIs or internally hosted inference
        - PostgreSQL or a data warehouse for evaluation history
        - Human approval queues for low-confidence recommendations
        - OpenTelemetry, Langfuse, or CrewAI tracing
        - Authentication, audit logging, and role-based access controls
        - Container deployment with autoscaling and secret management
        """
    )

    st.warning(
        "Zero API cost does not mean zero infrastructure cost. "
        "Production evaluation should also include compute, storage, "
        "observability, maintenance, and human-review costs."
    )

st.divider()

st.caption(
    f"Provider: {metadata.get('provider', 'Unknown')} · "
    f"Model: {metadata.get('model', 'Unknown')} · "
    f"Dataset: {metadata.get('dataset', 'Unknown')} · "
    f"Generated: {metadata.get('generated_at', 'Unknown')}"
)