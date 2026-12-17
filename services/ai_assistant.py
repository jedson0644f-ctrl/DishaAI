"""Conversational AI Career Assistant supporting English and Telugu (తెలుగు).

Uses the student's live profile (interests, hobbies, problem-solving style,
discovered hidden talents, 10-skill challenge scores, and career matches) to
give grounded, personalized guidance. Optionally calls Gemini API if
GEMINI_API_KEY is configured, with a full bilingual local intelligence engine
that works reliably offline with zero API keys.
"""
import json
import re
import urllib.error
import urllib.request

from .assessment_engine import INTEREST_CATEGORIES, SKILL_TIPS, SKILLS, top_interests
from .career_data import CAREER_INDEX, CAREERS

TELUGU_SCRIPT_RE = re.compile(r"[\u0C00-\u0C7F]")
TANGLISH_HINTS = {
    "telugu", "naa", "naaku", "nenu", "ela", "enti", "cheppu", "cheppandi",
    "manchi", "avakasalu", "pratibha", "gurunchi", "gurinchi", "balamu",
    "em", "cheyali", "nerchukovali", "padhathi",
}

SKILL_TELUGU = {
    "creativity": "సృజనాత్మకత (Creativity)",
    "logical": "తార్కిక ఆలోచన (Logical Thinking)",
    "communication": "సంభాషణ నైపుణ్యం (Communication)",
    "leadership": "నాయకత్వం (Leadership)",
    "problem_solving": "సమస్య పరిష్కార నైపుణ్యం (Problem-solving)",
    "technical": "సాంకేతిక నైపుణ్యం (Technical Abilities)",
    "analytical": "విశ్లేషణాత్మక ఆలోచన (Analytical Thinking)",
    "business": "వ్యాపార ఆలోచన (Business Thinking)",
    "artistic": "కళాత్మక నైపుణ్యం (Artistic Abilities)",
    "practical": "ప్రాక్టికల్ నైపుణ్యం (Practical Skills)",
}

INTEREST_TELUGU = {
    "technical": "టెక్నాలజీ",
    "creative": "సృజనాత్మకత & డిజైన్",
    "analytical": "విశ్లేషణ & డేటా",
    "communication": "కమ్యూనికేషన్ & బోధన",
    "business": "వ్యాపారం & నాయకత్వం",
    "scientific": "సైన్స్ & పరిశోధన",
    "practical": "ప్రాక్టికల్ నిర్మాణం",
}


def detect_language(message, requested="auto"):
    if requested in ("en", "te"):
        return requested
    if TELUGU_SCRIPT_RE.search(message or ""):
        return "te"
    words = set(re.findall(r"[a-z]+", (message or "").lower()))
    if words & TANGLISH_HINTS:
        return "te"
    return "en"


def _find_career_in_query(query_lower):
    """Match any career in CAREERS by name, category, or key tokens."""
    best = None
    best_hits = 0
    q_words = set(re.findall(r"[a-z0-9]+", query_lower))
    for c in CAREERS:
        tokens = set(re.findall(r"[a-z0-9]+", f"{c['name']} {c['category']} {c['key']}".lower()))
        # ignore overly generic words
        tokens -= {"and", "specialist", "engineer", "manager", "developer", "designer", "other", "professions"}
        hits = len(q_words & tokens)
        # special synonyms
        if "coding" in q_words or "programming" in q_words:
            if c["key"] == "software-developer":
                hits += 2
        if "ai" in q_words and c["key"] == "ai-ml-engineer":
            hits += 2
        if ("farming" in q_words or "agri" in q_words or "వ్యవసాయం" in query_lower) and c["key"] == "agritech-specialist":
            hits += 2
        if ("army" in q_words or "navy" in q_words or "military" in q_words or "రక్షణ" in query_lower) and c["key"] == "defence-officer-operations":
            hits += 2
        if ("ias" in q_words or "government" in q_words or "ప్రభుత్వ" in query_lower) and c["key"] == "civil-services-policy":
            hits += 2
        if ("youtube" in q_words or "video" in q_words or "కంటెంట్" in query_lower) and c["key"] == "digital-content-creator":
            hits += 2
        if ("cricket" in q_words or "sports" in q_words or "క్రీడలు" in query_lower) and c["key"] == "sports-performance-coach":
            hits += 2
        if ("startup" in q_words or "business" in q_words or "వ్యాపారం" in query_lower) and c["key"] == "startup-entrepreneur":
            hits += 1
        if ("doctor" in q_words or "health" in q_words or "వైద్యం" in query_lower) and c["key"] == "allied-healthcare-specialist":
            hits += 2
        if ("teacher" in q_words or "teaching" in q_words or "బోధన" in query_lower) and c["key"] == "educator-learning-designer":
            hits += 2
        if hits > best_hits:
            best_hits = hits
            best = c
    return best if best_hits >= 1 else None


