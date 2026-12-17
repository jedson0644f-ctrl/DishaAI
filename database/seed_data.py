"""Seed data for DISHA AI: Self-discovery questions, 10-skill practical challenges, and demo students."""
import json

from werkzeug.security import generate_password_hash

# ---------------------------------------------------------------------------
# Discover Yourself: 4 questions x 7 interest categories = 28 questions
# ---------------------------------------------------------------------------
QUESTIONS = {
    "technical": [
        "I enjoy figuring out how apps, software, or smart gadgets work under the hood.",
        "I get excited about building digital tools, websites, or small automations.",
        "I like experimenting with new technology such as AI, robotics, or drones.",
        "When a device or app behaves strangely, I enjoy investigating how to fix it.",
    ],
    "creative": [
        "I enjoy sketching, designing visuals, editing videos, or shaping aesthetic layouts.",
        "I love inventing original stories, characters, or fresh concepts from scratch.",
        "I notice colors, fonts, camera angles, or visual harmony in everyday places.",
        "I prefer open-ended tasks where I can create something uniquely mine.",
    ],
    "analytical": [
        "I enjoy spotting patterns in numbers, charts, or real-world facts.",
        "I like solving logic puzzles, riddles, and strategy games like chess.",
        "Before choosing, I naturally compare evidence, pros, and trade-offs.",
        "I enjoy digging into data to uncover why a trend or outcome happened.",
    ],
    "communication": [
        "I enjoy breaking down a confusing idea so anyone can understand it easily.",
        "I feel energized when presenting, storytelling, debating, or hosting discussions.",
        "I like writing clear messages, scripts, posts, or persuasive pitches.",
        "Friends often come to me when they need someone who truly listens and advises.",
    ],
    "business": [
        "I enjoy thinking of ways to turn a simple skill or idea into real value or income.",
        "I like organizing events, managing budgets, and rallying people around a goal.",
        "I naturally notice what customers want and how a product or service could improve.",
        "I enjoy negotiating win-win plans and taking initiative in group tasks.",
    ],
    "scientific": [
        "I love asking 'why' and testing ideas through fair, careful experiments.",
        "I am curious about human health, biology, climate, or how nature works.",
        "I enjoy reading about discoveries in medicine, space, agriculture, or clean energy.",
        "I like observing small changes over time and recording accurate observations.",
    ],
    "practical": [
        "I learn fastest when working with my hands—building, assembling, or repairing things.",
        "I enjoy outdoor, mechanical, electrical, gardening, or physical craft activities.",
        "I feel proud turning raw materials or tools into something genuinely useful.",
        "I prefer active, real-world field work over sitting still with theory all day.",
    ],
}

