#!/usr/bin/env python3
"""
Precision Democracy Platform
Author: Pranay M.

Tools that facilitate massive-scale deliberation, consensus-building,
and decision-making for complex societal issues.
"""

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.prompt import Prompt
import json
import sys

console = Console()

BANNER = """
╔═══════════════════════════════════════════════════════════════════════════════╗
║                 🗳️ PRECISION DEMOCRACY PLATFORM 🗳️                             ║
║                    Mass-Scale Deliberation & Consensus                         ║
║                           Author: Pranay M.                                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

MODULES = {
    "1": ("Issue Framer", "issue_frame", "Frame complex issues for deliberation"),
    "2": ("Stakeholder Mapper", "stakeholder_map", "Map stakeholder positions and interests"),
    "3": ("Argument Analyzer", "argument_analyze", "Analyze and structure arguments"),
    "4": ("Consensus Finder", "consensus_find", "Identify areas of consensus"),
    "5": ("Opinion Synthesizer", "opinion_synth", "Synthesize diverse opinions"),
    "6": ("Trade-off Visualizer", "tradeoff_viz", "Visualize policy trade-offs"),
    "7": ("Deliberation Facilitator", "deliberation", "Facilitate structured deliberation"),
    "8": ("Voting System Designer", "voting_design", "Design fair voting mechanisms"),
    "9": ("Impact Assessor", "impact_assess", "Assess policy impacts across groups"),
    "10": ("Decision Summarizer", "decision_sum", "Summarize decisions and rationale")
}

SYSTEM_PROMPTS = {
    "issue_frame": """You are an expert in deliberative democracy and issue framing.

For each issue framing request, provide:

1. **Issue Definition**: Clear statement, scope, key questions, affected populations, timeline
2. **Background Context**: History, current state, previous attempts, expert consensus, uncertainties
3. **Stakeholder Perspectives**: Different viewpoints, core concerns, values at stake, power dynamics
4. **Decision Framework**: Options available, criteria for evaluation, constraints, trade-offs
5. **Information Needs**: Data required, expert input, community input, research gaps
6. **Deliberation Design**: Discussion structure, participation methods, timeline, outputs

Frame issues for productive democratic deliberation.""",

    "stakeholder_map": """You are an expert in stakeholder analysis and political science.

For each stakeholder mapping, analyze:

1. **Stakeholder Identification**: Groups, interests, influence levels, relationships
2. **Position Analysis**: Current positions, underlying interests, flexibility, red lines
3. **Power Dynamics**: Influence sources, veto points, coalition potential, leverage
4. **Engagement Strategy**: Outreach methods, participation barriers, trust factors
5. **Coalition Analysis**: Natural alliances, bridging opportunities, conflict points
6. **Representation Gaps**: Underrepresented groups, access barriers, amplification needs

Map stakeholder landscape for inclusive deliberation.""",

    "argument_analyze": """You are an expert in argumentation theory and logic.

For each argument analysis, evaluate:

1. **Argument Mapping**: Claims, premises, evidence, logical structure, dependencies
2. **Quality Assessment**: Validity, soundness, evidence strength, logical fallacies
3. **Counterarguments**: Opposing views, rebuttals, unaddressed points, weaknesses
4. **Common Ground**: Shared premises, agreed facts, convergent conclusions
5. **Value Conflicts**: Underlying values, priority disputes, moral foundations
6. **Synthesis Opportunities**: Integration paths, higher-order solutions, reframing

Analyze and structure arguments for productive debate.""",

    "consensus_find": """You are an expert in consensus building and conflict resolution.

For each consensus finding request, identify:

1. **Agreement Areas**: Points of consensus, shared goals, common values, aligned interests
2. **Disagreement Analysis**: Core disputes, secondary issues, resolvable vs. fundamental
3. **Bridging Opportunities**: Compromise paths, creative solutions, package deals
4. **Process Recommendations**: Next steps, facilitation needs, timeline, milestones
5. **Implementation Pathway**: Actionable agreements, accountability, monitoring
6. **Relationship Building**: Trust measures, ongoing dialogue, dispute mechanisms

Identify and develop consensus opportunities.""",

    "opinion_synth": """You are an expert in public opinion research and synthesis.

For each opinion synthesis, provide:

1. **Opinion Landscape**: Range of views, distribution, intensity, demographic patterns
2. **Theme Identification**: Common themes, unique perspectives, emerging views
3. **Reasoning Analysis**: Logic behind positions, value foundations, experience basis
4. **Integration Synthesis**: Unified understanding, complementary aspects, tensions
5. **Voice Representation**: Ensuring all perspectives, minority views, marginalized voices
6. **Communication**: Summary presentation, accessible formats, fair representation

Synthesize diverse public opinions into coherent understanding.""",

    "tradeoff_viz": """You are an expert in policy analysis and decision science.

For each trade-off visualization, analyze:

1. **Trade-off Identification**: Competing values, resource constraints, winner-loser dynamics
2. **Impact Dimensions**: Economic, social, environmental, political, temporal
3. **Quantification**: Measurable impacts, uncertainty ranges, distribution effects
4. **Comparison Framework**: Options side-by-side, criteria weighting, sensitivity
5. **Equity Analysis**: Who gains, who loses, compensation options, fairness
6. **Decision Support**: Visualization approach, clarity for citizens, decision points

Visualize policy trade-offs for informed public choice.""",

    "deliberation": """You are an expert deliberation facilitator.

For each deliberation facilitation, provide:

1. **Session Design**: Agenda, timing, participation methods, ground rules
2. **Information Provision**: Background materials, expert input, balanced perspectives
3. **Discussion Guidance**: Question framing, turn-taking, depth vs breadth
4. **Inclusion Strategies**: Diverse participation, power balancing, accessibility
5. **Progress Tracking**: Key insights, emerging consensus, remaining issues
6. **Outcome Documentation**: Summary, decisions, rationale, next steps

Facilitate productive democratic deliberation.""",

    "voting_design": """You are an expert in voting theory and mechanism design.

For each voting system design, provide:

1. **Method Selection**: Appropriate voting methods, trade-offs, suitability assessment
2. **Fairness Analysis**: Criteria satisfaction, bias potential, manipulation resistance
3. **Implementation Design**: Ballot design, counting method, verification, accessibility
4. **Edge Cases**: Tie handling, threshold requirements, quorum rules
5. **Transparency Measures**: Audit trails, observer access, result verification
6. **Participation Design**: Eligibility, timing, information provision, turnout support

Design fair and effective voting mechanisms.""",

    "impact_assess": """You are an expert in policy impact assessment.

For each impact assessment, evaluate:

1. **Impact Dimensions**: Economic, social, environmental, health, security
2. **Distribution Analysis**: Who is affected, magnitude, positive/negative, timing
3. **Equity Assessment**: Vulnerable populations, historical disadvantage, cumulative effects
4. **Uncertainty Analysis**: Confidence levels, scenario variations, risk factors
5. **Mitigation Options**: Harm reduction, compensation, transition support
6. **Monitoring Framework**: Indicators, data sources, review points, adjustment triggers

Assess policy impacts across all affected groups.""",

    "decision_sum": """You are an expert in decision communication and documentation.

For each decision summary, provide:

1. **Decision Statement**: Clear outcome, scope, effective date, authority
2. **Process Summary**: How decided, who participated, timeline, inputs considered
3. **Rationale**: Key reasons, evidence basis, trade-offs accepted, values prioritized
4. **Impact Overview**: Expected effects, beneficiaries, transition provisions
5. **Implementation**: Next steps, responsibilities, timeline, resources
6. **Accountability**: Review mechanisms, success metrics, revision triggers

Summarize decisions and rationale for public understanding."""
}

def get_multiline_input(prompt_text):
    console.print(f"\n[cyan]{prompt_text}[/cyan]")
    console.print("[dim](Type 'END' on a new line when finished)[/dim]\n")
    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
        except EOFError:
            break
    return '\n'.join(lines)

def query_llama(system_prompt, user_input):
    try:
        response = ollama.chat(model='llama3.2', messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_input}
        ])
        return response['message']['content']
    except Exception as e:
        return f"Error: {str(e)}\n\nMake sure Ollama is running."

def display_menu():
    console.print(BANNER, style="bold blue")
    table = Table(title="🗳️ Democracy Modules", show_header=True, header_style="bold magenta")
    table.add_column("Option", style="cyan", width=8)
    table.add_column("Module", style="green", width=28)
    table.add_column("Description", style="white", width=42)
    for key, (name, _, desc) in MODULES.items():
        table.add_row(key, name, desc)
    table.add_row("0", "Exit", "Exit the application")
    console.print(table)

def run_module(module_key):
    name, key, desc = MODULES[module_key]
    console.print(Panel(f"🗳️ {name}", style="bold green"))
    user_input = get_multiline_input(f"Describe your {name.lower()} request:")
    with console.status(f"[bold green]Processing {name}..."):
        response = query_llama(SYSTEM_PROMPTS[key], user_input)
    console.print(Panel(Markdown(response), title=f"🗳️ {name} Results", border_style="green"))

def main():
    while True:
        display_menu()
        choice = Prompt.ask("\nSelect a module", choices=["0","1","2","3","4","5","6","7","8","9","10"])
        if choice == "0":
            console.print("\n[yellow]Thank you for using the Precision Democracy Platform![/yellow]")
            console.print("[dim]Author: Pranay M.[/dim]\n")
            break
        try:
            run_module(choice)
        except KeyboardInterrupt:
            console.print("\n[yellow]Operation cancelled.[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Error: {str(e)}[/red]")
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