def _try_gemini(api_key, message, lang, snapshot, recs):
    """Optional Gemini API enhancement when GEMINI_API_KEY is configured."""
    if not api_key:
        return None
    name = snapshot["profile"]["full_name"].split()[0] if snapshot.get("profile") else "Student"
    skills_txt = ", ".join(f"{v['label']}: {v['score']}%" for v in (snapshot.get("skills") or {}).values()) or "Not assessed yet"
    talents_txt = ", ".join(t["title"] for t in (snapshot.get("talents") or {}).get("discovered", [])) or "Not explored yet"
    recs_txt = ", ".join(f"{r['name']} ({r['score']}%)" for r in (recs or [])[:5]) or "Not generated yet"

    sys_prompt = (
        "You are DISHA AI, a warm, encouraging career discovery mentor for students. "
        "NEVER push MPC, BiPC, or Intermediate stream selection. Focus on abilities, hidden talents, skills, and real-world careers. "
        f"Reply in {'Telugu (తెలుగు script, clear and student-friendly)' if lang == 'te' else 'clear, encouraging English'}. "
        f"Student: {name}. Problem-solving style: {snapshot.get('problem_style') or 'Unknown'}. "
        f"Hobbies: {', '.join(snapshot.get('hobbies') or []) or 'None listed'}. "
        f"10-Skill scores: {skills_txt}. Discovered hidden talents: {talents_txt}. Top career matches: {recs_txt}. "
        "Keep answers concise (under 180 words), practical, and specific to this student's profile."
    )
    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": f"{sys_prompt}\n\nStudent question: {message}"}]}]
    }).encode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (urllib.error.URLError, KeyError, IndexError, TimeoutError, ValueError):
        return None


