#!/usr/bin/env python3
"""
Careful collection script: runs each topic one at a time with extra
inter-topic pauses to stay well within arXiv rate limits.

Run from the repo root:
    python collect_careful.py
"""
from __future__ import annotations

import subprocess
import sys
import time
import random
import json
from pathlib import Path


CONFIG = "config/agent_topics_careful.toml"
DAYS = 365
MAX_RESULTS = 60          # per topic per run
INTER_TOPIC_PAUSE = (45, 90)   # seconds (random range) between topics
LOG_LEVEL = "INFO"

# ── topic ordering: missing first, then underrepresented ──────────────────────
# These are the categories with NO papers yet (12 new + 2 brand-new directions)
NEW_TOPICS = [
    "workflow_orchestration_agents",
    "self_evolving_agents",
    "multimodal_agents",
    "gui_computer_control_agents",
    "agent_protocol_infrastructure",
    "agent_security_privacy",
    "scientific_discovery_agents",
    "healthcare_medical_agents",
    "education_tutoring_agents",
    "finance_business_agents",
    "social_simulation_agents",
    "personal_assistant_agents",
    "data_science_analytics_agents",
    "game_environment_agents",
]

# Existing categories ordered by how few papers they have
EXISTING_TOPICS = [
    "agentic_rl_agents",        # 1
    "rag_memory_agents",        # 2
    "web_agents",               # 4
    "embodied_robot_agents",    # 6
    "software_engineering_agents",  # 5
    "evaluation_safety_agents", # 4
    "multi_agent_systems",      # 36
    "tool_use_agents",          # 44
    "planning_reasoning_agents",# 50
    "llm_agents",               # 64
]

ALL_TOPICS = NEW_TOPICS + EXISTING_TOPICS


def get_existing_arxiv_ids() -> set[str]:
    """Load all arxiv IDs already in the index to report dedup stats."""
    index_path = Path("data/index/papers_index.json")
    if not index_path.exists():
        return set()
    data = json.loads(index_path.read_text(encoding="utf-8"))
    papers = data.get("papers", data)
    return set(papers.keys())


def run_topic(topic: str, existing_before: set[str]) -> dict:
    """Run the CLI for one topic and return a summary dict."""
    cmd = [
        sys.executable, "-m", "arxiv_agent",
        "--config", CONFIG,
        "--log-level", LOG_LEVEL,
        "run",
        "--topic", topic,
        "--max-results", str(MAX_RESULTS),
        "--days", str(DAYS),
    ]
    print(f"\n{'='*60}")
    print(f"[TOPIC] {topic}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    new_ids = get_existing_arxiv_ids() - existing_before
    return {
        "topic": topic,
        "returncode": result.returncode,
        "new_papers": len(new_ids),
    }


def main() -> None:
    print("arXiv careful collection starting…")
    print(f"Config: {CONFIG}  |  Days: {DAYS}  |  MaxResults/topic: {MAX_RESULTS}")
    print(f"Inter-topic pause: {INTER_TOPIC_PAUSE[0]}–{INTER_TOPIC_PAUSE[1]}s\n")

    results = []
    for i, topic in enumerate(ALL_TOPICS):
        existing = get_existing_arxiv_ids()
        summary = run_topic(topic, existing)
        results.append(summary)
        print(f"  → new papers this run: {summary['new_papers']}  |  rc={summary['returncode']}")

        if i < len(ALL_TOPICS) - 1:
            pause = random.uniform(*INTER_TOPIC_PAUSE)
            print(f"  Pausing {pause:.0f}s before next topic…")
            time.sleep(pause)

    print("\n" + "="*60)
    print("COLLECTION COMPLETE")
    print("="*60)
    total_new = sum(r["new_papers"] for r in results)
    print(f"Total new papers across all topics: {total_new}")
    for r in results:
        status = "✓" if r["returncode"] == 0 else "✗"
        print(f"  {status} {r['topic']:40s}  +{r['new_papers']} new")


if __name__ == "__main__":
    main()
