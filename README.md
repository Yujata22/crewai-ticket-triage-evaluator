# CrewAI Ticket Triage Evaluator

A local, policy-grounded LLM evaluation project that compares a **single-model baseline** with a **role-based CrewAI workflow** for technical ticket triage.

The system predicts ticket category, priority, SLA, owning team, RACI assignment, confidence, missing information, and whether human review is required. Both architectures use the same local Ollama model so the comparison isolates the effect of orchestration.

![CrewAI ticket triage architecture](docs/architecture.svg)

## Project status

- Local inference through Ollama and Qwen3 4B
- Strict Pydantic input and output schemas
- Single-LLM baseline
- Three-agent sequential CrewAI workflow
- Synthetic labeled evaluation dataset
- Accuracy, validity, latency, and model-call evaluation
- Professional Streamlit evaluation dashboard
- Unit tests and Ruff checks
- GitHub issue-ingestion adapter reserved for the live-data demonstration

## Problem statement

Engineering organizations often use tickets to document almost every task. This creates visibility, but ticket volume alone does not create operational clarity. Tickets may still lack:

- A clear point of contact
- Evidence-based priority
- A target SLA or ETA
- An accountable service owner
- Appropriate Responsible, Accountable, Consulted, and Informed assignments
- A consistent escalation or human-review decision

This project asks:

> Can a role-based CrewAI workflow produce more accurate and governable ticket-triage recommendations than a single LLM call, and is any improvement worth the additional latency and model-call cost?

## STAR framework

### Situation

In high-volume engineering environments, tickets can become a proxy for work volume instead of a reliable mechanism for routing and prioritization. Even small tasks may become tickets, while the owning team, accountable role, priority, SLA, and dependency path remain ambiguous.

That ambiguity introduces triage delays, duplicate ownership, incorrect escalation, and unclear stakeholder expectations.

### Task

Build a reproducible LLM evaluation system that:

1. Normalizes technical tickets into a strict schema.
2. Applies shared priority, SLA, service-ownership, and RACI policies.
3. Compares a single-LLM baseline against a specialized multi-agent workflow.
4. Measures decision quality, structured-output reliability, latency, and architecture cost.
5. Presents the results in a portfolio-ready dashboard.

### Action

I implemented:

- A strict Pydantic schema for ticket inputs, labeled ground truth, RACI assignments, and model recommendations.
- A policy layer containing P0-P3 definitions, target SLAs, service ownership, aliases, and RACI rules.
- A single-LLM baseline that produces one complete structured recommendation from one model call.
- A CrewAI sequential workflow with three role-based agents:
  - **Incident Impact Analyst** for category, priority, SLA, impact, and missing information.
  - **Service Ownership and RACI Analyst** for owning team and governance assignments.
  - **Triage Quality Reviewer** for reconciliation, policy validation, and final structured output.
- A shared local LLM configuration so both architectures use Ollama and Qwen3 4B under the same conditions.
- A labeled synthetic dataset representing incidents, bugs, access requests, service requests, operational tasks, documentation issues, and questions.
- An evaluation runner that records field-level correctness, core accuracy, RACI accuracy, exact match, output validity, latency, model calls, and local API cost.
- A dark-themed Streamlit dashboard with architecture comparison, ticket-level inspection, and a production decision lens.
- Automated tests with Pytest and static checks with Ruff.

### Result

The project now provides an end-to-end local evaluation loop:

```text
Ticket → baseline and CrewAI predictions → labeled comparison → JSON results → dashboard
```

The local prototype has **$0 API cost** because inference runs through Ollama. The architectural trade-off is explicit: the baseline uses one model call per ticket, while the CrewAI workflow uses three specialist calls per ticket.

This makes the decision measurable rather than ideological: use multi-agent orchestration only when improvements in accuracy, governance, or explainability justify the additional latency and production inference cost.

## Architecture comparison

| Dimension | Single-LLM baseline | CrewAI workflow |
|---|---:|---:|
| Model calls per ticket | 1 | 3 |
| Roles | One generalist | Impact, ownership/RACI, reviewer |
| Local API cost | $0 | $0 |
| Expected latency | Lower | Higher |
| Policy review | One pass | Specialist analysis plus review |
| Best fit | Simple, structured tickets | Ambiguous, cross-functional tickets |

## Why CrewAI?

CrewAI fits this problem because the business process is naturally expressed as collaboration between named roles. The value being tested is not merely calling an LLM multiple times; it is separating responsibility for impact analysis, ownership governance, and final quality review.

CrewAI makes those roles, goals, backstories, tasks, context handoffs, and sequential execution explicit and readable.

## Why not LangGraph for this implementation?

LangGraph is strong when the primary challenge is explicit state management, conditional routing, retries, loops, interrupts, resumability, and complex branching.

This prototype has a short, sequential, role-driven workflow. CrewAI expresses that requirement with less orchestration code. A production version could use LangGraph or CrewAI Flows if it required long-running state, complex retry paths, human approval checkpoints, or resumable processing.

The decision is therefore based on workflow shape, not on one framework being universally better.

## Evaluation methodology

Both systems receive:

- The same normalized ticket
- The same priority and SLA policy
- The same service-ownership policy
- The same RACI rules
- The same Ollama model
- The same temperature configuration

The evaluation measures:

- Category correctness
- Priority correctness
- SLA correctness
- Owning-team correctness
- Responsible and Accountable correctness
- Consulted and Informed set correctness
- Core accuracy
- RACI accuracy
- Overall field accuracy
- Exact match
- Structured-output validity
- Response latency
- Model calls per ticket
- Local API cost

