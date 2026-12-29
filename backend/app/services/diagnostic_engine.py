import uuid
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field

DEMONSTRATED, DEVELOPING, NEEDS_ATTENTION, NOT_ASSESSED = (
    "demonstrated", "developing", "needs_attention", "not_assessed",
)

EXPRESSION_SPECIFIC = "expression_specific"  
BASIC_DIFFICULTY = "basic_difficulty" 


@dataclass(frozen=True)
class Rules:
    initial_questions: int = 3
    max_questions: int = 5
    demonstrated_accuracy: float = 0.8
    attention_accuracy: float = 0.4
    misconception_trigger: int = 2

    def __post_init__(self):
        if not 1 <= self.initial_questions <= self.max_questions:
            raise ValueError("Need 1 <= initial_questions <= max_questions")
        if not 0 <= self.attention_accuracy < self.demonstrated_accuracy <= 1:
            raise ValueError("Need 0 <= attention_accuracy < demonstrated_accuracy <= 1")


@dataclass(frozen=True)
class Signal:
    code: str
    family: str | None


@dataclass(frozen=True)
class Answered:
    question_id: uuid.UUID
    is_correct: bool
    signals: tuple[Signal, ...] = () 


@dataclass(frozen=True)
class Candidate:
    id: uuid.UUID
    difficulty: int
    code: str | None


@dataclass(frozen=True)
class SkillPlan:
    skill_id: uuid.UUID
    questions: tuple[uuid.UUID, ...]  
    probes: dict[str, uuid.UUID] = field(default_factory=dict)  


@dataclass(frozen=True)
class SignalCount:
    code: str
    family: str | None
    count: int


@dataclass(frozen=True)
class FollowUp:
    question_id: uuid.UUID
    is_correct: bool
    finding: str
    codes: tuple[str, ...]


@dataclass(frozen=True)
class SuspectedFamily:
    family: str
    count: int
    codes: tuple[str, ...]
    follow_up: FollowUp | None


@dataclass(frozen=True)
class SkillSummary:
    status: str
    answered: int
    correct: int
    accuracy: float | None
    signals: tuple[SignalCount, ...]
    suspected: tuple[SuspectedFamily, ...]


def choose_questions(pool: Sequence[Candidate], rules: Rules) -> list[uuid.UUID]:
    """The questions to ask, in order. The first ones are spread across the difficulty range."""
    ordered = sorted(pool, key=lambda q: (q.difficulty, q.code or "", str(q.id)))
    n, k = len(ordered), rules.initial_questions
    if n <= k:
        first = list(range(n))
    elif k == 1:
        first = [(n - 1) // 2]
    else:
        first = sorted({round(i * (n - 1) / (k - 1)) for i in range(k)})
    rest = [i for i in range(n) if i not in first]
    return [ordered[i].id for i in first + rest][: rules.max_questions]


def classify(correct: int, answered: int, rules: Rules) -> str:
    accuracy = correct / answered
    if accuracy >= rules.demonstrated_accuracy:
        return DEMONSTRATED
    if accuracy <= rules.attention_accuracy:
        return NEEDS_ATTENTION
    return DEVELOPING


def wants_more(correct: int, answered: int, available: int, rules: Rules) -> bool:
    """Is another regular question needed? `available` is how many regular questions can be asked in all."""
    if answered >= available:
        return False
    if answered < rules.initial_questions:
        return True
    if correct in (0, answered):  
        return False
    left = available - answered  
    return len({classify(correct + won, available, rules) for won in range(left + 1)}) > 1


def suspected_families(regular: Sequence[Answered], rules: Rules) -> list[tuple[str, int, tuple[str, ...]]]:
    """Families with at least `misconception_trigger` wrong answers: (family, count, codes)."""
    counts: dict[str, int] = defaultdict(int)
    codes: dict[str, set[str]] = defaultdict(set)
    for answer in regular:
        if answer.is_correct:
            continue
        for family in {s.family for s in answer.signals if s.family}:
            counts[family] += 1  # one wrong answer counts once per family
            codes[family] |= {s.code for s in answer.signals if s.family == family}
    found = [(f, counts[f], tuple(sorted(codes[f]))) for f in counts if counts[f] >= rules.misconception_trigger]
    return sorted(found, key=lambda item: (-item[1], item[0]))


def next_question(
    plan: SkillPlan, answers: Sequence[Answered], rules: Rules
) -> tuple[uuid.UUID, bool] | None:


    regular_ids = set(plan.questions)
    regular = [a for a in answers if a.question_id in regular_ids]
    correct = sum(a.is_correct for a in regular)
    if wants_more(correct, len(regular), len(plan.questions), rules):
        return plan.questions[len(regular)], False
    asked = {a.question_id for a in answers}
    for family, _, _ in suspected_families(regular, rules):
        probe = plan.probes.get(family)
        if probe and probe not in asked:
            return probe, True
    return None


def summarize_skill(plan: SkillPlan, answers: Sequence[Answered], rules: Rules) -> SkillSummary:
    regular_ids = set(plan.questions)
    regular = [a for a in answers if a.question_id in regular_ids]
    by_id = {a.question_id: a for a in answers}
    correct, answered = sum(a.is_correct for a in regular), len(regular)

    counts: dict[tuple[str, str | None], int] = defaultdict(int)
    for answer in regular:
        for signal in answer.signals:
            counts[(signal.code, signal.family)] += 1
    signals = tuple(SignalCount(c, f, n) for (c, f), n in sorted(counts.items(), key=lambda i: (-i[1], i[0][0])))

    suspected = []
    for family, count, codes in suspected_families(regular, rules):
        probe = by_id.get(plan.probes.get(family))
        follow_up = None
        if probe:
            finding = EXPRESSION_SPECIFIC if probe.is_correct else BASIC_DIFFICULTY
            follow_up = FollowUp(probe.question_id, probe.is_correct, finding, tuple(sorted(s.code for s in probe.signals)))
        suspected.append(SuspectedFamily(family, count, codes, follow_up))

    enough = answered >= rules.initial_questions
    return SkillSummary(
        status=classify(correct, answered, rules) if enough else NOT_ASSESSED,
        answered=answered,
        correct=correct,
        accuracy=correct / answered if answered else None,
        signals=signals,
        suspected=tuple(suspected),
    )