def _reply_telugu(message, snapshot, recs):
    q = (message or "").lower()
    name = snapshot["profile"]["full_name"].split()[0] if snapshot.get("profile") else "మిత్రమా"
    skills = snapshot.get("skills") or {}
    interests = snapshot.get("interests") or {}
    talents = (snapshot.get("talents") or {}).get("discovered", [])
    hobbies = snapshot.get("hobbies") or []
    style = snapshot.get("problem_style") or ""

    # 1. Specific career query
    career = _find_career_in_query(q)
    if career and any(k in q for k in ("about", "tell", "how", "enter", "job", "what", "గురించి", "ఎలా", "అవకాశాలు", "వివరాలు", "cheppu", "enti", "career")):
        return (
            f"**{career['name']} ({career['category']})** గురించి వివరాలు:\n\n"
            f"• **వీరు ఏం చేస్తారు:** {career['what_they_do'][0]} మరియు {career['what_they_do'][1]}\n"
            f"• **కావలసిన సామర్థ్యాలు:** {', '.join(career['required_abilities'][:3])}\n"
            f"• **నేర్చుకోవాల్సిన స్కిల్స్:** {', '.join(career['skills_to_learn'][:3])}\n"
            f"• **ఫీల్డ్‌లోకి ప్రవేశించే విధానం:** {career['how_to_enter'][0]}\n"
            f"• **సర్టిఫికేషన్స్ & ఇంటర్న్‌షిప్స్:** {career['certifications'][0]} | {career['internships'][0]}\n"
            f"• **వ్యాపార అవకాశాలు (Entrepreneurship):** {career['entrepreneurship'][0]}\n"
            f"• **భవిష్యత్తు ఎదుగుదల:** {career['future_growth']}\n\n"
            f"ఈ కెరీర్ పూర్తి వివరాలను **Explore Careers -> {career['name']}** లో సేవ్ చేసి మీ రోడ్‌మ్యాప్ చూడవచ్చు!"
        )

    # 2. Abilities, strengths, hidden talents
    if any(k in q for k in ("ability", "abilities", "strength", "talent", "skill", "good at", "సామర్థ్య", "ప్రతిభ", "బలాలు", "స్కిల్", "naa ", "naaku")):
        lines = [f"నమస్కారం **{name}**! మీ ఇప్పటివరకు ప్రొఫైల్ ప్రకారం మీ బలాలు ఇవి:"]
        if skills:
            top_sk = sorted(skills.items(), key=lambda kv: -kv[1]["score"])[:3]
            sk_str = ", ".join(f"**{SKILL_TELUGU.get(k, v['label'])}** ({v['score']}%)" for k, v in top_sk)
            lines.append(f"• **మీ ప్రధాన స్కిల్స్:** {sk_str}.")
        else:
            lines.append("• మీరు ఇంకా **Prove Your Skills (10-Skill Challenges)** పూర్తి చేయలేదు — అవి పూర్తి చేస్తే మీ అసలు సామర్థ్యాలు స్పష్టంగా తెలుస్తాయి.")
        if talents:
            t_str = ", ".join(f"**{t['title']}**" for t in talents[:3])
            lines.append(f"• **దాగి ఉన్న ప్రతిభ (Hidden Talents):** {t_str} — {talents[0]['evidence']}")
        else:
            lines.append("• **Hidden Talent Lab** లోని యాక్టివిటీలు ప్రయత్నించి మీలోని దాగి ఉన్న ప్రతిభను కనుగొనండి.")
        if interests:
            top_in = top_interests(interests, 2)
            in_str = ", ".join(f"{INTEREST_TELUGU.get(k, k)} ({v}%)" for k, v in top_in)
            lines.append(f"• **ఆసక్తులు:** {in_str}.")
        if style:
            lines.append(f"• **సమస్య పరిష్కార శైలి:** {style}.")
        if hobbies:
            lines.append(f"• **మీ హాబీలు:** {', '.join(hobbies[:3])}.")
        return "\n".join(lines)

    # 3. Career recommendations
    if any(k in q for k in ("career", "match", "recommend", "suit", "opportunity", "opportunities", "కెరీర్", "ఉద్యోగ", "సరిపో", "అవకాశ", "manchi")):
        if not recs:
            return (
                f"{name}, మీకు సరిపోయే కెరీర్‌లను కచ్చితంగా చెప్పడానికి ముందు **Discover Yourself** లేదా **Prove Your Skills** "
                "పూర్తి చేయండి. అప్పుడు నేను మీ బలాల ఆధారంగా మీకు ఏ కెరీర్‌లు ఎందుకు సరిపోతాయో తెలుగులో వివరిస్తాను!"
            )
        lines = [f"**{name}**, మీ ఆసక్తులు, స్కిల్స్ మరియు ప్రతిభ ఆధారంగా మీకు సరిపోయే కెరీర్‌లు:"]
        for r in recs[:4]:
            why = r["reasons"][0] if r["reasons"] else r["summary"]
            lines.append(f"• **{r['name']}** ({r['category']} — మ్యాచ్ {r['score']}%): {why}")
        lines.append("\nఏదైనా ఒక కెరీర్ పేరు అడిగితే దాని జాబ్, సర్టిఫికేషన్ మరియు ఎంటర్‌ప్రెన్యూర్‌షిప్ అవకాశాలు చెప్తాను!")
        return "\n".join(lines)

    # 4. Improvement / Roadmap / Next steps
    if any(k in q for k in ("improve", "roadmap", "next", "learn", "plan", "grow", "మెరుగు", "రోడ్", "తదుపరి", "ఏం చేయాలి", "ela", "nerchuko")):
        lines = [f"**{name}**, మీ తదుపరి అభివృద్ధి ప్రణాళిక:"]
        if skills:
            weakest = sorted(skills.items(), key=lambda kv: kv[1]["score"])[:2]
            for k, v in weakest:
                lines.append(f"• **{SKILL_TELUGU.get(k, v['label'])} ({v['score']}%) పెంచుకోవడానికి:** {SKILL_TIPS[k]}")
        else:
            lines.append("• ముందుగా **Prove Your Skills** ఛాలెంజ్‌లు పూర్తి చేసి మీ 10 స్కిల్స్ స్కోర్ తెలుసుకోండి.")
        if recs:
            c = CAREER_INDEX.get(recs[0]["key"])
            if c:
                lines.append(f"• **ప్రాక్టికల్ ప్రాజెక్ట్ ({c['name']}):** {c['projects'][0]}")
                lines.append(f"• **ఉచిత వనరు:** {c['learning_resources'][0]}")
        lines.append("• మీ **My Roadmap** పేజీలో ప్రతి దశను టిక్ చేస్తూ ప్రోగ్రెస్ ట్రాక్ చేయండి.")
        return "\n".join(lines)

    # 5. Emerging / surprising careers
    if any(k in q for k in ("emerging", "new", "future", "hidden", "unknown", "కొత్త", "భవిష్యత్తు")):
        return (
            "మీరు ఊహించని కొత్త తరం కెరీర్ అవకాశాలు కొన్ని:\n"
            "• **Drone Pilot & Geospatial Mapping Specialist:** వ్యవసాయం, స్మార్ట్ సిటీలు, డిజాస్టర్ రెస్క్యూలో డ్రోన్ మ్యాపింగ్.\n"
            "• **Climate & Sustainability Strategist:** కంపెనీలు ప్లాస్టిక్, కార్బన్ తగ్గించడానికి సహాయం చేయడం.\n"
            "• **AgriTech & Smart Farming Innovator:** IoT సెన్సార్లు, హైడ్రోపోనిక్స్‌తో ఆధునిక వ్యవసాయం.\n"
            "• **Sports Performance Analyst:** మ్యాచ్ డేటా మరియు వీడియో విశ్లేషణతో అథ్లెట్లకు కోచింగ్.\n"
            "• **Robotics, EV & Mechatronics Specialist:** ఎలక్ట్రిక్ వాహనాలు మరియు ఆటోమేషన్ రంగం."
        )

    # Default helpful Telugu response
    top_msg = f" మీ టాప్ కెరీర్ మ్యాచ్ **{recs[0]['name']} ({recs[0]['score']}%)**." if recs else ""
    return (
        f"నమస్కారం **{name}**! నేను మీ **DISHA AI కెరీర్ మిత్రుడిని**. గుడ్డిగా భవిష్యత్తును ఎంచుకోవద్దు — మీ సామర్థ్యాలను తెలుసుకొని ముందుకు వెళ్ళండి.{top_msg}\n\n"
        "నన్ను మీరు ఇవి అడగొచ్చు:\n"
        "1. \"నా బలాలు మరియు దాగి ఉన్న ప్రతిభ ఏమిటి?\"\n"
        "2. \"నాకు ఏ కెరీర్‌లు ఎందుకు సరిపోతాయి?\"\n"
        "3. \"AI & ML Engineer లేదా AgriTech గురించి చెప్పు\"\n"
        "4. \"నా స్కిల్స్ ఎలా మెరుగుపరుచుకోవాలి?\""
    )


