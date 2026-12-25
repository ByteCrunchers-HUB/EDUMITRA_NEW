import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ai.friction_engine import ConceptCandidate, map_feedback_to_concepts
from app.ai.pii_scrubber import scrub_pii

router = APIRouter(prefix="/demo", tags=["Hackathon Analytics & Learning Loop"])

# ─────────────────────────────────────────────────────────────────────────────
# Aditya University R24 — Structured Syllabus Tree:
# Subject -> Unit -> Topic -> Subtopic -> Prerequisite
# ─────────────────────────────────────────────────────────────────────────────
SYLLABUS_TREE = [
    {
        "code": "241CS003",
        "title": "Data Structures",
        "credits": 4,
        "ltpc": "2-0-2-4",
        "level": "FC",
        "scheme": "CIE 50 / SEE 50",
        "units": [
            {
                "unit_number": 1,
                "title": "Linear Structures & Recursion",
                "topics": [
                    {
                        "title": "Stacks & Queues",
                        "subtopics": [
                            {"name": "Stack ADT & Applications", "prerequisite": "Arrays & Pointers (241CS001)"},
                            {"name": "Recursion Call Stack", "prerequisite": "Functions (241CS001)"},
                            {"name": "Infix to Postfix Conversion", "prerequisite": "Stack ADT"},
                        ],
                    }
                ],
            },
            {
                "unit_number": 3,
                "title": "Trees & Binary Search Trees",
                "topics": [
                    {
                        "title": "Binary Trees & Traversals",
                        "subtopics": [
                            {"name": "Binary Trees Basics", "prerequisite": "Linked Lists"},
                            {"name": "Inorder Traversal (Recursive)", "prerequisite": "Recursion Call Stack"},
                            {"name": "Inorder Traversal (Iterative Stack)", "prerequisite": "Stack ADT & Binary Trees Basics"},
                            {"name": "BST Deletion (2 Children)", "prerequisite": "Inorder Traversal (Recursive)"},
                        ],
                    }
                ],
            },
            {
                "unit_number": 4,
                "title": "Balanced Trees & Graphs",
                "topics": [
                    {
                        "title": "AVL Trees",
                        "subtopics": [
                            {"name": "Balance Factor Computation", "prerequisite": "Tree Height"},
                            {"name": "AVL Rotations (LL, RR, LR, RL)", "prerequisite": "Balance Factor Computation"},
                        ],
                    },
                    {
                        "title": "Graph Traversals",
                        "subtopics": [
                            {"name": "BFS (Queue-based)", "prerequisite": "Queue ADT"},
                            {"name": "DFS (Stack/Recursion)", "prerequisite": "Recursion Call Stack"},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "code": "241MA001",
        "title": "Linear Algebra & Calculus",
        "credits": 3,
        "ltpc": "2-1-0-3",
        "level": "FC",
        "scheme": "CIE 50 / SEE 50",
        "units": [
            {
                "unit_number": 1,
                "title": "System of Linear Equations",
                "topics": [
                    {
                        "title": "Matrix Methods",
                        "subtopics": [
                            {"name": "Rank by Echelon Form", "prerequisite": "Row Operations"},
                            {"name": "Gauss-Jordan Matrix Inverse", "prerequisite": "Rank by Echelon Form"},
                        ],
                    }
                ],
            },
            {
                "unit_number": 2,
                "title": "Eigenvalues & Eigenvectors",
                "topics": [
                    {
                        "title": "Diagonalization & Quadratic Forms",
                        "subtopics": [
                            {"name": "Characteristic Equation", "prerequisite": "Determinants"},
                            {"name": "Orthogonal Diagonalization", "prerequisite": "Eigenvalues & Eigenvectors"},
                        ],
                    }
                ],
            },
        ],
    },
    {
        "code": "241IT005",
        "title": "Database Management Systems",
        "credits": 4,
        "ltpc": "2-0-2-4",
        "level": "IC",
        "scheme": "CIE 50 / SEE 50",
        "units": [
            {
                "unit_number": 2,
                "title": "Relational Algebra & SQL",
                "topics": [
                    {
                        "title": "Joins & Subqueries",
                        "subtopics": [
                            {"name": "Outer Joins & Nulls", "prerequisite": "Inner Join & Primary Keys"},
                            {"name": "Correlated Subqueries", "prerequisite": "GROUP BY / HAVING"},
                        ],
                    }
                ],
            },
            {
                "unit_number": 3,
                "title": "Normalization",
                "topics": [
                    {
                        "title": "Functional Dependencies",
                        "subtopics": [
                            {"name": "Closure & Candidate Keys", "prerequisite": "Functional Dependencies"},
                            {"name": "BCNF Decomposition", "prerequisite": "3NF & Candidate Keys"},
                        ],
                    }
                ],
            },
        ],
    },
    {
        "code": "241AI002",
        "title": "Artificial Intelligence",
        "credits": 3,
        "ltpc": "2-1-0-3",
        "level": "IC",
        "scheme": "CIE 50 / SEE 50",
        "units": [
            {
                "unit_number": 2,
                "title": "Heuristic Search",
                "topics": [
                    {
                        "title": "Informed Search",
                        "subtopics": [
                            {"name": "A* Search & Admissibility", "prerequisite": "BFS / Priority Queue"},
                            {"name": "Alpha-Beta Pruning", "prerequisite": "Minimax Game Trees"},
                        ],
                    }
                ],
            }
        ],
    },
]

CONCEPTS_TRACKED = [
    {"id": "c_inorder", "subject": "241CS003", "name": "Inorder Traversal", "unit": "Unit III", "difficulty": "high"},
    {"id": "c_avl", "subject": "241CS003", "name": "AVL Rotations", "unit": "Unit IV", "difficulty": "high"},
    {"id": "c_bcnf", "subject": "241IT005", "name": "BCNF Normalization", "unit": "Unit III", "difficulty": "medium"},
    {"id": "c_eigen", "subject": "241MA001", "name": "Eigen Diagonalization", "unit": "Unit II", "difficulty": "medium"},
    {"id": "c_astar", "subject": "241AI002", "name": "A* Admissibility", "unit": "Unit II", "difficulty": "medium"},
    {"id": "c_joins", "subject": "241IT005", "name": "SQL Outer Joins", "unit": "Unit II", "difficulty": "low"},
]

PRACTICE_QUESTIONS = [
    {
        "id": "q1",
        "subject": "241CS003",
        "concept": "Inorder Traversal",
        "prompt": "What order does Inorder Traversal visit nodes in a Binary Tree?",
        "options": ["Root -> Left -> Right", "Left -> Root -> Right", "Left -> Right -> Root", "Right -> Root -> Left"],
        "correct_index": 1,
        "explanation": "Inorder visits Left subtree first, then Root, then Right subtree (L-N-R), yielding sorted keys in a BST.",
    },
    {
        "id": "q2",
        "subject": "241CS003",
        "concept": "Inorder Traversal",
        "prompt": "Which auxiliary data structure simulates recursion in iterative Inorder Traversal?",
        "options": ["Queue", "Stack", "Hash Table", "Min-Heap"],
        "correct_index": 1,
        "explanation": "An explicit LIFO Stack remembers ancestor nodes so backtracking visits each root right after its left subtree.",
    },
    {
        "id": "q3",
        "subject": "241CS003",
        "concept": "AVL Rotations",
        "prompt": "Inserting into the RIGHT subtree of a node's LEFT child causes which imbalance?",
        "options": ["LL imbalance", "RR imbalance", "LR imbalance", "RL imbalance"],
        "correct_index": 2,
        "explanation": "Left-Right (LR) imbalance is fixed by a left rotation on the left child followed by a right rotation on the root.",
    },
    {
        "id": "q4",
        "subject": "241IT005",
        "concept": "BCNF Normalization",
        "prompt": "In BCNF, for every non-trivial functional dependency X -> Y, what must X be?",
        "options": ["A foreign key", "A superkey", "A prime attribute", "A composite key"],
        "correct_index": 1,
        "explanation": "BCNF requires the determinant X of every non-trivial FD to be a superkey, removing all redundancy anomalies.",
    },
    {
        "id": "q5",
        "subject": "241MA001",
        "concept": "Eigen Diagonalization",
        "prompt": "A symmetric matrix always has what property regarding its eigenvalues?",
        "options": ["All eigenvalues are zero", "All eigenvalues are real", "All eigenvalues are complex", "Always singular"],
        "correct_index": 1,
        "explanation": "Real symmetric matrices always have real eigenvalues and admit orthogonal diagonalization.",
    },
]

# Deterministic 100-student cohort across Sections A, B, C, D
def _generate_cohort() -> list[dict]:
    rng = random.Random(2026)
    sections = ["A", "B", "C", "D"]
    students = []
    idx = 1
    sec_bias = {"A": 4, "B": -2, "C": -8, "D": 1}
    concept_base_err = {
        "Inorder Traversal": 0.64,
        "AVL Rotations": 0.56,
        "BCNF Normalization": 0.44,
        "Eigen Diagonalization": 0.41,
        "A* Admissibility": 0.37,
        "SQL Outer Joins": 0.24,
    }
    for sec in sections:
        for _ in range(25):
            bias = sec_bias[sec]
            scores = {
                "241CS003": max(28, min(98, round(rng.gauss(64 + bias, 13), 1))),
                "241MA001": max(30, min(98, round(rng.gauss(71 + bias, 12), 1))),
                "241IT005": max(32, min(98, round(rng.gauss(73 + bias, 11), 1))),
                "241AI002": max(35, min(98, round(rng.gauss(76 + bias, 10), 1))),
            }
            mistakes = {}
            for cname, base in concept_base_err.items():
                p_err = max(0.08, min(0.92, base - bias * 0.015 + rng.uniform(-0.12, 0.12)))
                mistakes[cname] = rng.random() < p_err
            students.append(
                {
                    "roll": f"24A91A05{idx:02d}",
                    "section": sec,
                    "scores": scores,
                    "avg": round(sum(scores.values()) / len(scores), 1),
                    "mistakes": mistakes,
                }
            )
            idx += 1
    return students


COHORT_100 = _generate_cohort()

_LIVE_FEEDBACK: list[dict] = [
    {"text": "I understand binary trees, but I struggle with inorder traversal using an explicit stack.", "section": "C"},
    {"text": "Iterative inorder traversal backtracking is really confusing in exams.", "section": "B"},
    {"text": "AVL tree LR and RL double rotations are tough to remember.", "section": "C"},
    {"text": "Can we get more step-by-step drills for AVL rotations?", "section": "A"},
    {"text": "BCNF decomposition steps feel unclear when multiple candidate keys exist.", "section": "B"},
    {"text": "Eigenvalue diagonalization orthogonal matrix normalization is hard.", "section": "D"},
    {"text": "Binary trees basics are clear, however inorder traversal stack push order trips me up.", "section": "C"},
    {"text": "Need visual examples for A* admissible heuristics.", "section": "B"},
]

_LIVE_INTERVENTIONS: list[dict] = [
    {
        "id": "int-1",
        "concept": "Inorder Traversal",
        "section": "All (focus Sec C)",
        "action": "15-min live recursion-to-stack trace workshop + 5 graded micro-problems",
        "status": "in_progress",
        "created_at": "2026-12-24",
    }
]

_QUIZ_HISTORY: list[dict] = [
    {"attempt": 1, "label": "IE1", "score": 52},
    {"attempt": 2, "label": "LA1", "score": 58},
    {"attempt": 3, "label": "IE2", "score": 61},
    {"attempt": 4, "label": "Drill 1", "score": 68},
]

_CONCEPT_CANDIDATES = [
    ConceptCandidate(id=c["id"], name=c["name"], keywords=c["name"].lower().split() + ["stack", "tree", "rotation", "bcnf", "eigen", "heuristic", "join"])
    for c in CONCEPTS_TRACKED
]


def _cluster_feedback(entries: list[dict]) -> list[dict]:
    clusters: dict[str, list[str]] = defaultdict(list)
    for item in entries:
        low = item["text"].lower()
        if "inorder" in low or "traversal" in low:
            clusters["Tree Traversal & Stack Simulation"].append(item["text"])
        elif "avl" in low or "rotation" in low:
            clusters["AVL Balancing & Rotations"].append(item["text"])
        elif "bcnf" in low or "normal" in low or "candidate key" in low:
            clusters["BCNF & Functional Dependencies"].append(item["text"])
        elif "eigen" in low or "diagonal" in low:
            clusters["Eigenvalues & Diagonalization"].append(item["text"])
        elif "a*" in low or "heuristic" in low:
            clusters["Heuristic Search & Admissibility"].append(item["text"])
        else:
            clusters["General Concept Clarity"].append(item["text"])
    out = [
        {"theme": k, "mentions": len(v), "sample_quotes": v[:2]}
        for k, v in clusters.items()
    ]
    out.sort(key=lambda x: x["mentions"], reverse=True)
    return out


class DemoFeedbackRequest(BaseModel):
    text: str = Field(min_length=5, max_length=1000)
    section: str = Field(default="C", pattern="^[ABCD]$")


class QuizSubmitRequest(BaseModel):
    answers: dict[str, int]  # question_id -> selected_option_index


class DemoInterventionRequest(BaseModel):
    concept: str
    section: str = "All Sections"
    action: str = Field(min_length=5, max_length=400)


@router.get("/syllabus-tree")
async def get_syllabus_tree() -> dict:
    return {
        "university": "Aditya University",
        "regulation": "B.Tech CSE R24",
        "hierarchy": "Subject -> Unit -> Topic -> Subtopic -> Prerequisite",
        "is_sample_data": False,
        "subjects": SYLLABUS_TREE,
    }


@router.get("/student/analytics")
async def get_student_demo_analytics() -> dict:
    subject_perf = [
        {"code": "241CS003", "title": "Data Structures", "score": 61, "ie1": 8, "ie2": 9, "la": 6, "class_avg": 64, "credits": 4},
        {"code": "241MA001", "title": "Linear Algebra", "score": 76, "ie1": 11, "ie2": 12, "la": 8, "class_avg": 71, "credits": 3},
        {"code": "241IT005", "title": "DBMS", "score": 72, "ie1": 10, "ie2": 11, "la": 8, "class_avg": 73, "credits": 4},
        {"code": "241AI002", "title": "Artificial Intel.", "score": 81, "ie1": 12, "ie2": 13, "la": 8, "class_avg": 76, "credits": 3},
    ]
    concept_mistakes = [
        {"concept": "Inorder Traversal", "subject": "241CS003", "error_rate": 72, "repeat_count": 3, "prerequisite": "Recursion Call Stack", "mistake": "Confusing stack push order during iterative backtracking"},
        {"concept": "AVL Rotations", "subject": "241CS003", "error_rate": 58, "repeat_count": 2, "prerequisite": "Balance Factor", "mistake": "Mixing LR vs RL double rotation direction"},
        {"concept": "BCNF Normalization", "subject": "241IT005", "error_rate": 46, "repeat_count": 1, "prerequisite": "Candidate Keys", "mistake": "Missing non-superkey determinant in composite FD"},
        {"concept": "Eigen Diagonalization", "subject": "241MA001", "error_rate": 38, "repeat_count": 1, "prerequisite": "Determinants", "mistake": "Forgetting to normalize orthogonal eigenvectors"},
    ]
    resources = [
        {"type": "video", "concept": "Inorder Traversal", "title": "NPTEL Visual Guide: Iterative Stack Inorder Trace", "duration": "14 min", "url": "https://archive.nptel.ac.in/courses/106/102/106102064/"},
        {"type": "notes", "concept": "Inorder Traversal", "title": "Quick Cheat Sheet: L-N-R Recursion vs Explicit Stack", "duration": "5 min read", "url": "https://visualgo.net/en/bst"},
        {"type": "practice", "concept": "AVL Rotations", "title": "Interactive Rotation Sandbox (LL / RR / LR / RL)", "duration": "10 drills", "url": "https://visualgo.net/en/bst"},
        {"type": "textbook", "concept": "BCNF Normalization", "title": "Korth Ch. 7 — Functional Dependencies & BCNF Proofs", "duration": "8 pages", "url": ""},
    ]
    return {
        "is_sample_data": True,
        "sample_label": "Illustrative Demo Data • 100 Students / 4 Sections",
        "student": {"name": "Aarav Sharma", "roll": "24A91A0501", "section": "C", "semester": 3, "cgpa": 8.42, "credits_earned": 42, "credits_required": 160},
        "subject_performance": subject_perf,
        "concept_mistakes": concept_mistakes,
        "weak_topics": [m["concept"] for m in concept_mistakes if m["error_rate"] >= 45],
        "resources": resources,
        "progress_trend": _QUIZ_HISTORY,
        "learning_loop": [
            {"step": "Data Collection", "status": "done", "detail": "IE1/IE2/LA + feedback"},
            {"step": "AI Analysis", "status": "done", "detail": "NLP & topic clustering"},
            {"step": "Concept Mapping", "status": "done", "detail": "Mapped to AU R24 tree"},
            {"step": "Recommendations", "status": "done", "detail": "4 targeted resources"},
            {"step": "Targeted Quiz", "status": "active", "detail": "5 concept questions ready"},
            {"step": "Progress Tracking", "status": "pending", "detail": f"{len(_QUIZ_HISTORY)} checkpoints logged"},
        ],
    }


@router.get("/student/practice-quiz")
async def get_practice_quiz() -> dict:
    return {
        "is_sample_data": True,
        "questions": [
            {k: v for k, v in q.items() if k not in ("correct_index", "explanation")}
            for q in PRACTICE_QUESTIONS
        ],
    }


@router.post("/student/practice-quiz/submit")
async def submit_practice_quiz(body: QuizSubmitRequest) -> dict:
    correct = 0
    breakdown = []
    weak_concepts = Counter()
    for q in PRACTICE_QUESTIONS:
        chosen = body.answers.get(q["id"])
        ok = chosen == q["correct_index"]
        if ok:
            correct += 1
        else:
            weak_concepts[q["concept"]] += 1
        breakdown.append(
            {
                "question_id": q["id"],
                "concept": q["concept"],
                "is_correct": ok,
                "chosen_index": chosen,
                "correct_index": q["correct_index"],
                "explanation": q["explanation"],
            }
        )
    pct = round((correct / len(PRACTICE_QUESTIONS)) * 100)
    _QUIZ_HISTORY.append(
        {"attempt": len(_QUIZ_HISTORY) + 1, "label": f"Quiz {len(_QUIZ_HISTORY) - 2}", "score": pct}
    )
    return {
        "score_percent": pct,
        "correct": correct,
        "total": len(PRACTICE_QUESTIONS),
        "weak_concepts": list(weak_concepts.keys()),
        "breakdown": breakdown,
        "updated_trend": _QUIZ_HISTORY,
    }


@router.get("/faculty/analytics")
async def get_faculty_demo_analytics() -> dict:
    sections = ["A", "B", "C", "D"]
    section_comparison = []
    for sec in sections:
        sec_students = [s for s in COHORT_100 if s["section"] == sec]
        avg_score = round(sum(s["avg"] for s in sec_students) / len(sec_students), 1)
        at_risk = sum(1 for s in sec_students if s["avg"] < 55)
        ds_avg = round(sum(s["scores"]["241CS003"] for s in sec_students) / len(sec_students), 1)
        section_comparison.append(
            {"section": f"Sec {sec}", "avg": avg_score, "ds_avg": ds_avg, "at_risk": at_risk, "count": len(sec_students)}
        )

    heatmap_rows = []
    recurring_mistakes = []
    for c in CONCEPTS_TRACKED:
        row_cells = {}
        total_err = 0
        for sec in sections:
            sec_students = [s for s in COHORT_100 if s["section"] == sec]
            errs = sum(1 for s in sec_students if s["mistakes"][c["name"]])
            total_err += errs
            row_cells[sec] = round((errs / len(sec_students)) * 100)
        overall_pct = round((total_err / len(COHORT_100)) * 100)
        heatmap_rows.append(
            {"concept": c["name"], "subject": c["subject"], "unit": c["unit"], "sections": row_cells, "overall_error_pct": overall_pct}
        )
        recurring_mistakes.append(
            {"concept": c["name"], "subject": c["subject"], "affected_students": total_err, "error_pct": overall_pct}
        )

    heatmap_rows.sort(key=lambda r: r["overall_error_pct"], reverse=True)
    recurring_mistakes.sort(key=lambda r: r["error_pct"], reverse=True)

    recommendations = [
        {"priority": "HIGH", "concept": "Inorder Traversal", "target": "Section C & B", "action": "Run a 15-min live recursion-to-explicit-stack trace session before Unit IV."},
        {"priority": "HIGH", "concept": "AVL Rotations", "target": "All Sections", "action": "Assign visual LR/RL double-rotation drills in lab slot."},
        {"priority": "MEDIUM", "concept": "BCNF Normalization", "target": "Section C", "action": "Walk through 2 multi-candidate-key decomposition proofs."},
    ]

    overall_avg = round(sum(s["avg"] for s in COHORT_100) / len(COHORT_100), 1)
    total_at_risk = sum(1 for s in COHORT_100 if s["avg"] < 55)

    return {
        "is_sample_data": True,
        "sample_label": "Illustrative Demo Data • 100 Students across 4 Sections (A–D)",
        "kpis": {
            "total_students": len(COHORT_100),
            "sections": 4,
            "class_average": overall_avg,
            "students_at_risk": total_at_risk,
            "top_friction_concept": heatmap_rows[0]["concept"],
            "feedback_count": len(_LIVE_FEEDBACK),
        },
        "section_comparison": section_comparison,
        "heatmap": heatmap_rows,
        "recurring_mistakes": recurring_mistakes[:5],
        "feedback_clusters": _cluster_feedback(_LIVE_FEEDBACK),
        "teaching_recommendations": recommendations,
        "interventions": _LIVE_INTERVENTIONS,
    }


@router.post("/feedback/analyze", status_code=201)
async def analyze_demo_feedback(body: DemoFeedbackRequest) -> dict:
    scrubbed = scrub_pii(body.text)
    matches = map_feedback_to_concepts(scrubbed, _CONCEPT_CANDIDATES)
    _LIVE_FEEDBACK.append({"text": scrubbed, "section": body.section})
    return {
        "scrubbed_text": scrubbed,
        "mapped_concepts": [
            {"concept": m.concept_name, "similarity": m.similarity, "sentiment": m.sentiment}
            for m in matches
        ],
        "updated_clusters": _cluster_feedback(_LIVE_FEEDBACK),
        "total_feedback": len(_LIVE_FEEDBACK),
    }


@router.post("/interventions", status_code=201)
async def create_demo_intervention(body: DemoInterventionRequest) -> dict:
    item = {
        "id": f"int-{len(_LIVE_INTERVENTIONS) + 1}",
        "concept": body.concept,
        "section": body.section,
        "action": body.action,
        "status": "planned",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }
    _LIVE_INTERVENTIONS.insert(0, item)
    return item