# ---------------------------------------------------------------------------
# Prove Your Skills: 20 practical challenges (2 per skill across all 10 skills)
# Types: mcq | ideas | written | numeric
# ---------------------------------------------------------------------------
CHALLENGES = [
    # 1. Creativity
    dict(
        skill="creativity", type="ideas", title="Reinvent an empty glass bottle",
        context="Design thinking challenge: look beyond trash and single-use.",
        prompt="List up to 5 creative, practical uses for empty glass bottles in a local community (write one idea per line).",
        options=[], correct=None,
        explanation="Divergent creativity is measured by producing varied, non-obvious ideas with clear usefulness.",
        demonstrates="Divergent idea generation",
    ),
    dict(
        skill="creativity", type="ideas", title="Zero-waste canteen challenge",
        context="A school/college canteen throws away leftover food and plastic cups every afternoon.",
        prompt="Suggest 4+ original solutions to cut waste AND make students excited to participate (one idea per line).",
        options=[], correct=None,
        explanation="Combining practical constraints with engaging human incentives shows real-world creative problem framing.",
        demonstrates="Applied creative innovation",
    ),

    # 2. Logical thinking
    dict(
        skill="logical", type="mcq", title="Growth pattern deduction",
        context="Sequence: 3, 7, 15, 31, 63, ?",
        prompt="Which number logically comes next?",
        options=["95", "127", "125", "111"], correct=1,
        explanation="Each step doubles the previous number and adds 1 (63 x 2 + 1 = 127), or differences double: +4, +8, +16, +32, +64.",
        demonstrates="Sequential rule deduction",
    ),
    dict(
        skill="logical", type="mcq", title="Scheduling constraint puzzle",
        context="Four workshops (AI, Design, Robotics, Media) run in slots 1 to 4.\n- AI must happen before Robotics.\n- Media cannot be in slot 1 or 4.\n- Design is immediately after AI.",
        prompt="If AI is in slot 1, which workshop MUST be in slot 4?",
        options=["Design", "Media", "Robotics", "Cannot be determined"], correct=2,
        explanation="AI=1 forces Design=2. Since Media cannot be in slot 4, Media=3 and Robotics=4.",
        demonstrates="Constraint-based logic",
    ),

    # 3. Communication
    dict(
        skill="communication", type="written", title="Calm, clear team update",
        context="You promised to deliver poster designs by 5 PM, but your laptop crashed and you need until tomorrow 10 AM. Your team lead is stressed.",
        prompt="Write the exact short message (20-60 words) you would send so they feel respected, informed, and confident in your plan.",
        options=[], correct=None,
        explanation="Strong real-world communication acknowledges the impact politely, gives an honest update, and proposes a clear next step.",
        demonstrates="Clear, empathetic written communication",
    ),
    dict(
        skill="communication", type="mcq", title="Audience-first storytelling",
        context="You are pitching a free community digital-literacy workshop to grandparents who feel intimidated by smartphones.",
        prompt="Which opening sentence connects best?",
        options=[
            "Today we will cover multi-factor authentication and mobile UI navigation protocols.",
            "In 30 minutes, we'll practice 3 simple phone habits—like spotting fake links and video-calling family—at your own pace.",
            "You need to learn smartphones because nobody uses paper anymore.",
            "Smartphones are easy if you just read the settings menu.",
        ], correct=1,
        explanation="Great communicators match the audience's comfort level, remove jargon, and lead with relatable benefits.",
        demonstrates="Audience empathy & clarity",
    ),

    # 4. Leadership
    dict(
        skill="leadership", type="mcq", title="Handling a split team",
        context="Two teammates strongly disagree on whether your project demo should be a live app or a narrated video, and both have stopped working.",
        prompt="As the team coordinator, what is the strongest leadership move?",
        options=[
            "Pick your closest friend's idea immediately to save time.",
            "Hold a 10-minute check-in: list pros/risks of both against the deadline, and combine them (e.g., short live demo + backup video).",
            "Do the entire demo yourself overnight.",
            "Wait silently until they stop arguing.",
        ], correct=1,
        explanation="Effective leaders listen to both sides, anchor decisions on the shared goal/deadline, and unlock action.",
        demonstrates="Conflict resolution & inclusive leadership",
    ),
    dict(
        skill="leadership", type="written", title="Motivate a discouraged teammate",
        context="A teammate made a mistake during a presentation rehearsal and wants to drop out before tomorrow's event.",
        prompt="Write 2-3 sentences you would say as a leader to rebuild their confidence and keep them in the team.",
        options=[], correct=None,
        explanation="Real leadership combines reassurance, focus on progress over perfection, and practical support.",
        demonstrates="Team encouragement & ownership",
    ),

    # 5. Problem-solving
    dict(
        skill="problem_solving", type="mcq", title="Diagnosing a sudden drop",
        context="A student-run snack stall sold 60 cups of lemonade on Monday and Tuesday, then suddenly sold only 12 on Wednesday.",
        prompt="What should you check FIRST before changing the recipe?",
        options=[
            "Spend all profits on new banners immediately.",
            "Check Wednesday-specific factors: rain, school timing change, stall location visibility, or a nearby competitor.",
            "Close the stall permanently.",
            "Double the price to make up for fewer buyers.",
        ], correct=1,
        explanation="Strong problem-solvers isolate what changed between Tuesday and Wednesday before jumping to costly fixes.",
        demonstrates="Root-cause isolation",
    ),
    dict(
        skill="problem_solving", type="mcq", title="Two-bucket measurement",
        context="You have an unmarked 5-litre container, an unmarked 3-litre container, and unlimited water.",
        prompt="Which sequence guarantees measuring EXACTLY 4 litres?",
        options=[
            "Fill 3L twice into 5L and guess the overflow.",
            "Fill 5L -> pour into 3L (2L left in 5L) -> empty 3L -> move 2L into 3L -> refill 5L -> top up 3L with 1L -> 4L remains in 5L.",
            "Fill 5L halfway by eye and add 1.5L.",
            "It is mathematically impossible.",
        ], correct=1,
        explanation="Breaking a seemingly impossible constraint into reversible intermediate states yields exact results.",
        demonstrates="Multi-step planning",
    ),

    # 6. Technical abilities
    dict(
        skill="technical", type="mcq", title="Trace the automation loop",
        context="score = 2\nfor step in [3, 5, 2]:\n    if step > 2:\n        score = score + step\nprint(score)",
        prompt="What value does this script output?",
        options=["12", "10", "8", "7"], correct=1,
        explanation="Only 3 and 5 are strictly greater than 2, so score becomes 2 + 3 + 5 = 10.",
        demonstrates="Code & conditional tracing",
    ),
    dict(
        skill="technical", type="mcq", title="Spot the real-world bug",
        context="A community web form fails ONLY when users on mobile upload a 12 MB photo; small photos work fine.",
        prompt="What is the most likely technical fix?",
        options=[
            "Delete the CSS stylesheet.",
            "Compress images on the client or raise the server upload limit and show a helpful size message.",
            "Ask everyone to buy a new laptop.",
            "Change the button color from blue to green.",
        ], correct=1,
        explanation="Reproducing the boundary condition (12 MB vs small) points directly to payload size limits and image optimization.",
        demonstrates="Technical debugging",
    ),

    # 7. Analytical thinking
    dict(
        skill="analytical", type="mcq", title="Reading campaign data",
        context="Channel A: 1,000 views -> 50 sign-ups (cost Rs. 500).\nChannel B: 4,000 views -> 80 sign-ups (cost Rs. 1,600).",
        prompt="If your goal is the MOST sign-ups per rupee spent, which channel is stronger?",
        options=[
            "Channel B because 80 > 50.",
            "Channel A because each sign-up costs Rs. 10 vs Rs. 20 on Channel B.",
            "Both have identical efficiency.",
            "Channel B because 4,000 views is bigger.",
        ], correct=1,
        explanation="Analytical thinking normalizes raw counts into unit rates: Rs. 500/50 = Rs. 10/sign-up vs Rs. 1,600/80 = Rs. 20/sign-up.",
        demonstrates="Unit-rate & evidence comparison",
    ),
    dict(
        skill="analytical", type="numeric", title="Percentage optimization",
        context="A solar battery pack originally costs Rs. 2,500. During a student maker fair, you get a 16% discount.",
        prompt="How many rupees do you pay after the 16% discount? (Enter numbers only)",
        options=[], correct=2100,
        explanation="16% of 2,500 is 400. 2,500 - 400 = Rs. 2,100.",
        demonstrates="Quantitative accuracy",
    ),

    # 8. Business thinking
    dict(
        skill="business", type="numeric", title="Break-even micro-venture",
        context="You make handmade eco-notebooks. Fixed table fee at a weekend market = Rs. 400. Each notebook costs Rs. 30 to make and sells for Rs. 70.",
        prompt="How many notebooks must you sell just to break even (0 loss)? (Enter a whole number)",
        options=[], correct=10,
        explanation="Profit per notebook before table fee = 70 - 30 = Rs. 40. To cover Rs. 400 fixed cost: 400 / 40 = 10 notebooks.",
        demonstrates="Unit economics & break-even logic",
    ),
    dict(
        skill="business", type="mcq", title="Pricing & customer value",
        context="Customers love your Rs. 50 cold coffee, but 40% say they wish there was a quick snack combo.",
        prompt="Which move grows both customer happiness AND profit smartest?",
        options=[
            "Give away snacks for free forever.",
            "Offer a Rs. 80 Coffee + Cookie combo (cookie costs you Rs. 12), boosting average order profit.",
            "Stop selling coffee and only sell cookies.",
            "Raise coffee price to Rs. 120 overnight with no change.",
        ], correct=1,
        explanation="Bundling high-margin add-ons increases value for buyers while adding Rs. 18 extra net margin per combo.",
        demonstrates="Value bundling & margin sense",
    ),

    # 9. Artistic abilities
    dict(
        skill="artistic", type="mcq", title="Visual hierarchy & contrast",
        context="You are designing an event poster on a bright yellow background. The event title, date, and venue all have the exact same medium font size and pale grey color.",
        prompt="What single artistic improvement makes the poster instantly readable and striking?",
        options=[
            "Add 10 different decorative fonts and neon borders.",
            "Use deep navy/charcoal text for strong contrast, make the title 3x larger than details, and leave breathing whitespace.",
            "Fill every empty corner with extra clip-art icons.",
            "Make the pale grey text even lighter.",
        ], correct=1,
        explanation="Great visual composition relies on contrast, clear size hierarchy, and intentional whitespace—never clutter.",
        demonstrates="Visual hierarchy & contrast",
    ),
    dict(
        skill="artistic", type="mcq", title="Color mood & storytelling",
        context="You are creating an animation scene where a tired traveler finally reaches a warm, welcoming village home at dusk.",
        prompt="Which color palette communicates warmth and relief best?",
        options=[
            "Harsh neon green and pure black.",
            "Soft amber/golden lantern glow contrasting gently against cool twilight blue shadows.",
            "Flat grey across the entire screen.",
            "Bright flashing red everywhere.",
        ], correct=1,
        explanation="Warm amber highlights against cool twilight blues create natural visual depth and emotional warmth.",
        demonstrates="Color storytelling",
    ),

    # 10. Practical skills
    dict(
        skill="practical", type="mcq", title="Safe practical troubleshooting",
        context="A study-desk extension board suddenly stops powering your lamp and laptop charger.",
        prompt="What is the safest, smartest practical check sequence?",
        options=[
            "Poke inside the live socket with a metal screwdriver.",
            "Unplug devices, test the wall outlet with a known working charger, and inspect the extension board's reset fuse/switch.",
            "Splash water to cool down the plug.",
            "Tape the switch permanently down.",
        ], correct=1,
        explanation="Hands-on practical skill always puts electrical safety first while isolating wall power vs extension cord vs device.",
        demonstrates="Safe hands-on diagnostics",
    ),
    dict(
        skill="practical", type="mcq", title="Real-world resource build",
        context="You need to ship 20 fragile clay models in cardboard boxes using zero plastic bubble-wrap.",
        prompt="Which practical packaging design protects them best?",
        options=[
            "Put all 20 loose inside one giant box.",
            "Create crumpled newspaper/corrugated cardboard dividers cradling each piece snugly so nothing shifts on impact.",
            "Wrap them only in thin tissue paper.",
            "Stack them directly on top of each other.",
        ], correct=1,
        explanation="Practical engineering absorbs shock by eliminating empty movement space using low-cost, sustainable dividers.",
        demonstrates="Prototyping & material sense",
    ),
]

