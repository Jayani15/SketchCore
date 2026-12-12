import uuid
import json
from app.database.session import get_db, init_db
from app.core.security import hash_password, verify_password
from app.core.config import settings
from app.api.auth import create_admin_account
from app.database.uceed_content import ensure_uceed_content


def _ensure_bootstrap_admin():
    email = settings.BOOTSTRAP_ADMIN_EMAIL
    password = settings.BOOTSTRAP_ADMIN_PASSWORD
    full_name = settings.BOOTSTRAP_ADMIN_NAME

    if settings.APP_ENV == "production":
        with get_db() as conn:
            for demo_email, demo_password in (
                ("admin@prepfaster.com", "admin123"),
                ("student@prepfaster.com", "student123"),
            ):
                demo_user = conn.execute(
                    "SELECT id, hashed_password FROM users WHERE lower(email) = ?;",
                    (demo_email,),
                ).fetchone()
                if demo_user and verify_password(demo_password, demo_user["hashed_password"]):
                    conn.execute(
                        "UPDATE users SET is_active = 0 WHERE id = ?;",
                        (demo_user["id"],),
                    )

    if not email and not password:
        if settings.APP_ENV == "production":
            with get_db() as conn:
                active_admin = conn.execute(
                    "SELECT 1 FROM users WHERE role = 'admin' AND is_active = 1 LIMIT 1;"
                ).fetchone()
            if not active_admin:
                raise RuntimeError(
                    "Configure BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD for the first production startup."
                )
        return
    if not email or not password:
        raise RuntimeError("Set both BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD.")
    if settings.APP_ENV == "production" and email.lower() in (
        "admin@prepfaster.com",
        "student@prepfaster.com",
    ):
        raise RuntimeError("Use a new email address for the production bootstrap administrator.")

    with get_db() as conn:
        existing = conn.execute(
            "SELECT role, is_active FROM users WHERE lower(email) = ?;",
            (email.lower(),),
        ).fetchone()
    if existing:
        if existing["role"] != "admin" or not existing["is_active"]:
            raise RuntimeError("The bootstrap admin email is already used by an inactive or non-admin account.")
        return

    result = create_admin_account(email, password, full_name)
    if not result.get("success"):
        raise RuntimeError(result.get("error", "Could not create the bootstrap admin account."))