def _reply_english(message, snapshot, recs):
    q = (message or "").lower()
    name = snapshot["profile"]["full_name"].split()[0] if snapshot.get("profile") else "there"
    skills = snapshot.get("skills") or {}
    interests = snapshot.get("interests") or {}
    talents = (snapshot.get("talents") or {}).get("discovered", [])
    hobbies = snapshot.get("hobbies") or []
    style = snapshot.get("problem_style") or ""

    # 1. Specific career inquiry
    career = _find_career_in_query(q)
    if career and any(k in q for k in ("about", "tell", "how", "enter", "job", "what", "resource", "cert", "intern", "startup", "entrepreneur", "growth", "explain", "details")):
        return (
            f"**{career['name']}** ({career['category']})\n"
            f"_{career['tagline']}_\n\n"
            f"• **What they actually do:** {career['what_they_do'][0]} {career['what_they_do'][1]}\n"
            f"• **Required abilities:** {', '.join(career['required_abilities'][:3])}\n"
            f"• **Skills to learn:** {', '.join(career['skills_to_learn'][:4])}\n"
            f"• **How to enter:** {career['how_to_enter'][0]} {career['how_to_enter'][1]}\n"
            f"• **Certifications & Internships:** {career['certifications'][0]} | {career['internships'][0]}\n"
            f"• **Entrepreneurship angle:** {career['entrepreneurship'][0]}\n"
            f"• **Future growth:** {career['future_growth']}\n\n"
            f"Open **Explore Careers -> {career['name']}** to bookmark it and track your action steps!"
        )

    # 2. Abilities, strengths, talents, skills
    if any(k in q for k in ("ability", "abilities", "strength", "talent", "skill", "good at", "profile", "discover")):
        lines = [f"Here is what you have shown so far, **{name}**:"]
        if skills:
            top_sk = sorted(skills.items(), key=lambda kv: -kv[1]["score"])[:3]
            lines.append("• **Top proved skills:** " + ", ".join(f"**{v['label']}** ({v['score']}%)" for _, v in top_sk) + ".")
        else:
            lines.append("• You haven't completed the **Prove Your Skills** challenges yet—finish those to measure all 10 practical skills.")
        if talents:
            lines.append("• **Hidden talents discovered:** " + ", ".join(f"**{t['title']}**" for t in talents[:3]) + f" — _{talents[0]['evidence']}_")
        else:
            lines.append("• Try the **Hidden Talent Lab** activities to surface abilities you might overlook.")
        if interests:
            top_in = top_interests(interests, 2)
            lines.append("• **Strongest interests:** " + ", ".join(f"{INTEREST_CATEGORIES[k]['label']} ({v}%)" for k, v in top_in) + ".")
        if style:
            lines.append(f"• **Problem-solving style:** {style}.")
        if hobbies:
            lines.append(f"• **Hobbies fueling your energy:** {', '.join(hobbies[:4])}.")
        return "\n".join(lines)

    # 3. Career recommendations
    if any(k in q for k in ("career", "match", "recommend", "suit", "opportunity", "opportunities", "job", "future", "which field")):
        if not recs:
            return (
                f"{name}, complete **Discover Yourself** or **Prove Your Skills** first so I can match you to real-world careers "
                "and explain specifically why each one fits your strengths!"
            )
        lines = [f"**{name}**, based on your abilities, hidden talents, and interests, here are your strongest matches:"]
        for r in recs[:4]:
            why = r["reasons"][0] if r["reasons"] else r["summary"]
            tag = " _(Hidden Gem)_" if r.get("unexpected") else ""
            lines.append(f"• **{r['name']}** ({r['score']}% match — {r['category']}){tag}: {why}")
        lines.append("\nAsk me about any specific career (e.g., *'How do I enter UI/UX Design?'* or *'Tell me about AgriTech'*) for entry paths, certifications, internships, and startup ideas!")
        return "\n".join(lines)

    # 4. Improvement / Roadmap / Next step
    if any(k in q for k in ("improve", "roadmap", "next", "learn", "plan", "grow", "practice", "weak")):
        lines = [f"Actionable next steps for you, **{name}**:"]
        if skills:
            weakest = sorted(skills.items(), key=lambda kv: kv[1]["score"])[:2]
            for k, v in weakest:
                lines.append(f"• **Grow {v['label']} ({v['score']}%):** {SKILL_TIPS[k]}")
        else:
            lines.append("• Start with the **Prove Your Skills** challenges so we can pinpoint which of the 10 skills to boost first.")
        if recs:
            c = CAREER_INDEX.get(recs[0]["key"])
            if c:
                lines.append(f"• **Hands-on mini-project ({c['name']}):** {c['projects'][0]}")
                lines.append(f"• **Free resource to start today:** {c['learning_resources'][0]}")
        lines.append("• Check off steps on your **My Roadmap** page to track real progress.")
        return "\n".join(lines)

    # 5. Emerging / unexpected opportunities
    if any(k in q for k in ("emerging", "new", "unusual", "different", "never knew", "explore")):
        return (
            "Here are exciting real-world careers many students never hear about:\n"
            "• **Drone Pilot & Geospatial Mapping Specialist** — mapping farms, smart cities, and disaster zones.\n"
            "• **Climate & Sustainability Strategist** — helping organizations cut waste and switch to clean energy.\n"
            "• **AgriTech & Smart Farming Innovator** — blending sensors, biology, and business to transform agriculture.\n"
            "• **Sports Performance Analyst & Coach** — turning match video and stats into winning strategy.\n"
            "• **Robotics, EV & Mechatronics Specialist** — building and diagnosing electric vehicles and smart machines."
        )

    # Default helpful English response
    hint = f" Your current top match is **{recs[0]['name']} ({recs[0]['score']}%)**." if recs else ""
    return (
        f"Hi **{name}**! I'm your **DISHA AI Career Assistant** (English & తెలుగు).{hint}\n"
        "Remember: *Don't choose your future blindly — discover your abilities, prove your potential, and explore your opportunities.*\n\n"
        "Try asking me:\n"
        "• \"What are my strongest abilities and hidden talents?\"\n"
        "• \"Which careers fit me and why?\"\n"
        "• \"Tell me about Data Science / Digital Marketing / Defence / Content Creation\"\n"
        "• \"How can I improve my lowest skills?\"\n"
        "• \"నా బలాలు మరియు కెరీర్ అవకాశాలు తెలుగులో చెప్పు\""
    )


def generate_reply(message, requested_lang, snapshot, recs, api_key=""):
    """Return (reply_text, resolved_lang)."""
    lang = detect_language(message, requested_lang)
    ai_text = _try_gemini(api_key, message, lang, snapshot, recs)
    if ai_text:
        return ai_text, lang
    if lang == "te":
        return _reply_telugu(message, snapshot, recs), "te"
    return _reply_english(message, snapshot, recs), "en"
