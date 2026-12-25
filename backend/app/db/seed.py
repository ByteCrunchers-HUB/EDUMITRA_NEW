import asyncio
from datetime import date, datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.friction_engine import compute_friction_score
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import AsyncSessionLocal, engine
from app.models import (
    AcademicIntervention,
    AcademicYear,
    Assessment,
    AssessmentScheme,
    CoPoMapping,
    Concept,
    CourseCategory,
    CourseEnrollment,
    CourseOutcome,
    Department,
    Faculty,
    Feedback,
    FeedbackConceptMapping,
    FrictionAnalysis,
    Institution,
    LearningResource,
    Prerequisite,
    Proctor,
    ProctorAssignment,
    Program,
    ProgramCreditRule,
    ProgramOutcome,
    Question,
    QuestionConcept,
    RagChunk,
    Recommendation,
    Regulation,
    Role,
    Semester,
    Student,
    StudentResponse,
    Subject,
    SyllabusUnit,
    Topic,
    User,
    UserRole,
)


async def seed_database(session: AsyncSession) -> None:
    existing = (await session.execute(select(Institution).where(Institution.code == "AU"))).scalar_one_or_none()
    if existing:
        return

    # 1. Institution & Roles
    inst = Institution(code="AU", name="Aditya University")
    session.add(inst)
    await session.flush()

    roles_map: dict[str, Role] = {}
    for r_name, desc in [
        ("student", "B.Tech Student"),
        ("faculty", "Course Faculty"),
        ("proctor", "Academic Proctor"),
        ("coordinator", "Department Academic Coordinator"),
        ("admin", "University Administrator"),
    ]:
        role = Role(name=r_name, description=desc, permissions={"role": r_name})
        session.add(role)
        roles_map[r_name] = role
    await session.flush()

    # 2. Department, Program & Regulation R24
    dept = Department(institution_id=inst.id, code="CSE", name="Computer Science and Engineering")
    session.add(dept)
    await session.flush()

    prog = Program(
        department_id=dept.id,
        code="BTECH-CSE",
        name="B.Tech Computer Science and Engineering",
        degree_type="B.Tech",
        total_credits_required=160,
    )
    session.add(prog)

    reg = Regulation(
        institution_id=inst.id,
        code="R24",
        name="Aditya University B.Tech Regulations 2024",
        effective_year=2024,
        verification_status="pending_regulation_verification",
        policy_config={
            "total_credits_standard": 160,
            "credit_source": "cse-total-syllabus_updated.pdf (page 5)",
            "cie_internal_weights": {
                "status": "pending_regulation_verification",
                "default_ie1": 15,
                "default_ie2": 15,
                "default_la": 10,
                "default_dda": 10,
            },
            "semesters": ["ODD (Jul-Nov)", "EVEN (Dec-Apr)", "SUMMER (May-Jun, Optional)"],
        },
    )
    session.add(reg)
    await session.flush()

    # 3. 11 Program Outcomes (from cse-total-syllabus_updated.pdf page 40)
    po_map: dict[str, ProgramOutcome] = {}
    for i in range(1, 12):
        code = f"PO{i}"
        po = ProgramOutcome(program_id=prog.id, code=code, description=f"Program Outcome {i}")
        session.add(po)
        po_map[code] = po

    # 4. 10 Course Categories + Verified 160-Credit Division
    cat_specs = [
        ("MCC", "Major Core Courses", 81, 81),
        ("MSC", "Minor Stream Courses", 0, 32),
        ("UEC", "University Open Elective Courses", 0, 32),
        ("MDC", "Multidisciplinary Courses", 9, 9),
        ("AEC", "Ability Enhancement Courses", 9, 9),
        ("SEC", "Skill Enhancement Courses", 9, 9),
        ("VAC", "Value Added Courses", 6, 6),
        ("SI", "Summer Internship", 4, 4),
        ("PROJ", "Full Semester Internship / Project", 10, 10),
        ("MC", "Mandatory Courses", 0, 0),
    ]
    cat_map: dict[str, CourseCategory] = {}
    for code, name, min_c, max_c in cat_specs:
        cat = CourseCategory(code=code, name=name)
        session.add(cat)
        await session.flush()
        cat_map[code] = cat
        session.add(
            ProgramCreditRule(
                program_id=prog.id,
                regulation_id=reg.id,
                category_id=cat.id,
                min_credits=min_c,
                max_credits=max_c,
            )
        )

    # 5. Assessment Schemes (50/50 and 100/0)
    scheme_50_50 = AssessmentScheme(
        regulation_id=reg.id,
        course_type="THEORY_50_50",
        cie_max=50,
        see_max=50,
        formula_config={"cie_components": ["IE1", "IE2", "LA", "DDA"], "see_components": ["SEE"]},
    )
    scheme_100_0 = AssessmentScheme(
        regulation_id=reg.id,
        course_type="WORKSHOP_100_0",
        cie_max=100,
        see_max=0,
        formula_config={"cie_components": ["DDA", "LA", "INTERNAL_PRACTICAL"], "see_components": []},
    )
    session.add_all([scheme_50_50, scheme_100_0])
    await session.flush()

    # 6. Academic Years & Semesters
    ay = AcademicYear(
        institution_id=inst.id,
        label="2025-2026",
        start_date=date(2025, 7, 1),
        end_date=date(2026, 6, 30),
    )
    session.add(ay)
    await session.flush()

    sem1 = Semester(academic_year_id=ay.id, term_type="ODD", number=1, label="Semester I (Jul-Nov)")
    sem2 = Semester(academic_year_id=ay.id, term_type="EVEN", number=2, label="Semester II (Dec-Apr)")
    sem3 = Semester(academic_year_id=ay.id, term_type="ODD", number=3, label="Semester III (Jul-Nov)")
    sem_sum = Semester(
        academic_year_id=ay.id,
        term_type="SUMMER",
        number=0,
        label="Optional Summer Term (May-Jun)",
        is_optional_summer=True,
    )
    session.add_all([sem1, sem2, sem3, sem_sum])
    await session.flush()

    # 7. Demo Users & Profiles
    pw_hash = hash_password("EduMitra@2026")

    u_student = User(institution_id=inst.id, email="student@aditya.edu.in", full_name="Aarav Sharma", password_hash=pw_hash)
    u_faculty = User(institution_id=inst.id, email="faculty@aditya.edu.in", full_name="Dr. Priya Nair", password_hash=pw_hash)
    u_proctor = User(institution_id=inst.id, email="proctor@aditya.edu.in", full_name="Prof. Rajesh Verma", password_hash=pw_hash)
    u_coord = User(institution_id=inst.id, email="coordinator@aditya.edu.in", full_name="Dr. S. Kulkarni", password_hash=pw_hash)
    session.add_all([u_student, u_faculty, u_proctor, u_coord])
    await session.flush()

    session.add_all([
        UserRole(user_id=u_student.id, role_id=roles_map["student"].id, department_id=dept.id),
        UserRole(user_id=u_faculty.id, role_id=roles_map["faculty"].id, department_id=dept.id),
        UserRole(user_id=u_proctor.id, role_id=roles_map["proctor"].id, department_id=dept.id),
        UserRole(user_id=u_proctor.id, role_id=roles_map["faculty"].id, department_id=dept.id),
        UserRole(user_id=u_coord.id, role_id=roles_map["coordinator"].id, department_id=dept.id),
        UserRole(user_id=u_coord.id, role_id=roles_map["admin"].id, department_id=dept.id),
    ])

    student = Student(
        user_id=u_student.id,
        program_id=prog.id,
        regulation_id=reg.id,
        roll_number="24A91A0501",
        batch_year=2024,
        current_semester=3,
    )
    faculty = Faculty(
        user_id=u_faculty.id,
        department_id=dept.id,
        employee_code="AU-CSE-104",
        designation="Associate Professor",
    )
    fac_proctor = Faculty(
        user_id=u_proctor.id,
        department_id=dept.id,
        employee_code="AU-CSE-112",
        designation="Assistant Professor & Proctor",
    )
    session.add_all([student, faculty, fac_proctor])
    await session.flush()

    proctor = Proctor(faculty_id=fac_proctor.id, max_mentees=20)
    session.add(proctor)
    await session.flush()
    session.add(ProctorAssignment(proctor_id=proctor.id, student_id=student.id, academic_year_id=ay.id))

    # 8. Real Courses from cse-total-syllabus_updated.pdf (p.39-41)
    s_lac = Subject(
        department_id=dept.id,
        regulation_id=reg.id,
        category_id=cat_map["MCC"].id,
        assessment_scheme_id=scheme_50_50.id,
        faculty_id=faculty.id,
        code="241MA001",
        title="Linear Algebra & Calculus",
        level="FC",
        recommended_semester=1,
        l_hours=2,
        t_hours=1,
        p_hours=0,
        credits=3.0,
        textbooks=[
            "Advanced Engineering Mathematics, R. K. Jain & S. R. K. Iyengar, 5th Ed., 2021 (ISBN 978-8184875607)",
            "Advanced Modern Engineering Mathematics, Glyn James, Pearson, 5th Ed., 2018 (ISBN 978-1292174341)",
        ],
        reference_books=[
            "Advanced Engineering Mathematics, Michael Greenberg, Pearson, 9th Ed.",
            "Higher Engineering Mathematics, H. K. Dass & R. Verma, S-Chand, 3rd Ed., 2023",
        ],
        e_learning_links=[
            "https://archive.nptel.ac.in/courses/111/104/111104137/",
            "https://www.khanacademy.org/math/linear-algebra/",
        ],
    )
    s_ppsc = Subject(
        department_id=dept.id,
        regulation_id=reg.id,
        category_id=cat_map["MCC"].id,
        assessment_scheme_id=scheme_50_50.id,
        faculty_id=faculty.id,
        code="241CS001",
        title="Programming for Problem Solving Using C",
        level="FC",
        recommended_semester=1,
        l_hours=2,
        t_hours=0,
        p_hours=2,
        credits=4.0,
    )
    s_wk = Subject(
        department_id=dept.id,
        regulation_id=reg.id,
        category_id=cat_map["MCC"].id,
        assessment_scheme_id=scheme_100_0.id,
        faculty_id=faculty.id,
        code="241ME003",
        title="Engineering Workshop",
        level="FC",
        recommended_semester=1,
        l_hours=1,
        t_hours=0,
        p_hours=1,
        credits=1.0,
    )
    s_ds = Subject(
        department_id=dept.id,
        regulation_id=reg.id,
        category_id=cat_map["MCC"].id,
        assessment_scheme_id=scheme_50_50.id,
        faculty_id=faculty.id,
        code="241CS003",
        title="Data Structures",
        level="FC",
        recommended_semester=3,
        l_hours=2,
        t_hours=0,
        p_hours=2,
        credits=4.0,
        textbooks=["Data Structures and Algorithm Analysis in C, Mark Allen Weiss, Pearson"],
        reference_books=["Fundamentals of Data Structures in C, Horowitz, Sahni, Anderson-Freed"],
        e_learning_links=["https://archive.nptel.ac.in/courses/106/102/106102064/"],
    )
    s_dbms = Subject(
        department_id=dept.id,
        regulation_id=reg.id,
        category_id=cat_map["MCC"].id,
        assessment_scheme_id=scheme_50_50.id,
        faculty_id=faculty.id,
        code="241IT005",
        title="Database Management Systems",
        level="IC",
        recommended_semester=3,
        l_hours=2,
        t_hours=0,
        p_hours=2,
        credits=4.0,
    )
    s_ai = Subject(
        department_id=dept.id,
        regulation_id=reg.id,
        category_id=cat_map["MCC"].id,
        assessment_scheme_id=scheme_50_50.id,
        faculty_id=faculty.id,
        code="241AI002",
        title="Artificial Intelligence",
        level="IC",
        recommended_semester=3,
        l_hours=2,
        t_hours=1,
        p_hours=0,
        credits=3.0,
    )
    session.add_all([s_lac, s_ppsc, s_wk, s_ds, s_dbms, s_ai])
    await session.flush()

    # Prerequisites
    session.add_all([
        Prerequisite(subject_id=s_ds.id, required_subject_id=s_ppsc.id),
        Prerequisite(subject_id=s_dbms.id, required_subject_id=s_ppsc.id),
    ])

    # Student enrollments (Sem 1 passed -> 8 credits earned; Sem 3 active -> 11 credits)
    session.add_all([
        CourseEnrollment(student_id=student.id, subject_id=s_lac.id, semester_id=sem1.id, status="passed", grade_letter="A+", grade_points=9.0),
        CourseEnrollment(student_id=student.id, subject_id=s_ppsc.id, semester_id=sem1.id, status="passed", grade_letter="O", grade_points=10.0),
        CourseEnrollment(student_id=student.id, subject_id=s_wk.id, semester_id=sem1.id, status="passed", grade_letter="A", grade_points=8.0),
        CourseEnrollment(student_id=student.id, subject_id=s_ds.id, semester_id=sem3.id, status="enrolled"),
        CourseEnrollment(student_id=student.id, subject_id=s_dbms.id, semester_id=sem3.id, status="enrolled"),
        CourseEnrollment(student_id=student.id, subject_id=s_ai.id, semester_id=sem3.id, status="enrolled"),
    ])

    # 9. Detailed COs, Units, Topics, Concepts for 241MA001 & 241CS003
    for idx, desc in enumerate([
        "Solve the system of Linear equations",
        "Calculate Eigen values and Eigen vectors",
        "Apply differential calculus for one and several variable functions",
        "Calculate the Maximum value and Minimum value of a function of several variables",
        "Compute areas and volumes using multiple integrals",
    ], start=1):
        co = CourseOutcome(subject_id=s_lac.id, code=f"CO{idx}", description=desc, bloom_level="Apply")
        session.add(co)
        await session.flush()
        session.add(CoPoMapping(course_outcome_id=co.id, program_outcome_id=po_map["PO1"].id, weight=3))
        session.add(CoPoMapping(course_outcome_id=co.id, program_outcome_id=po_map["PO2"].id, weight=2))

    u_lac1 = SyllabusUnit(
        subject_id=s_lac.id,
        unit_number=1,
        title="System of Linear Equations",
        practice_notes="Rank of a matrix, inverse, solving linear systems using computational tool.",
    )
    u_lac2 = SyllabusUnit(
        subject_id=s_lac.id,
        unit_number=2,
        title="Eigenvalues and Eigenvectors",
        practice_notes="Computing eigenvalues, eigenvectors, and matrix diagonalization.",
    )
    session.add_all([u_lac1, u_lac2])
    await session.flush()

    t_lac1 = Topic(unit_id=u_lac1.id, title="Matrix Rank & Gauss Elimination", sort_order=1)
    t_lac2 = Topic(unit_id=u_lac2.id, title="Cayley-Hamilton & Quadratic Forms", sort_order=1)
    session.add_all([t_lac1, t_lac2])
    await session.flush()

    c_rank = Concept(topic_id=t_lac1.id, name="Rank of a Matrix (Echelon Form)", keywords=["rank", "echelon", "gauss", "matrix"])
    c_eigen = Concept(topic_id=t_lac2.id, name="Eigenvalues & Diagonalization", keywords=["eigenvalue", "eigenvector", "diagonalization"])
    session.add_all([c_rank, c_eigen])

    # Data Structures (241CS003) hierarchy
    co_ds1 = CourseOutcome(subject_id=s_ds.id, code="CO1", description="Implement linear data structures including stacks, queues, and linked lists", bloom_level="Apply")
    co_ds2 = CourseOutcome(subject_id=s_ds.id, code="CO2", description="Construct and traverse binary trees, BSTs, and balanced trees", bloom_level="Analyze")
    co_ds3 = CourseOutcome(subject_id=s_ds.id, code="CO3", description="Apply graph traversal and shortest-path algorithms", bloom_level="Apply")
    session.add_all([co_ds1, co_ds2, co_ds3])
    await session.flush()

    u_ds1 = SyllabusUnit(subject_id=s_ds.id, unit_number=1, title="Stacks, Queues & Linked Lists", practice_notes="Implement stack/queue ADT and infix-to-postfix conversion.")
    u_ds3 = SyllabusUnit(subject_id=s_ds.id, unit_number=3, title="Trees & Binary Search Trees", practice_notes="Implement recursive and iterative tree traversals and BST insertion/deletion.")
    u_ds4 = SyllabusUnit(subject_id=s_ds.id, unit_number=4, title="Balanced Trees & Graphs", practice_notes="Implement AVL rotations, BFS, and DFS.")
    session.add_all([u_ds1, u_ds3, u_ds4])
    await session.flush()

    t_ds_rec = Topic(unit_id=u_ds1.id, title="Recursion & Stack Frames", sort_order=1)
    t_ds_bt = Topic(unit_id=u_ds3.id, title="Binary Trees & Traversals", sort_order=1)
    t_ds_avl = Topic(unit_id=u_ds4.id, title="AVL Rotations & Graph Search", sort_order=1)
    session.add_all([t_ds_rec, t_ds_bt, t_ds_avl])
    await session.flush()

    c_rec = Concept(
        topic_id=t_ds_rec.id,
        name="Recursion Call Stack",
        description="Understanding stack frames, base cases, and unwinding during recursive calls.",
        difficulty_band="foundation",
        keywords=["recursion", "stack", "base case", "call stack"],
    )
    session.add(c_rec)
    await session.flush()

    c_bt = Concept(
        topic_id=t_ds_bt.id,
        name="Binary Trees",
        description="Hierarchical node structure with left and right child pointers, height, and properties.",
        difficulty_band="intermediate",
        prerequisite_concept_id=c_rec.id,
        keywords=["binary tree", "binary trees", "root", "leaf", "subtree"],
    )
    c_inorder = Concept(
        topic_id=t_ds_bt.id,
        name="Inorder Traversal",
        description="Depth-first traversal visiting Left Subtree -> Root -> Right Subtree (produces sorted order in BST).",
        difficulty_band="intermediate",
        prerequisite_concept_id=c_rec.id,
        keywords=["inorder", "traversal", "left root right", "iterative stack", "bst sorted"],
    )
    c_avl = Concept(
        topic_id=t_ds_avl.id,
        name="AVL Tree Rotations",
        description="Self-balancing BST using LL, RR, LR, RL rotations based on balance factor.",
        difficulty_band="advanced",
        prerequisite_concept_id=c_bt.id,
        keywords=["avl", "balance factor", "rotation", "ll", "lr"],
    )
    session.add_all([c_bt, c_inorder, c_avl])
    await session.flush()

    # RAG Chunks (Approved)
    session.add_all([
        RagChunk(
            subject_id=s_ds.id,
            concept_id=c_inorder.id,
            page_number=112,
            source_label="241CS003 Unit III - Binary Tree Traversals",
            content="Inorder traversal visits the left subtree recursively, processes the root node, and then visits the right subtree (L-N-R). On a Binary Search Tree, inorder traversal yields keys in non-decreasing sorted order. Iterative implementation uses an explicit stack to simulate recursion.",
        ),
        RagChunk(
            subject_id=s_ds.id,
            concept_id=c_avl.id,
            page_number=118,
            source_label="241CS003 Unit IV - AVL Tree Rotations",
            content="An AVL tree maintains a balance factor (height(left) - height(right)) in {-1, 0, +1} at every node. Violations are repaired with single (LL, RR) or double (LR, RL) rotations in O(log n) time.",
        ),
        RagChunk(
            subject_id=s_lac.id,
            concept_id=c_rank.id,
            page_number=40,
            source_label="241MA001 Unit I - System of Linear Equations",
            content="Rank of a matrix by echelon form and normal form determines consistency and uniqueness of linear systems Ax=b via Gauss elimination and Gauss-Jordan methods.",
        ),
    ])

    # Learning Resources
    r_vid = LearningResource(
        concept_id=c_inorder.id,
        resource_type="video",
        title="Visualizing Recursive & Iterative Inorder Traversal",
        url="https://archive.nptel.ac.in/courses/106/102/106102064/",
        approved_by=faculty.id,
    )
    r_book = LearningResource(
        concept_id=c_inorder.id,
        resource_type="textbook",
        title="Data Structures & Algorithm Analysis — Ch. 4: Trees (Inorder Trace)",
        isbn_or_ref="Mark Allen Weiss, Section 4.1–4.3",
        approved_by=faculty.id,
    )
    r_prac = LearningResource(
        concept_id=c_avl.id,
        resource_type="practice",
        title="10 Step-by-Step AVL Balance Factor & Rotation Drills",
        url="https://visualgo.net/en/bst",
        approved_by=faculty.id,
    )
    session.add_all([r_vid, r_book, r_prac])
    await session.flush()

    # 10. Assessments, Questions & Responses (Sample size >= 10 for high-confidence friction)
    a_ie1 = Assessment(subject_id=s_ds.id, semester_id=sem3.id, assessment_type="IE1", title="Internal Exam 1", max_marks=15, conducted_on=date(2025, 9, 12))
    a_ie2 = Assessment(subject_id=s_ds.id, semester_id=sem3.id, assessment_type="IE2", title="Internal Exam 2", max_marks=15, conducted_on=date(2025, 10, 20))
    a_la = Assessment(subject_id=s_ds.id, semester_id=sem3.id, assessment_type="LA", title="Learning Activity: Tree Tracing", max_marks=10, conducted_on=date(2025, 10, 25))
    session.add_all([a_ie1, a_ie2, a_la])
    await session.flush()

    q1 = Question(assessment_id=a_ie1.id, course_outcome_id=co_ds1.id, question_no="Q1", prompt_text="Trace recursion call stack for factorial(4)", max_marks=5)
    q2 = Question(assessment_id=a_ie2.id, course_outcome_id=co_ds2.id, question_no="Q2", prompt_text="Write iterative inorder traversal using an explicit stack", max_marks=8)
    q3 = Question(assessment_id=a_la.id, course_outcome_id=co_ds2.id, question_no="Q3", prompt_text="Trace inorder sequence on a 7-node BST", max_marks=5)
    q4 = Question(assessment_id=a_ie2.id, course_outcome_id=co_ds3.id, question_no="Q4", prompt_text="Perform LR rotation after inserting key 25", max_marks=7)
    session.add_all([q1, q2, q3, q4])
    await session.flush()

    session.add_all([
        QuestionConcept(question_id=q1.id, concept_id=c_rec.id, weight=1.0),
        QuestionConcept(question_id=q2.id, concept_id=c_inorder.id, weight=1.0),
        QuestionConcept(question_id=q3.id, concept_id=c_inorder.id, weight=1.0),
        QuestionConcept(question_id=q4.id, concept_id=c_avl.id, weight=1.0),
    ])

    session.add_all([
        StudentResponse(student_id=student.id, question_id=q1.id, marks_obtained=4.5, is_correct=True),
        StudentResponse(student_id=student.id, question_id=q2.id, marks_obtained=2.0, is_correct=False, error_tag="stack_push_order"),
        StudentResponse(student_id=student.id, question_id=q3.id, marks_obtained=1.5, is_correct=False, error_tag="right_subtree_skipped"),
        StudentResponse(student_id=student.id, question_id=q4.id, marks_obtained=3.0, is_correct=False, error_tag="double_rotation_direction"),
    ])

    # 11. Anonymous Feedback (5 cohort entries -> satisfies k>=5 anonymity floor)
    fb_samples = [
        "I understand binary trees, but I struggle with inorder traversal using a stack.",
        "Inorder traversal recursion trace is confusing when backtracking to parent.",
        "Binary trees basics are fine, however iterative inorder traversal is very hard.",
        "Struggling with AVL tree rotations especially LR double rotation.",
        "Need more step-by-step examples for inorder traversal on BST.",
    ]
    for txt in fb_samples:
        fb = Feedback(subject_id=s_ds.id, semester_id=sem3.id, scrubbed_text=txt, topic_cluster="Tree Traversal & Rotations", sentiment_score=-0.75)
        session.add(fb)
        await session.flush()
        target_c = c_avl if "AVL" in txt else c_inorder
        session.add(FeedbackConceptMapping(feedback_id=fb.id, concept_id=target_c.id, similarity_score=0.91))

    # 12. Computed Friction Analysis + Personalized Recommendation + Sample Intervention
    f_score_in, f_band_in = compute_friction_score(error_rate=0.72, repeat_error_rate=0.65, feedback_mentions=4, sample_size=24, prereq_gap=0.25)
    fr_inorder = FrictionAnalysis(
        subject_id=s_ds.id,
        semester_id=sem3.id,
        concept_id=c_inorder.id,
        friction_score=f_score_in,
        error_rate=0.72,
        response_sample_size=24,
        feedback_mentions=4,
        confidence_band=f_band_in,
        evidence_summary={
            "repeated_mistakes": ["stack_push_order", "right_subtree_skipped"],
            "anonymized_themes": ["Iterative stack simulation confusion", "Backtracking trace in L-N-R order"],
            "suggested_intervention": "Run a 15-min live call-stack trace demo comparing recursive vs iterative inorder.",
        },
    )
    f_score_avl, f_band_avl = compute_friction_score(error_rate=0.58, repeat_error_rate=0.40, feedback_mentions=1, sample_size=18, prereq_gap=0.35)
    fr_avl = FrictionAnalysis(
        subject_id=s_ds.id,
        semester_id=sem3.id,
        concept_id=c_avl.id,
        friction_score=f_score_avl,
        error_rate=0.58,
        response_sample_size=18,
        feedback_mentions=1,
        confidence_band=f_band_avl,
        evidence_summary={
            "repeated_mistakes": ["double_rotation_direction"],
            "anonymized_themes": ["Distinguishing LR vs RL rotations"],
            "suggested_intervention": "Assign visual rotation drills before Unit IV lab.",
        },
    )
    session.add_all([fr_inorder, fr_avl])
    await session.flush()

    session.add_all([
        Recommendation(
            student_id=student.id,
            concept_id=c_inorder.id,
            resource_id=r_vid.id,
            friction_id=fr_inorder.id,
            rationale="Repeated errors in IE2 Q2 & LA Q3 on iterative stack order (72% class friction).",
        ),
        Recommendation(
            student_id=student.id,
            concept_id=c_inorder.id,
            resource_id=r_book.id,
            friction_id=fr_inorder.id,
            rationale="Recommended textbook chapter for L-N-R traversal proofs and traces.",
        ),
        Recommendation(
            student_id=student.id,
            concept_id=c_avl.id,
            resource_id=r_prac.id,
            friction_id=fr_avl.id,
            rationale="Practice LR/RL double rotations before upcoming SEE.",
        ),
    ])

    session.add(
        AcademicIntervention(
            student_id=student.id,
            faculty_id=fac_proctor.id,
            concept_id=c_inorder.id,
            actor_role="proctor",
            action_type="guided_revision_plan",
            notes="Reviewed IE2 Data Structures paper with Aarav; assigned 3 recursion-to-stack trace exercises.",
            outcome_status="in_progress",
            follow_up_date=datetime(2026, 1, 10, 10, 0, tzinfo=timezone.utc),
        )
    )

    await session.commit()


async def init_and_seed() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        await seed_database(session)


if __name__ == "__main__":
    asyncio.run(init_and_seed())