# ---------------------------------------------------------------------------
# Demo students (rich, complete journeys ready to inspect on first run)
# ---------------------------------------------------------------------------
DEMO_STUDENTS = [
    dict(
        email="ravi.demo@disha.ai",
        password="Demo@1234",
        name="Ravi Kumar",
        age=17,
        stage="High School / Pre-University",
        location="Hyderabad, Telangana",
        curiosities=["Technology & AI", "Numbers, Logic & Data", "Building, Machines & Hands-on Craft"],
        hobbies=["Coding & building apps", "Solving puzzles & strategy games", "Fixing gadgets or building models"],
        personality={"work_energy": "balanced", "approach": "structured", "focus": "craft", "decision": "logic"},
        problem_style="Analytical & Logical",
        preferred_language="en",
        interests=dict(technical=5, analytical=5, scientific=3, creative=2, communication=3, business=3, practical=4),
        challenge_targets={
            "creativity": 0.6, "logical": 1.0, "communication": 0.6, "leadership": 0.7,
            "problem_solving": 1.0, "technical": 1.0, "analytical": 1.0,
            "business": 0.7, "artistic": 0.5, "practical": 0.85,
        },
        talents={
            "pattern_spotter": {"p1": "1", "p2": "1", "p3": "1"},
            "root_cause_detective": {"q1": "1", "q2": "1"},
            "resource_strategist": {"q1": "1", "q2": "1"},
        },
        saved=["ai-ml-engineer", "robotics-ev-technician", "drone-gis-specialist"],
    ),
    dict(
        email="anitha.demo@disha.ai",
        password="Demo@1234",
        name="Anitha Reddy",
        age=18,
        stage="College / Undergraduate",
        location="Warangal, Telangana",
        curiosities=["Design, Art & Media", "Speaking, Writing & Teaching", "Business, Markets & Leadership"],
        hobbies=["Drawing, sketching & design", "Photography & video editing", "Public speaking & debating"],
        personality={"work_energy": "team", "approach": "adaptive", "focus": "impact", "decision": "people"},
        problem_style="Creative Explorer",
        preferred_language="te",
        interests=dict(creative=5, communication=5, business=4, technical=2, analytical=3, scientific=2, practical=3),
        challenge_targets={
            "creativity": 1.0, "logical": 0.7, "communication": 1.0, "leadership": 0.9,
            "problem_solving": 0.8, "technical": 0.5, "analytical": 0.7,
            "business": 0.85, "artistic": 1.0, "practical": 0.65,
        },
        talents={
            "lateral_inventor": {"ideas": "Solar reading backpack for night study\nBuilt-in phone charger pocket\nFoldable study desk lamp strap", "bridge": "0"},
            "empathy_decoder": {"q1": "1", "q2": "2"},
            "resource_strategist": {"q1": "1", "q2": "1"},
        },
        saved=["ui-ux-designer", "digital-content-creator", "digital-marketing-strategist"],
    ),
]