def seed_all():
    init_db()
    with get_db() as conn:
        existing_exam = conn.execute(
            "SELECT id FROM examinations WHERE code = 'UCEED';"
        ).fetchone()
        if existing_exam:
            ensure_uceed_content(conn)
            already_seeded = True
        else:
            already_seeded = False

    if already_seeded:
        _ensure_bootstrap_admin()
        return

    with get_db() as conn:
        existing_users = conn.execute("SELECT COUNT(*) as count FROM users;").fetchone()
        admin_id = None
        student_id = None
        if settings.SEED_DEMO_USERS and existing_users["count"] == 0:
            admin_id = str(uuid.uuid4())
            student_id = str(uuid.uuid4())
            conn.execute("""
                INSERT INTO users (id, email, hashed_password, full_name, role, is_active)
                VALUES (?, ?, ?, ?, ?, 1), (?, ?, ?, ?, ?, 1);
            """, (
                admin_id, "admin@prepfaster.com", hash_password("admin123"), "Platform Administrator", "admin",
                student_id, "student@prepfaster.com", hash_password("student123"), "Ananya Sharma", "student"
            ))

        # 2. Examinations
        uceed_id = "exam_uceed"
        conn.execute("""
            INSERT INTO examinations (id, code, title, description, official_website_url, is_active)
            VALUES
            (?, 'UCEED', 'Undergraduate Common Entrance Examination for Design', 'National level entrance examination conducted by IIT Bombay for admission to B.Des programmes at participating institutes.', 'https://www.uceed.iitb.ac.in', 1);
        """, (uceed_id,))

        # 3. Examination Patterns
        pattern_uceed_id = "pat_uceed_2024"
        uceed_rules = json.dumps({
            "part_a": {
                "duration_minutes": 120,
                "total_marks": 200,
                "sections": [
                    {"type": "NAT", "positive": 4.0, "negative": 0.0, "count": 14},
                    {"type": "MSQ", "positive": 4.0, "negative": -1.0, "partial": True, "count": 15},
                    {"type": "MCQ", "positive": 3.0, "negative": -0.71, "count": 28}
                ]
            },
            "part_b": {
                "duration_minutes": 60,
                "total_marks": 100,
                "sections": [
                    {"type": "SUBJECTIVE", "name": "Sketching", "marks": 50},
                    {"type": "SUBJECTIVE", "name": "Design Aptitude", "marks": 50}
                ]
            }
        })
        conn.execute("""
            INSERT INTO examination_patterns (id, exam_id, pattern_name, total_duration_minutes, total_marks, section_rules, is_default)
            VALUES
            (?, ?, 'UCEED 2027 Official Pattern', 180, 300.0, ?, 1);
        """, (pattern_uceed_id, uceed_id, uceed_rules))

        # 4. Subjects
        sub_spatial = "sub_uceed_spatial"
        sub_obs = "sub_uceed_observation"
        sub_logic = "sub_uceed_logic"
        sub_draw = "sub_uceed_drawing"
        sub_creativity = "sub_uceed_creativity"

        conn.execute("""
            INSERT INTO subjects (id, exam_id, name, slug, order_index)
            VALUES
            (?, ?, 'Visualization and Spatial Reasoning', 'visualization-spatial-reasoning', 1),
            (?, ?, 'Observation and Design Sensitivity', 'observation-design-sensitivity', 2),
            (?, ?, 'Analytical and Logical Reasoning', 'analytical-logical-reasoning', 3),
            (?, ?, 'Drawing and Visual Communication', 'drawing-communication', 4),
            (?, ?, 'Creativity, Signs and Symbols', 'creativity-signs-and-symbols', 5);
        """, (
            sub_spatial, uceed_id,
            sub_obs, uceed_id,
            sub_logic, uceed_id,
            sub_draw, uceed_id,
            sub_creativity, uceed_id
        ))

        # 5. Topics
        top_ortho = "top_ortho"
        top_persp = "top_persp"
        top_color = "top_color"
        top_gear = "top_gear"

        conn.execute("""
            INSERT INTO topics (id, subject_id, title, slug, summary, content_markdown, order_index, difficulty, estimated_study_minutes)
            VALUES 
            (?, ?, 'Orthographic Projections & Spatial Rotation', 'orthographic-projections', 
             'Master the first-angle and third-angle projection principles, unfolding 3D solids, and mental rotation techniques essential for UCEED NAT & MSQ.',
             '# Orthographic Projections & Spatial Rotation

## Core Conceptual Principles
Orthographic projection is a method of representing three-dimensional objects on a two-dimensional plane. In design aptitude examinations like UCEED, you are regularly tested on:

1. **First-Angle Projection vs Third-Angle Projection**:
   - In First Angle: The object lies between the observer and the plane of projection. The Top View is below the Front View.
   - In Third Angle: The plane of projection is between observer and object. The Top View is above the Front View.

## Unfolding Platonic & Archimedean Solids
- A regular cube has 11 distinct valid nets. Memorize the canonical patterns (T-shape, step-shape, elongated crosses).
- Always locate opposite faces: on a standard strip of 4 aligned squares, faces at index $i$ and $i+2$ will fold into opposite faces.

## Key Formulas & Shortcuts
- Euler formula for polyhedra:
  $$V - E + F = 2$$
  where $V$ is number of vertices, $E$ is number of edges, and $F$ is number of faces.
- For truncated solids: each cut vertex creates a new polygonal face matching the degree of that vertex.',
             1, 'Intermediate', 50),

            (?, ?, 'Perspective Drawing & Horizon Dynamics', 'perspective-drawing',
             'Understanding one-point, two-point, and three-point perspective construction, eye-level shifts, and human scale reference.',
             '# Perspective Drawing & Horizon Dynamics

## The Foundation of Visual Space
Perspective creates the illusion of depth on a flat sheet of paper.

### The Vanishing Point (VP) & Horizon Line (HL)
- **Horizon Line (HL)**: Represents the viewer’s eye level. If you are standing, the horizon line is at approximately 5 to 5.5 feet. If sitting, around 3.5 feet. Worm-eye view drops the HL near the bottom; Bird-eye view raises it high.
- **One-Point Perspective**: Lines parallel to the viewer stay horizontal and vertical; lines moving away converge to a single central VP. Ideal for hallways, railway tracks, and room interiors looking straight at a wall.
- **Two-Point Perspective**: Vertical lines stay upright; two sets of horizontal orthogonal lines converge to Left Vanishing Point ($VP_L$) and Right Vanishing Point ($VP_R$). Ideal for corner views of buildings, furniture, and packaging.
- **Three-Point Perspective**: Used for dramatic heights or depths where verticals converge to an aerial vanishing point ($VP_3$).',
             2, 'Advanced', 60),

            (?, ?, 'Color Theory, Harmonies & Psychological Perception', 'color-theory',
             'Color wheel fundamentals, warm vs cool temperatures, complementary and split-complementary palettes, and design context.',
             '# Color Theory & Aesthetic Harmonization

## The Physics and Perception of Color
Color in design is evaluated through both chromatic relationship and cognitive psychology.

### Harmonious Color Schemes
- **Complementary**: Opposites on the 12-hue color wheel (e.g., Blue and Orange, Red and Green). Creates the highest visual vibration and contrast.
- **Analogous**: 3 to 4 adjacent hues (e.g., Yellow, Yellow-Green, Green). Creates serene, unified compositions.
- **Triadic**: 3 equidistant hues forming an equilateral triangle (e.g., Red, Yellow, Blue). Highly dynamic and balanced.

### Emotional and Psychological Association
- **Red**: Urgency, energy, passion, hunger (widely applied in fast-food branding).
- **Blue**: Trust, reliability, calm, technological stability (banking and tech logos).
- **Green**: Growth, bio-affinity, sustainability, health.',
             1, 'Beginner', 40),

            (?, ?, 'Gear Ratios, Pulleys & Mechanical Aptitude', 'mechanical-linkages',
             'Direction of rotation, compound gear trains, velocity ratios, and kinetic transmission for UCEED Practical Knowledge.',
             '# Mechanical Aptitude: Gears, Pulleys & Levers

## Gear Mechanics
- Two meshing external gears always rotate in **opposite directions**.
- An odd number of gears in a direct planar line means the first and last gear rotate in the **same direction**.
- Gear Speed Ratio Formula:
  $$\frac{N_1}{N_2} = \frac{T_2}{T_1}$$
  where $N$ is rotational speed (RPM) and $T$ is the number of teeth.

## Pulleys
- In a block and tackle system with $n$ supporting rope strands, the mechanical advantage is approximately $n$.',
             2, 'Intermediate', 45);
        """, (top_ortho, sub_spatial, top_persp, sub_draw, top_color, sub_creativity, top_gear, sub_obs))

        # 6. Questions
        q1_id = "q_nat_cube"
        q2_id = "q_msq_ortho"
        q3_id = "q_mcq_color"
        q4_id = "q_subj_perspective"

        conn.execute("""
            INSERT INTO questions (id, topic_id, question_type, statement, marks_positive, marks_negative, explanation, difficulty, is_pyq, pyq_year)
            VALUES 
            (?, ?, 'NAT', 'A solid wooden cube has edge length 6 cm. It is painted completely with red paint on all 6 faces and then sliced into identical smaller cubes of edge length 1 cm each. How many of the smaller cubes have EXACTLY TWO painted red faces?', 4.0, 0.0, 'In a cube of n x n x n units (where n = 6): 1) Corner cubes have 3 painted faces: exactly 8 cubes. 2) Edge cubes (excluding corners) have 2 painted faces: there are 12 edges, each edge has (n - 2) cubes. Hence: 12 * (6 - 2) = 12 * 4 = 48 cubes. 3) Center face cubes have 1 painted face: 6 * (n-2)^2 = 6 * 16 = 96. 4) Inner unpainted cubes: (n-2)^3 = 64. Total = 8 + 48 + 96 + 64 = 216 = 6^3. Therefore, the answer is 48.', 'Medium', 1, 2023),

            (?, ?, 'MSQ', 'Which of the following statements regarding color perception and color spaces are TRUE?', 4.0, -1.0, 'Statements A, B, and C are scientifically and practically true in design standards. D is false because CMYK is a subtractive color model used for physical print substrates, while RGB is additive for digital emissive displays.', 'Hard', 1, 2024),

            (?, ?, 'MCQ', 'If two meshing spur gears A and B have 20 teeth and 60 teeth respectively, and Gear A rotates clockwise at 180 RPM, what is the speed and direction of Gear B?', 3.0, -0.71, 'Meshing external gears rotate in opposite directions. Since Gear A is clockwise, Gear B must rotate counter-clockwise. Using the speed ratio formula: N_B = N_A * (T_A / T_B) = 180 * (20 / 60) = 60 RPM counter-clockwise.', 'Easy', 1, 2022),

            (?, ?, 'SUBJECTIVE', 'You are sitting on a stool inside a busy traditional artisan pottery workshop. Draw the scene from your normal eye level. Include an elderly potter shaping clay on a manual wheel, finished earthen pots stacked on wooden shelves, and natural light entering through an open window. Pay attention to proportion, perspective, texture, and light.', 60.0, 0.0, 'Evaluated across 4 parameters: 1) Two-point or one-point perspective consistency (eye-level placement). 2) Human figure proportions and dynamic hand positioning. 3) Composition and spatial depth (foreground pots, midground artisan, background shelves). 4) Light and shadow shading indicating the window light source.', 'Hard', 0, NULL);
        """, (
            q1_id, top_ortho,
            q2_id, top_color,
            q3_id, top_gear,
            q4_id, top_persp
        ))

        # Question Options for MSQ and MCQ
        conn.execute("""
            INSERT INTO question_options (id, question_id, option_identifier, option_text, is_correct, order_index)
            VALUES 
            (?, ?, 'A', 'Complementary colors placed side-by-side produce simultaneous contrast and heighten perceptual brightness.', 1, 1),
            (?, ?, 'B', 'Monochromatic color palettes are constructed from single hue variations in value and chroma.', 1, 2),
            (?, ?, 'C', 'Warm colors (reds, oranges) tend to visually advance toward the observer in spatial compositions.', 1, 3),
            (?, ?, 'D', 'CMYK is an additive color model primarily engineered for digital smartphone screens.', 0, 4),

            (?, ?, 'A', '60 RPM, counter-clockwise', 1, 1),
            (?, ?, 'B', '60 RPM, clockwise', 0, 2),
            (?, ?, 'C', '540 RPM, counter-clockwise', 0, 3),
            (?, ?, 'D', '540 RPM, clockwise', 0, 4);
        """, (
            str(uuid.uuid4()), q2_id,
            str(uuid.uuid4()), q2_id,
            str(uuid.uuid4()), q2_id,
            str(uuid.uuid4()), q2_id,
            str(uuid.uuid4()), q3_id,
            str(uuid.uuid4()), q3_id,
            str(uuid.uuid4()), q3_id,
            str(uuid.uuid4()), q3_id
        ))

        # 7. Curated YouTube Videos
        conn.execute("""
            INSERT INTO videos (id, topic_id, youtube_video_id, title, channel_name, thumbnail_url, duration_seconds, description, order_index)
            VALUES 
            (?, ?, 'Gk3bL-y4PqI', 'Perspective Drawing Masterclass: 1-Point, 2-Point & 3-Point Grid Construction', 'Proko Design', 'https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=600&auto=format&fit=crop&q=80', 1420, 'Comprehensive architectural tutorial demonstrating exact horizon line placement, vanishing point measurement, and scaling human figures in perspective.', 1),
            (?, ?, 'Qj1FK8n7WgY', 'Color Theory, Contrast and Perception', 'Design Sense', 'https://images.unsplash.com/photo-1541701494587-cb58502866ab?w=600&auto=format&fit=crop&q=80', 1180, 'Practical breakdown of colour contrast, saturation and perception for UCEED design aptitude practice.', 2),
            (?, ?, 'YQfsnU_D95g', 'Orthographic Projection and 3D Solid Unfolding (UCEED Part A Hacks)', 'Kaphal Studio', 'https://images.unsplash.com/photo-1509228468518-180dd4864904?w=600&auto=format&fit=crop&q=80', 980, 'Step-by-step shortcuts to solve spatial rotation, folding nets, and counting faces without losing precious time.', 3);
        """, (
            str(uuid.uuid4()), top_persp,
            str(uuid.uuid4()), top_color,
            str(uuid.uuid4()), top_ortho
        ))

        # 8. Mock Tests
        mock_uceed_id = "mock_uceed_all_india_1"
        conn.execute("""
            INSERT INTO mock_tests (id, exam_id, pattern_id, title, description, instructions, duration_minutes, total_marks, is_published)
            VALUES 
            (?, ?, ?, 'UCEED All-India Full Length Mock Test - Simulation 01', 
             'Complete simulated examination matching the official IIT Bombay pattern for UCEED Part A (NAT, MSQ, MCQ) and Part B (Sketching).',
             '1. Total duration of the examination is 180 minutes.\n2. Part A consists of NAT (no negative marking), MSQ (partial marking and -1 penalty), and MCQ (+3, -0.71).\n3. Answers are automatically saved on navigation.\n4. Part B is evaluated using a design rubric.',
             180, 300.0, 1);
        """, (mock_uceed_id, uceed_id, pattern_uceed_id))

        sec1_id = "sec_uceed_part_a"
        sec2_id = "sec_uceed_part_b"
        conn.execute("""
            INSERT INTO mock_test_sections (id, mock_test_id, name, duration_minutes, order_index)
            VALUES 
            (?, ?, 'Part A: Computer-Based Objective Section', 120, 1),
            (?, ?, 'Part B: Visual Sketching & Aptitude', 60, 2);
        """, (sec1_id, mock_uceed_id, sec2_id, mock_uceed_id))

        conn.execute("""
            INSERT INTO mock_test_questions (id, mock_test_section_id, question_id, question_order, custom_marks_positive, custom_marks_negative)
            VALUES 
            (?, ?, ?, 1, 4.0, 0.0),
            (?, ?, ?, 2, 4.0, -1.0),
            (?, ?, ?, 3, 3.0, -0.71),
            (?, ?, ?, 4, 60.0, 0.0);
        """, (
            str(uuid.uuid4()), sec1_id, q1_id,
            str(uuid.uuid4()), sec1_id, q2_id,
            str(uuid.uuid4()), sec1_id, q3_id,
            str(uuid.uuid4()), sec2_id, q4_id
        ))

        # 9. AI RAG Knowledge Base Documents & Chunks
        doc1_id = "doc_design_principles"
        conn.execute("""
            INSERT INTO documents (id, title, document_type, exam_code, source_filename, total_chunks)
            VALUES (?, 'Official Design Aptitude & Perspective Master Guide', 'THEORY_NOTE', 'UCEED', 'design_perspective_handbook.pdf', 3);
        """, (doc1_id,))

        chunks = [
            ("Perspective In Construction: In 2-point perspective, all horizontal lines converge toward either the left or right vanishing points on the horizon line. If an object is above the horizon line, the viewer sees its underside. If the object is below the horizon line, the viewer sees its top surface. Human scale is established by placing eye levels aligned across identical ground elevations.",
             {"page": 12, "section": "Perspective Fundamentals", "exam": "UCEED"}),
            ("Color Theory & Emotional Balance: The Munsell color system categorizes color by Hue (color family), Value (lightness/darkness from 0 black to 10 white), and Chroma (purity or saturation). High contrast combinations (complementary) grab visual attention first in advertising and traffic signs.",
             {"page": 28, "section": "Chromatic Perception", "exam": "UCEED"}),
            ("Spatial Polyhedra & Cube Folding: A regular hexahedron (cube) possesses 6 square faces, 12 straight edges, and 8 vertices. When unfolded into a net, no more than 4 squares can be arranged in a straight continuous row. The T-net and cross-net are the standard valid folding geometries.",
             {"page": 44, "section": "Spatial Geometry", "exam": "UCEED"})
        ]

        for i, (content, meta) in enumerate(chunks):
            # Create a deterministic mock vector embedding
            dummy_embedding = [0.05 * ((i + j) % 10) for j in range(64)]
            conn.execute("""
                INSERT INTO document_chunks (id, document_id, chunk_index, content, embedding_json, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (str(uuid.uuid4()), doc1_id, i + 1, content, json.dumps(dummy_embedding), json.dumps(meta)))

        if student_id:
            # 10. Initial Daily Goals & Study Plan
            conn.execute("""
                INSERT INTO daily_goals (id, user_id, title, category, target_date, is_completed)
                VALUES 
                (?, ?, 'Solve 15 UCEED Spatial Reasoning NAT Questions', 'PRACTICE', 'Today', 1),
                (?, ?, 'Watch Perspective Drawing Vanishing Point Masterclass', 'VIDEO', 'Today', 0),
                (?, ?, 'Review Color Theory & Subtractive Wheel Notes', 'REVISION', 'Today', 0);
            """, (
                str(uuid.uuid4()), student_id,
                str(uuid.uuid4()), student_id,
                str(uuid.uuid4()), student_id
            ))

            # 11. Initial Topic Progress
            conn.execute("""
                INSERT INTO topic_progress (id, user_id, topic_id, is_completed, completed_at)
                VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP);
            """, (str(uuid.uuid4()), student_id, top_ortho))

        print("PrepFaster Database Seeded Successfully!")
        ensure_uceed_content(conn)

    _ensure_bootstrap_admin()

if __name__ == "__main__":
    seed_all()