The default command runs a two-ticket smoke benchmark. This is suitable for demonstrating the pipeline, not for claiming statistical significance. Run the full labeled dataset before making stronger quality conclusions.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python 3.11+ |
| Environment and dependency management | uv |
| Agent orchestration | CrewAI |
| Local model runtime | Ollama |
| Model | Qwen3 4B |
| Validation | Pydantic |
| Evaluation data | Synthetic labeled JSON |
| Analysis | pandas |
| Dashboard | Streamlit |
| Testing | Pytest |
| Linting | Ruff |

## Quick start on macOS

### Prerequisites

- macOS 14 or newer
- Apple Silicon recommended
- Python 3.11+
- uv
- Ollama

### Install the project

```bash
git clone https://github.com/Yujata22/crewai-ticket-triage-evaluator.git
cd crewai-ticket-triage-evaluator
uv sync
cp .env.example .env
```

### Install and test the local model

```bash
ollama pull qwen3:4b
ollama run qwen3:4b "Reply with: local model ready"
```

### Environment configuration

```env
PYTHONPATH=src
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen3:4b
OLLAMA_BASE_URL=http://localhost:11434
LLM_TEMPERATURE=0

GITHUB_TOKEN=
GITHUB_OWNER=streamlit
GITHUB_REPO=streamlit
GITHUB_ISSUE_LIMIT=20
```

Never commit `.env` or a real GitHub token.

## Run the evaluation

Two-ticket smoke benchmark:

```bash
uv run --env-file .env python \
  -m ticket_triage.evaluation.runner --limit 2
```

Full synthetic dataset:

```bash
uv run --env-file .env python \
  -m ticket_triage.evaluation.runner --limit 5
```

Results are written to:

```text
data/results/evaluation_results.json
```

## Run the dashboard

```bash
uv run --env-file .env streamlit run app.py
```

The dashboard includes:

- Architecture-level accuracy comparison
- Average latency comparison
- Structured-output success rate
- Model-call amplification
- Predicted versus expected ticket details
- A production deployment and cost interpretation

## Run quality checks

```bash
uv run ruff check .
uv run pytest -q
```

## Repository structure

```text
.
├── app.py
├── data
│   ├── live
│   ├── results
│   └── synthetic
│       └── tickets.json
├── docs
│   ├── architecture.png
│   └── architecture.svg
├── src
│   └── ticket_triage
│       ├── baseline.py
│       ├── config.py
│       ├── data_loader.py
│       ├── llm_client.py
│       ├── llm_config.py
│       ├── schemas.py
│       ├── crew
│       │   ├── agents.py
│       │   ├── tasks.py
│       │   └── workflow.py
│       ├── evaluation
│       │   ├── metrics.py
│       │   └── runner.py
│       └── ingestion
│           └── github.py
└── tests
```

## Dataset strategy

The labeled synthetic dataset is the source of truth for quantitative evaluation because each ticket has an expected category, priority, owner, RACI assignment, and SLA.

Live GitHub issues are valuable for demonstrations and distribution-shift checks, but they normally do not contain reliable ground-truth priority, ownership, or RACI labels. They should therefore be reviewed manually or labeled before being included in an accuracy benchmark.

## Cost interpretation

The local experiment records an API cost of $0, but local inference is not economically free. It still uses laptop memory, compute, storage, time, and electricity.

In a hosted production environment, cost would include:

- Input and output tokens
- Number of model calls
- Model tier
- Retry and validation calls
- Compute or API charges
- Storage and observability
- Human-review time
- Operations and maintenance

Because CrewAI currently makes three calls for every baseline call, its hosted inference cost would generally be higher before accounting for longer context handoffs. The dashboard makes this multiplier visible.

## Production evolution

A production implementation could add:

- Jira, ServiceNow, GitHub, Slack, or email ingestion
- An API and queue for asynchronous ticket processing
- Retries, timeouts, idempotency, and dead-letter handling
- Hosted or privately deployed model gateways
- Human approval for low-confidence or ambiguous tickets
- PostgreSQL or a warehouse for evaluation history
- Tracing, quality monitoring, cost monitoring, and drift detection
- Authentication, authorization, secrets management, and audit logs
- Containerized deployment and autoscaling where justified

Kubernetes is not required for this local prototype. It becomes relevant only when deployment scale, availability, isolation, or operational standards justify the additional complexity.

## Limitations

- The current labeled dataset is intentionally small.
- Qwen3 4B prioritizes local cost and accessibility over frontier-model quality.
- Exact RACI matching can penalize semantically equivalent stakeholder names.
- Local latency depends on the developer machine and current resource usage.
- Live GitHub issues require manual or trusted labels for quantitative accuracy evaluation.
- A multi-agent workflow can amplify an incorrect assumption if review prompts are weak.

## Next steps

- Complete and test live GitHub issue ingestion.
- Expand the labeled dataset with ambiguous and adversarial cases.
- Add semantic ownership scoring and calibration metrics.
- Capture exact token usage from the model runtime.
- Add repeated runs to measure output stability.
- Add human-review feedback and error analysis.
- Compare multiple local and hosted models under the same evaluation harness.

## Responsible use

This system recommends triage decisions; it should not automatically assign critical production incidents without appropriate validation and human oversight. Low-confidence predictions, missing business-impact data, and ambiguous ownership should be routed for review.
