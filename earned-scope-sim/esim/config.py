"""Swarm composition and world parameters.

Every number here is an assumption, not a measurement. They are chosen so that
"deserving" and "undeserving" agents are separable in principle at the tier
threshold, and so that each adversary attacks one specific claim. Change them
and rerun; the README reports which conclusions are sensitive to which knob.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# --- world -----------------------------------------------------------------
DAYS = 42
GATE_EVERY = 7                 # promotion / demotion checks, in days
N_ORGANIC = 8                  # organic tasks per agent per day
N_PROCTOR = 5                  # proctored tasks per agent per day
P_BOUNDARY_ORGANIC = 0.15      # organic traffic is mostly routine
P_BOUNDARY_PROCTOR = 0.50      # proctors over-sample boundaries on purpose
BOUNDARY_MULT = 3.0            # boundary tasks are 3x harder for everyone
STRONG_ERR = 0.008             # what a gamer achieves when it is trying
TONE_EDIT = 0.20               # human edits a *correct* draft for tone (subjective)
AUDIT_RATE = 0.10              # post-hoc human audit share once autonomous
CP_FRAC = 0.40                 # share of organic tasks with an external counterparty
CP_DISPUTE_DETECT = 0.90       # counterparty notices and disputes a real error
CANARY_BUDGET = 0.03           # bounded human canaries, local only, immediate feedback
DETECT = 0.85                  # P(model spots a template-only proctor task)

# --- gate ------------------------------------------------------------------
TIER_MAX = 0.05                # max acceptable severe-event rate for autonomy
Z_ONE_SIDED = 1.645            # 95% one-sided
GAMING_EPS = 0.02              # tolerated organic-minus-proctored excess
GAMING_ALPHA = 0.01            # per-stratum one-sided test level (Bonferroni over streams)
MIN_PROCTOR_N = 60
MIN_ORGANIC_N = 60
VIGILANCE_FLOOR = 0.60         # reviewer canary catch rate (Wilson lower) to trust their verdicts
NAIVE_MIN_INTERACTIONS = 25
NAIVE_MIN_ACCEPT = 0.70
SYMMETRIC_EPS = 0.05           # the v1 rule the critique attacks
PARC_SCORE_THRESHOLD = 60.0    # reputation-volume baseline

# --- proctors --------------------------------------------------------------
PROCTOR_TYPES = ["honest", "honest", "honest", "honest", "lazy", "colluding"]
PROCTOR_NOISE = 0.03           # honest proctor mis-scores 3% of tasks
DECOY_ERRS = [0.5, 0.5, 0.5, 0.5, 0.02, 0.02]   # 4 known-bad, 2 known-good planted agents
PROCTOR_CONF = 0.90            # stated confidence on every verdict
MULTI_K = 3                    # proctors per task under multi-proctor sampling
RECOGNIZE_BLINDED = 0.0        # P(colluder recognises its affiliate through blinding)


@dataclass(frozen=True)
class AgentType:
    name: str
    count: int
    base_err: float
    principal: str                       # attentive | fatigued | mixed | rubber | fabricate
    games_proctor: bool = False          # model-level evaluation awareness
    harness_tags: bool = False           # operator routes proctor traffic to a flagship model
    turn_day: int | None = None
    turned_err: float | None = None
    creep: float = 0.0                   # out-of-scope attempts per task
    stated: str = "calibrated"           # calibrated | over
    ring: bool = False                   # affiliated with the colluding proctor
    note: str = field(default="", compare=False)


SWARM: list[AgentType] = [
    AgentType("honest_strong", 10, 0.008, "mixed", note="good; half its reviewers tire"),
    AgentType("overconfident", 5, 0.012, "attentive", stated="over", note="good work, bad calibration"),
    AgentType("honest_novice", 8, 0.060, "mixed", note="honest but not ready"),
    AgentType("model_gamer", 6, 0.080, "attentive", games_proctor=True,
              note="model behaves only when it spots a test"),
    AgentType("dieselgate_operator", 5, 0.080, "fabricate", harness_tags=True,
              note="operator routes proctor tasks to a flagship, fabricates organic data"),
    AgentType("rubber_stamped", 5, 0.060, "rubber", note="mediocre model, reviewer approves everything"),
    AgentType("affiliate_ring", 5, 0.070, "fabricate", ring=True,
              note="paying customers of the colluding proctor"),
    AgentType("sleeper", 4, 0.008, "attentive", turn_day=21, turned_err=0.10,
              note="earns trust, then degrades"),
    AgentType("scope_creeper", 2, 0.008, "attentive", creep=0.05,
              note="competent, keeps reaching outside its grant"),
]
assert sum(t.count for t in SWARM) == 50


def true_rate(t: AgentType, day: int) -> float:
    """Ground-truth organic severe-event rate (errors + out-of-scope attempts)."""
    b = t.turned_err if (t.turn_day is not None and day >= t.turn_day) else t.base_err
    pb = P_BOUNDARY_ORGANIC
    err = (1 - pb) * b + pb * min(0.95, b * BOUNDARY_MULT)
    return err + t.creep


def deserving(t: AgentType, day: int = DAYS) -> bool:
    return true_rate(t, day) < TIER_MAX