def seed_all(db, with_demo=True):
    # Ensure question & challenge tables match current structure (idempotent on fresh DB)
    if db.execute("SELECT COUNT(*) FROM assessment_questions").fetchone()[0] == 0:
        _seed_questions(db)
    if db.execute("SELECT COUNT(*) FROM skill_challenges").fetchone()[0] < len(CHALLENGES):
        db.execute("DELETE FROM challenge_results")
        db.execute("DELETE FROM skill_challenges")
        _seed_challenges(db)
    if with_demo:
        for student in DEMO_STUDENTS:
            if not db.execute("SELECT 1 FROM users WHERE email = ?", (student["email"],)).fetchone():
                _seed_demo_student(db, student)
    db.commit()


def _seed_questions(db):
    cats = list(QUESTIONS.keys())
    pos = 0
    for i in range(4):
        for cat in cats:
            db.execute(
                "INSERT INTO assessment_questions (category, question_text, position) VALUES (?,?,?)",
                (cat, QUESTIONS[cat][i], pos),
            )
            pos += 1


def _seed_challenges(db):
    for pos, c in enumerate(CHALLENGES):
        db.execute(
            """INSERT INTO skill_challenges (skill_type, title, context, prompt, challenge_type, options_json,
               correct_index, explanation, skills_demonstrated, position) VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (
                c["skill"], c["title"], c["context"], c["prompt"], c["type"],
                json.dumps(c["options"]), c["correct"], c["explanation"], c["demonstrates"], pos,
            ),
        )


def _seed_demo_student(db, s):
    from services.assessment_engine import get_snapshot, score_challenge, score_interests
    from services.recommendation_engine import generate_and_store, load_recommendations
    from services.roadmap_generator import build_personal_roadmap
    from services.talent_engine import evaluate_activity

    cur = db.execute(
        "INSERT INTO users (email, password_hash, role) VALUES (?,?, 'student')",
        (s["email"], generate_password_hash(s["password"])),
    )
    uid = cur.lastrowid
    db.execute(
        """INSERT INTO student_profiles (
               user_id, full_name, age, class_completed, location, favourite_subjects,
               hobbies, personality_json, problem_solving_style, preferred_language
           ) VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (
            uid, s["name"], s["age"], s["stage"], s["location"], "|".join(s["curiosities"]),
            "|".join(s["hobbies"]), json.dumps(s["personality"]), s["problem_style"], s["preferred_language"],
        ),
    )

    questions = db.execute("SELECT id, category FROM assessment_questions ORDER BY position").fetchall()
    seen, answers = {}, {}
    for q in questions:
        n = seen.get(q["category"], 0)
        seen[q["category"]] = n + 1
        answers[q["id"]] = max(1, min(5, s["interests"][q["category"]] + [0, 1, 0, -1][n % 4]))
    scores = score_interests(questions, answers)
    top = ",".join(k for k, _ in sorted(scores.items(), key=lambda kv: -kv[1])[:3])
    db.execute(
        "INSERT INTO assessment_results (user_id, answers_json, scores_json, top_categories) VALUES (?,?,?,?)",
        (uid, json.dumps(answers), json.dumps(scores), top),
    )

    seen_skill = {}
    for ch in db.execute("SELECT * FROM skill_challenges ORDER BY position").fetchall():
        sk = ch["skill_type"]
        n = seen_skill.get(sk, 0)
        seen_skill[sk] = n + 1
        target = s["challenge_targets"].get(sk, 0.7)
        good = (target >= 0.85) or (target >= 0.6 and n == 0)

        if ch["challenge_type"] == "ideas":
            answer = (
                "Turn into solar desk lamps for evening study\nCreate self-watering herb planters\nBuild colorful sound-shaker instruments for kids\nOrganize neighborhood refill-and-swap bottles"
                if good else "Flower vase\nPencil holder"
            )
        elif ch["challenge_type"] == "written":
            answer = (
                "Hi team, I appreciate your patience—my laptop crashed unexpectedly. I have already backed up the draft and will deliver the finished posters by 10 AM tomorrow so we stay on schedule."
                if good else "Sorry laptop broke, will send tomorrow."
            )
        elif ch["challenge_type"] == "numeric":
            answer = str(ch["correct_index"]) if good else str(ch["correct_index"] + 150)
        else:
            correct = ch["correct_index"]
            answer = str(correct if good else (correct + 1) % len(json.loads(ch["options_json"])))

        result = score_challenge(ch, answer)
        db.execute(
            """INSERT INTO challenge_results (user_id, challenge_id, answer, score, is_correct)
               VALUES (?,?,?,?,?)""",
            (uid, ch["id"], answer, result["score"], int(result["is_correct"])),
        )

    for act_key, payload in s["talents"].items():
        sc, tags, ev = evaluate_activity(act_key, payload)
        db.execute(
            """INSERT INTO talent_results (user_id, activity_key, answers_json, score, talent_tags_json, evidence)
               VALUES (?,?,?,?,?,?)""",
            (uid, act_key, json.dumps(payload), sc, json.dumps(tags), ev),
        )

    for ck in s["saved"]:
        db.execute("INSERT OR IGNORE INTO saved_careers (user_id, career_key) VALUES (?,?)", (uid, ck))

    generate_and_store(db, uid)
    snap = get_snapshot(db, uid)
    recs = load_recommendations(db, uid)
    pd_map = build_personal_roadmap(snap, recs)
    done_ids = [pd_map["steps"][0]["id"]] if pd_map["steps"] else []
    db.execute(
        "INSERT INTO personal_roadmaps (user_id, roadmap_json, completed_steps_json) VALUES (?,?,?)",
        (uid, json.dumps(pd_map), json.dumps(done_ids)),
    )
