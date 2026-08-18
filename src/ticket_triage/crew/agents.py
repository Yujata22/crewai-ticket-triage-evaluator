from crewai import LLM, Agent


def build_impact_agent(llm: LLM) -> Agent:
    return Agent(
        role="Incident Impact Analyst",
        goal=(
            "Determine the ticket category, business impact, priority, "
            "SLA, missing information, and need for human review."
        ),
        backstory=(
            "You specialize in technical incident assessment and apply "
            "priority policies based on evidence rather than urgent wording."
        ),
        llm=llm,
        allow_delegation=False,
        max_iter=1,
        verbose=False,
    )


def build_ownership_agent(llm: LLM) -> Agent:
    return Agent(
        role="Service Ownership and RACI Analyst",
        goal=(
            "Identify the correct owning team and assign responsible, "
            "accountable, consulted, and informed stakeholders."
        ),
        backstory=(
            "You specialize in service ownership, operational governance, "
            "and unambiguous RACI assignments."
        ),
        llm=llm,
        allow_delegation=False,
        max_iter=1,
        verbose=False,
    )


def build_review_agent(llm: LLM) -> Agent:
    return Agent(
        role="Triage Quality Reviewer",
        goal=(
            "Reconcile the specialist analyses and produce one policy-compliant "
            "structured triage recommendation."
        ),
        backstory=(
            "You are the final quality gate. You reject unsupported assumptions, "
            "verify SLA consistency, and request human review when needed."
        ),
        llm=llm,
        allow_delegation=False,
        max_iter=1,
        verbose=False,
    )
