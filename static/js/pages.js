(function () {
  "use strict";

  var main = document.getElementById("main");
  var nav = document.getElementById("site-nav-links");
  var notice = document.getElementById("notice-region");
  var STORAGE_KEY = "disha-ai-static-v1";
  var alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  var db;
  var state = { profiles: [], activeEmail: "" };

  function esc(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }
  function href(route) { return "#/" + route; }
  function list(items, className) {
    return "<ul" + (className ? ' class="' + className + '"' : "") + ">" +
      (items || []).map(function (item) { return "<li>" + esc(item) + "</li>"; }).join("") + "</ul>";
  }
  function alertBox(text, type) {
    return '<div class="alert alert-' + (type || "info") + '">' + esc(text) + "</div>";
  }
  function card(title, body, extra) {
    return '<section class="panel ' + (extra || "") + '"><h2 class="h5 mb-3">' +
      esc(title) + "</h2>" + body + "</section>";
  }
  function progressBar(score) {
    var pct = Math.max(0, Math.min(100, Number(score) || 0));
    return '<div class="progress progress-disha mt-1" role="progressbar" aria-valuenow="' +
      pct + '" aria-valuemin="0" aria-valuemax="100"><div class="progress-bar" style="width:' +
      pct + '%"></div></div>';
  }
  function flash(message, type) {
    notice.innerHTML = message ? '<div class="alert alert-' + (type || "info") +
      ' alert-dismissible fade show" role="status">' + esc(message) +
      '<button type="button" class="btn-close" aria-label="Close"></button></div>' : "";
    var close = notice.querySelector(".btn-close");
    if (close) close.addEventListener("click", function () { notice.innerHTML = ""; });
  }
  function readState() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        var parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.profiles)) state = parsed;
      }
    } catch (error) {
      throw new Error("DISHA AI could not read this browser's saved data. Check browser storage settings and reload.");
    }
  }
  function persist() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (error) {
      throw new Error("DISHA AI could not save your progress. Your browser storage may be full or disabled.");
    }
  }
  function profile() {
    return state.profiles.find(function (item) { return item.email === state.activeEmail; }) || null;
  }
  function ensureProfile() {
    if (profile()) return true;
    main.innerHTML = '<div class="container page">' +
      '<div class="panel-accent text-center"><h1 class="h3">Create a student profile first</h1>' +
      '<p class="text-muted">Your discoveries and progress are stored in this browser.</p>' +
      '<a class="btn btn-disha" href="' + href("register") + '">Create profile</a></div></div>';
    return false;
  }
  function setNav() {
    var p = profile();
    var links = [
      ["Dashboard", "dashboard"], ["Discover Yourself", "assessment"],
      ["Talent Lab", "talents"], ["Prove Skills", "challenges"],
      ["Explore Careers", "careers"], ["My Roadmap", "my-roadmap"],
      ["AI Assistant", "assistant"]
    ];
    nav.innerHTML = links.map(function (item) {
      return '<li class="nav-item"><a class="nav-link" href="' + href(item[1]) + '">' +
        esc(item[0]) + "</a></li>";
    }).join("") +
      '<li class="nav-item"><a class="nav-link" href="' + href("guardian") + '">Parents &amp; Mentors</a></li>' +
      (p
        ? '<li class="nav-item ms-xl-2"><span class="nav-user-avatar me-2" title="' + esc(p.full_name) +
          '">' + esc(p.full_name.charAt(0).toUpperCase()) + '</span><a class="btn btn-sm btn-outline-disha" href="' +
          href("login") + '">Switch profile</a></li>'
        : '<li class="nav-item"><a class="nav-link" href="' + href("login") + '">Log in</a></li>' +
          '<li class="nav-item ms-xl-2"><a class="btn btn-sm btn-disha" href="' + href("register") + '">Start Discovering</a></li>');
  }
  function interestLevel(value) {
    return value >= 70 ? "High" : value >= 45 ? "Medium" : "Low";
  }
  function skillLevel(value) {
    return value >= 75 ? "Strong" : value >= 45 ? "Developing" : "Emerging";
  }
  function interestScores(p) { return p && p.assessment ? p.assessment.scores : null; }
  function skillScores(p) { return p && p.skills ? p.skills : null; }
  function talentTags(p) {
    var found = {};
    Object.keys((p && p.talents) || {}).forEach(function (key) {
      (p.talents[key].tags || []).forEach(function (tag) { found[tag] = true; });
    });
    return Object.keys(found);
  }
  function topInterests(scores, count) {
    return Object.keys(scores || {}).map(function (key) {
      return [key, scores[key]];
    }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, count);
  }
  function scoreFeatures(p) {
    return {
      interests: interestScores(p) || {},
      skills: skillScores(p) || {},
      talents: talentTags(p),
      style: (p && p.problem_style) || "",
      text: ((p && p.hobbies) || []).concat((p && p.subjects) || []).join(" ").toLowerCase()
    };
  }
  function careerMatches(p) {
    var f = scoreFeatures(p);
    if (!Object.keys(f.interests).length && !Object.keys(f.skills).length && !f.talents.length) return [];
    var ranked = db.careers.map(function (career) {
      var parts = [];
      if (Object.keys(f.interests).length) {
        var is = career.interests || {}, iTotal = 0, iWeight = 0;
        Object.keys(is).forEach(function (key) {
          iTotal += is[key] * (f.interests[key] || 0) / 100;
          iWeight += is[key];
        });
        parts.push([0.35, iWeight ? iTotal / iWeight : 0]);
      }
      if (Object.keys(f.skills).length) {
        var ss = career.skills || {}, sTotal = 0, sWeight = 0;
        Object.keys(ss).forEach(function (key) {
          sTotal += ss[key] * (f.skills[key] || 0) / 100;
          sWeight += ss[key];
        });
        parts.push([0.40, sWeight ? sTotal / sWeight : 0]);
      }
      if (f.talents.length) {
        var overlaps = (career.talents || []).filter(function (tag) { return f.talents.indexOf(tag) >= 0; }).length;
        parts.push([0.15, Math.min(1, overlaps / 2)]);
      }
      if (f.style || f.text) {
        var styleHit = (career.styles || []).indexOf(f.style) >= 0 ? 1 : 0.35;
        var words = (career.category + " " + career.name + " " + career.summary).toLowerCase().split(/\s+/);
        var hits = words.filter(function (word) {
          return word.length > 4 && f.text.indexOf(word) >= 0;
        }).length;
        var hobbyHit = f.text ? Math.min(1, 0.3 + hits * 0.25) : 0.5;
        parts.push([0.10, 0.65 * styleHit + 0.35 * hobbyHit]);
      }
      var weight = parts.reduce(function (sum, part) { return sum + part[0]; }, 0);
      var score = Math.round(parts.reduce(function (sum, part) { return sum + part[0] * part[1]; }, 0) / weight * 100);
      var reasons = [];
      Object.keys(career.skills || {}).sort(function (a, b) {
        return career.skills[b] * (f.skills[b] || 0) - career.skills[a] * (f.skills[a] || 0);
      }).slice(0, 2).forEach(function (skill) {
        if (f.skills[skill] >= 55 && db.skills[skill]) {
          reasons.push("Your proved " + db.skills[skill].label.toLowerCase() + " (" + f.skills[skill] +
            "%, " + skillLevel(f.skills[skill]).toLowerCase() + ") directly powers this role.");
        }
      });
      var matched = (career.talents || []).filter(function (tag) { return f.talents.indexOf(tag) >= 0; });
      if (matched.length) reasons.push("Your Hidden Talent Lab surfaced '" + matched[0] + "'—a natural advantage here.");
      topInterests(f.interests, 7).sort(function (a, b) {
        return (career.interests[b[0]] || 0) * b[1] - (career.interests[a[0]] || 0) * a[1];
      }).slice(0, 2).forEach(function (entry) {
        if (entry[1] >= 55 && db.interests[entry[0]]) {
          reasons.push("Matches your " + db.interests[entry[0]].label.toLowerCase() + " interest (" + entry[1] + "%).");
        }
      });
      if (f.style && (career.styles || []).indexOf(f.style) >= 0) reasons.push("Fits your '" + f.style + "' problem-solving style.");
      if (!reasons.length) reasons.push("A discovery option aligned with your overall curiosity profile.");
      if (!Object.keys(f.skills).length) reasons.push("Complete practical skill challenges to sharpen this match.");
      if (!f.talents.length) reasons.push("Try the Hidden Talent Lab to uncover extra natural strengths for this path.");
      var growth = Object.keys(career.skills || {}).filter(function (key) {
        return career.skills[key] >= 2 && f.skills[key] != null && f.skills[key] < 60 && db.skills[key];
      }).sort(function (a, b) { return career.skills[b] - career.skills[a]; }).slice(0, 2)
        .map(function (key) { return "Develop " + db.skills[key].label.toLowerCase() + " (" + f.skills[key] + "% -> 75%+)."; });
      var categoryWords = career.category.toLowerCase().split(/\s+/).filter(function (word) { return word.length > 3; });
      return {
        career: career,
        score: score,
        tier: score >= 72 ? "Strong match" : score >= 56 ? "Good match" : "Worth exploring",
        reasons: reasons.slice(0, 4),
        growth: growth,
        unexpected: !!f.text && !categoryWords.some(function (word) { return f.text.indexOf(word) >= 0; })
      };
    }).sort(function (a, b) { return b.score - a.score; });
    var picks = [], counts = {};
    ranked.forEach(function (item) {
      var category = item.career.category;
      if (picks.length < 8 && (counts[category] || 0) < 2) {
        picks.push(item);
        counts[category] = (counts[category] || 0) + 1;
      }
    });
    return picks;
  }
  function interestMarkup(scores) {
    if (!scores) return '<p class="small text-muted">Complete Discover Yourself to see your interest profile.</p>';
    return Object.keys(db.interests).map(function (key) {
      var value = scores[key] || 0;
      return '<div class="mb-3"><div class="d-flex justify-content-between small"><strong>' +
        esc(db.interests[key].label) + ' · ' + esc(interestLevel(value)) + '</strong><span>' +
        value + '%</span></div>' + progressBar(value) + '<div class="small text-muted mt-1">' +
        esc(db.interests[key].blurb) + '</div></div>';
    }).join("");
  }
  function skillMarkup(scores) {
    if (!scores || !Object.keys(scores).length) {
      return '<p class="small text-muted">Complete the practical challenges to see your 10-skill profile.</p>';
    }
    return Object.keys(db.skills).map(function (key) {
      if (scores[key] == null) return "";
      return '<div class="mb-2"><div class="d-flex justify-content-between small"><strong>' +
        esc(db.skills[key].label) + ' · ' + esc(skillLevel(scores[key])) + '</strong><span>' +
        scores[key] + '%</span></div>' + progressBar(scores[key]) + '</div>';
    }).join("");
  }
  function careerCard(match, saved, catalogue) {
    var c = match.career;
    var fit = match.score == null ? "" : '<span class="badge badge-tier tier-' +
      (match.score >= 72 ? "a" : match.score >= 56 ? "b" : "c") + '">' + esc(match.tier) + " · " + match.score + '%</span>';
    var savedClass = saved ? "btn-disha" : "btn-outline-disha";
    return '<div class="col-md-6 col-xl-4"><article class="panel h-100 d-flex flex-column">' +
      '<div class="d-flex justify-content-between align-items-start"><i class="bi ' + esc(c.icon) +
      ' fs-3 text-primary"></i><div class="d-flex gap-1">' + (match.unexpected ? '<span class="badge badge-gem">Hidden Gem</span>' : "") + fit + '</div></div>' +
      '<h3 class="h5 mt-2 mb-0">' + esc(c.name) + '</h3><div class="small text-muted mb-2">' +
      esc(c.category) + '</div><p class="small">' + esc(c.summary) + '</p>' +
      (catalogue ? "" : '<strong class="small">Why this suits you</strong>' + list(match.reasons, "small ps-3 mb-2") +
        (match.growth.length ? '<p class="small text-muted">' + esc(match.growth.join(" ")) + "</p>" : "")) +
      '<div class="d-flex gap-2 mt-auto pt-2"><a class="btn btn-sm ' +
      (catalogue ? "btn-outline-disha" : "btn-disha") + ' flex-grow-1" href="' + href("career/" + encodeURIComponent(c.key)) +
      '">' + (catalogue ? "Discover Opportunity" : "Explore Opportunities") + '</a><button type="button" class="btn btn-sm ' +
      savedClass + ' save-career-btn" data-key="' + esc(c.key) + '" aria-label="' + (saved ? "Remove " : "Save ") +
      esc(c.name) + '"><i class="bi ' + (saved ? "bi-bookmark-fill" : "bi-bookmark") + '"></i></button></div></article></div>';
  }
  function recommendationSummary(matches) {
    if (!matches.length) return '<p class="small text-muted">Complete an activity to unlock personalized career matches.</p>';
    return '<div class="list-group list-group-flush">' + matches.slice(0, 6).map(function (item) {
      return '<a class="list-group-item list-group-item-action d-flex align-items-center gap-3 px-0" href="' +
        href("career/" + encodeURIComponent(item.career.key)) + '"><i class="bi ' + esc(item.career.icon) +
        ' fs-4 text-primary"></i><span class="flex-grow-1"><strong>' + esc(item.career.name) +
        '</strong><span class="small text-muted d-block">' + esc(item.career.category) + " · " +
        esc(item.reasons[0]) + '</span></span><span class="badge badge-soft">' + item.score + "%</span></a>";
    }).join("") + "</div>";
  }
  function talentSummary(p) {
    var talents = p ? p.talents || {} : {};
    var tags = {};
    Object.keys(talents).forEach(function (key) {
      (talents[key].tags || []).forEach(function (tag) {
        if (!tags[tag]) tags[tag] = { score: 0, n: 0, evidence: talents[key].evidence };
        tags[tag].score += talents[key].score;
        tags[tag].n += 1;
      });
    });
    return Object.keys(tags).map(function (name) {
      return { name: name, confidence: Math.round(tags[name].score / tags[name].n), evidence: tags[name].evidence,
        meta: db.talent_badges[name] || {} };
    }).sort(function (a, b) { return b.confidence - a.confidence; });
  }
  function scoreChallenge(challenge, answer) {
    var text = String(answer || "").trim();
    if (challenge.type === "ideas") {
      var seen = {};
      var ideas = text.split(/[\n;]+/).map(function (item) {
        return item.replace(/^\s*(?:[-*•]|\d+[.)])\s*/, "").trim();
      }).filter(function (item) {
        var key = item.toLowerCase();
        if (item.length < 4 || !/[A-Za-z\u0C00-\u0C7F]/.test(item) || seen[key]) return false;
        seen[key] = true;
        return true;
      }).slice(0, 10);
      var detail = ideas.filter(function (item) { return item.split(/\s+/).length >= 3; }).length;
      var score = ideas.length ? Math.min(1, Math.min(ideas.length, 4) / 4 * 0.8 + (detail >= 2 ? 0.2 : detail ? 0.1 : 0)) : 0;
      return { score: score, correct: score >= 0.65, feedback: ideas.length
        ? "You shared " + ideas.length + " distinct idea(s). Add varied, practical details to strengthen your response."
        : "Write at least one specific idea to receive a score." };
    }
    if (challenge.type === "written") {
      var words = text.match(/[A-Za-z0-9\u0C00-\u0C7F]+/g) || [];
      var lower = text.toLowerCase(), points = 0;
      if (words.length >= 15) points += 0.35;
      else if (words.length >= 8) points += 0.2;
      if (["understand", "appreciate", "please", "thank", "sorry", "team", "help", "together", "listen", "respect", "feel"].some(function (word) { return lower.indexOf(word) >= 0; })) points += 0.35;
      if (["can", "will", "let's", "suggest", "plan", "step", "schedule", "check", "solve", "share", "option", "meet"].some(function (word) { return lower.indexOf(word) >= 0; })) points += 0.3;
      return { score: Math.min(1, points), correct: points >= 0.65,
        feedback: words.length < 6 ? "Your response is very brief. Aim for 20–50 clear words with respect and one concrete next step." :
          points >= 0.75 ? "Strong practical response: clear detail, constructive tone, and an actionable next step." :
            "Good start. Add context, acknowledge another person's perspective, and propose a next step." };
    }
    if (challenge.type === "numeric") {
      var number = Number(text.replace(/[^0-9.\-]/g, ""));
      var target = Number(challenge.correct);
      var ok = text !== "" && Number.isFinite(number) && Math.abs(number - target) <= Math.max(0.5, Math.abs(target) * 0.02);
      return { score: ok ? 1 : 0, correct: ok, feedback: challenge.explanation };
    }
    var picked = Number(text);
    var right = text !== "" && picked === challenge.correct;
    return { score: right ? 1 : 0, correct: right, feedback: challenge.explanation };
  }
  function summarizeSkills(p) {
    var scores = {};
    if (!p || !p.challenge_results) return scores;
    Object.keys(db.skills).forEach(function (skill) {
      var items = db.challenges.filter(function (challenge) {
        return challenge.skill === skill && p.challenge_results[challenge.id];
      });
      if (!items.length) return;
      var average = items.reduce(function (sum, challenge) {
        return sum + p.challenge_results[challenge.id].score;
      }, 0) / items.length;
      scores[skill] = Math.round(average * 100);
    });
    return scores;
  }
  function evaluateActivity(activity, formData) {
    var payload = {};
    formData.forEach(function (value, key) { payload[key] = value; });
    if (activity.key === "pattern_spotter") {
      var right = activity.puzzles.filter(function (puzzle) { return String(payload[puzzle.id]) === String(puzzle.correct); }).length;
      return {
        score: Math.round(right / activity.puzzles.length * 100),
        tags: right >= 2 ? ["Pattern Finder", "Systems Detective"] : right === 1 ? ["Pattern Finder"] : [],
        evidence: right >= 2 ? "Solved " + right + "/" + activity.puzzles.length + " multi-step pattern and systems puzzles accurately." :
          right === 1 ? "Spotted one hidden sequence rule; more practice will sharpen this." : "Completed the pattern lab; try tracing one rule at a time."
      };
    }
    if (activity.key === "lateral_inventor") {
      var ideas = String(payload.ideas || "").split(/[\n;]+/).filter(function (line) { return line.trim().length >= 6; });
      var bridgeOk = String(payload.bridge) === String(activity.bridge_correct);
      return {
        score: Math.round((Math.min(ideas.length, 3) / 3 * 0.7 + (bridgeOk ? 0.3 : 0)) * 100),
        tags: (ideas.length >= 2 ? ["Lateral Innovator"] : []).concat((bridgeOk || ideas.length >= 3) ? ["Visual Composer"] : []),
        evidence: "Combined unrelated concepts into " + ideas.length + " original idea(s)" + (bridgeOk ? " and solved the conceptual bridge." : ".")
      };
    }
    var q1 = String(payload.q1) === String(activity.q1_correct);
    var q2 = String(payload.q2) === String(activity.q2_correct);
    var pair = activity.badge_pair || [];
    return {
      score: (Number(q1) + Number(q2)) * 50,
      tags: (q1 ? [pair[0]] : []).concat(q2 ? [pair[1]] : []),
      evidence: q1 && q2 ? "Nailed both diagnosis and action in '" + activity.title + "'." :
        q1 || q2 ? "Showed a strong instinct in '" + activity.title + "'." :
          "Completed '" + activity.title + "'—review the clues to uncover the hidden dynamic."
    };
  }
  function skillAdvice(p) {
    var scores = summarizeSkills(p), keys = Object.keys(scores);
    return keys.sort(function (a, b) { return scores[a] - scores[b]; }).slice(0, 3).map(function (key) {
      return { key: key, label: db.skills[key].label, score: scores[key], tip: db.skill_tips[key] };
    });
  }
  function careerSteps(career, p) {
    var skills = summarizeSkills(p), steps = [
      { id: "explore-1", phase: "Explore the Field", text: "Learn what a " + career.name + " does day-to-day: " + career.what_they_do[0] },
      { id: "explore-2", phase: "Explore the Field", text: "Check out a beginner resource: " + career.learning_resources[0] + "." },
      { id: "explore-3", phase: "Explore the Field", text: "Talk to or follow one practitioner and note three surprises about their daily work." }
    ];
    Object.keys(career.skills || {}).sort(function (a, b) { return career.skills[b] - career.skills[a]; })
      .filter(function (key) { return career.skills[key] >= 1.5 && (skills[key] == null || skills[key] < 70); })
      .slice(0, 3).forEach(function (key) {
        steps.push({ id: "skill-" + key, phase: "Build Core Abilities",
          text: "Strengthen " + db.skills[key].label.toLowerCase() + ": " + db.skill_tips[key] });
      });
    career.projects.forEach(function (project, index) {
      steps.push({ id: "build-" + (index + 1), phase: "Prove Your Skills", text: "Complete mini-project #" + (index + 1) + ": " + project + "." });
    });
    steps.push({ id: "opp-1", phase: "Unlock Opportunities", text: "Research starter entry and certification path: " + career.certifications[0] + "." });
    steps.push({ id: "opp-2", phase: "Unlock Opportunities", text: "Explore early hands-on exposure: " + career.internships[0] + "." });
    return steps;
  }
  function personalSteps(p, matches) {
    var interests = interestScores(p), skills = summarizeSkills(p), talents = talentSummary(p), hobbies = p.hobbies || [];
    var steps = [];
    var top = interests && topInterests(interests, 1)[0];
    steps.push({ id: "pd-discover-1", phase: "1. Harness Your Natural Strengths", text: top
      ? "Double down on your top " + db.interests[top[0]].label + " interest (" + top[1] + "%): explore a real-world problem in this space twice a week."
      : "Complete Discover Yourself so this roadmap maps directly to your interests and hobbies." });
    steps.push({ id: "pd-discover-2", phase: "1. Harness Your Natural Strengths", text: talents.length
      ? "Put your '" + talents[0].name + "' hidden talent to work on a real team or community project this week."
      : "Complete at least three interactive activities in the Hidden Talent Lab." });
    if (hobbies.length) steps.push({ id: "pd-discover-3", phase: "1. Harness Your Natural Strengths", text: "Turn your hobby (" + hobbies[0] + ") into a documented mini-portfolio item." });
    var skillKeys = Object.keys(skills);
    if (skillKeys.length) {
      skillKeys.sort(function (a, b) { return skills[a] - skills[b]; }).slice(0, 3).forEach(function (key) {
        steps.push({ id: "pd-skill-" + key, phase: "2. Level Up Key Skills", text: "Boost " + db.skills[key].label + " (currently " + skills[key] + "%): " + db.skill_tips[key] });
      });
      skillKeys.sort(function (a, b) { return skills[b] - skills[a]; });
      steps.push({ id: "pd-mentor-" + skillKeys[0], phase: "2. Level Up Key Skills",
        text: "Use your strongest proved skill—" + db.skills[skillKeys[0]].label + " (" + skills[skillKeys[0]] + "%)—to help a classmate." });
    } else {
      steps.push({ id: "pd-skill-start", phase: "2. Level Up Key Skills", text: "Take the 10-skill challenges to measure your practical abilities." });
    }
    if (matches.length) matches.slice(0, 2).forEach(function (match) {
      var career = match.career;
      steps.push({ id: "pd-proj-" + career.key, phase: "3. Prove Your Potential (Mini-Projects)", text: "[" + career.name + "] " + career.projects[0] + "." });
    });
    else steps.push({ id: "pd-proj-any", phase: "3. Prove Your Potential (Mini-Projects)", text: "Pick a real-world career in the Career Explorer and complete its first beginner mini-project." });
    if (matches.length) {
      steps.push({ id: "pd-opp-res", phase: "4. Explore Real-World Opportunities", text: "Start a free learning resource for " + matches[0].career.name + ": " + matches[0].career.learning_resources[0] + "." });
      steps.push({ id: "pd-opp-int", phase: "4. Explore Real-World Opportunities", text: "Research an internship or certification path: " + matches[0].career.internships[0] + "." });
    }
    steps.push({ id: "pd-opp-chat", phase: "4. Explore Real-World Opportunities", text: "Ask the Career Assistant to compare two careers and plan your next 30 days." });
    return steps;
  }
  function checklist(steps, done, kind) {
    var last = "";
    return steps.map(function (step) {
      var phase = step.phase !== last ? '<h3 class="h6 text-primary mt-4 mb-2">' + esc(step.phase) + "</h3>" : "";
      last = step.phase;
      var checked = (done || []).indexOf(step.id) >= 0;
      return phase + '<div class="form-check step-check-row"><input class="form-check-input step-check" type="checkbox" id="' +
        esc(kind + "-" + step.id) + '" data-step="' + esc(step.id) + '" data-kind="' + kind + '"' +
        (checked ? " checked" : "") + '><label class="form-check-label" for="' + esc(kind + "-" + step.id) +
        '">' + esc(step.text) + "</label></div>";
    }).join("");
  }
  function doneFor(p, kind, key) {
    if (kind === "personal") return p.personal_done || [];
    return (p.roadmap_done && p.roadmap_done[key]) || [];
  }
  function setDone(box, p) {
    var kind = box.dataset.kind, step = box.dataset.step, key = box.dataset.key;
    if (kind === "personal") {
      p.personal_done = p.personal_done || [];
      if (box.checked && p.personal_done.indexOf(step) < 0) p.personal_done.push(step);
      if (!box.checked) p.personal_done = p.personal_done.filter(function (item) { return item !== step; });
    } else {
      p.roadmap_done = p.roadmap_done || {};
      p.roadmap_done[key] = p.roadmap_done[key] || [];
      if (box.checked && p.roadmap_done[key].indexOf(step) < 0) p.roadmap_done[key].push(step);
      if (!box.checked) p.roadmap_done[key] = p.roadmap_done[key].filter(function (item) { return item !== step; });
    }
    persist();
    var container = box.closest(".roadmap-checklist");
    if (!container) return;
    var boxes = Array.prototype.slice.call(container.querySelectorAll(".step-check"));
    var completed = boxes.filter(function (item) { return item.checked; }).length;
    var percent = boxes.length ? Math.round(completed / boxes.length * 100) : 0;
    var bar = container.querySelector(".progress-bar"), text = container.querySelector(".progress-text");
    if (bar) bar.style.width = percent + "%";
    if (text) text.textContent = completed + " of " + boxes.length + " done (" + percent + "%)";
  }
  function renderLanding() {
    var cats = db.categories.map(function (category) {
      return '<span class="domain-chip"><i class="bi bi-compass text-primary"></i>' + esc(category) + "</span>";
    }).join("");
    main.innerHTML = '<section class="hero"><div class="container"><div class="row align-items-center gy-5"><div class="col-lg-7">' +
      '<span class="hero-kicker mb-3"><i class="bi bi-stars text-primary"></i> AI-powered ability &amp; opportunity discovery</span>' +
      '<h1 class="hero-title">Discover what you can do. Explore what is possible.</h1>' +
      '<p class="core-quote mt-3">"Don\'t choose your future blindly. Discover your abilities, prove your potential and explore your opportunities."</p>' +
      '<p class="lead text-muted mt-3">Go beyond marks and guesswork. Understand your interests, uncover hidden talents, prove 10 core skills in practical challenges, and explore ' +
      db.careers.length + '+ career worlds.</p><div class="d-flex flex-wrap gap-2 mt-4"><a class="btn btn-disha btn-lg" href="' +
      href(profile() ? "dashboard" : "register") + '">' + (profile() ? "Open My Dashboard" : "Start Your Discovery") +
      '</a><a class="btn btn-outline-disha btn-lg" href="#how">See How It Works</a></div><p class="small text-muted mt-3">' +
      '<i class="bi bi-translate me-1"></i>Includes bilingual local career guidance in <strong>English</strong> &amp; <strong>తెలుగు</strong>.</p>' +
      '</div><div class="col-lg-5"><div class="panel-accent text-center p-4"><i class="bi bi-compass display-1 text-primary"></i>' +
      '<h2 class="h4 mt-2">Your ability compass</h2><p class="text-muted mb-0">Interests · talents · practical skills · opportunities</p></div></div></div></div></section>' +
      '<section id="how" class="section"><div class="container"><h2 class="section-title text-center">From Self-Discovery to Real-World Opportunities</h2>' +
      '<p class="text-muted text-center mb-4">Four active steps that reveal what you are genuinely capable of.</p><div class="row g-4">' +
      [["Discover Yourself", "Map interests, hobbies, personality preferences, and your natural problem-solving style."],
        ["Uncover Hidden Talents", "Play five interactive labs in patterns, invention, empathy, strategy, and root-cause detection."],
        ["Prove 10 Core Skills", "Try practical tasks in creativity, logic, communication, leadership, and more."],
        ["Explore & Build a Roadmap", "Compare careers, save opportunities, track next steps, and ask for bilingual guidance."]]
        .map(function (item, index) { return '<div class="col-md-6 col-lg-3"><div class="step-item"><span class="step-no">' +
          (index + 1) + '</span><h3 class="h5">' + esc(item[0]) + '</h3><p class="text-muted small mb-0">' +
          esc(item[1]) + "</p></div></div>"; }).join("") + '</div></div></section>' +
      '<section class="section section-tint"><div class="container"><h2 class="section-title">10 Abilities Evaluated Through Real Tasks</h2>' +
      '<p class="text-muted mb-4">We don\'t just ask what you think—we let you prove what you can do.</p><div class="row g-3">' +
      Object.keys(db.skills).map(function (key) { return '<div class="col-sm-6 col-lg-4 col-xl-2 flex-grow-1" style="min-width:220px">' +
        '<div class="panel h-100 py-3 px-3"><i class="bi ' + esc(db.skills[key].icon) + ' feature-icon me-2"></i><strong>' +
        esc(db.skills[key].label) + "</strong></div></div>"; }).join("") + '</div></div></section>' +
      '<section id="careers" class="section"><div class="container"><h2 class="section-title">Explore ' + db.categories.length +
      '+ Real-World Career Worlds</h2><p class="text-muted">Explore what professionals do, how to enter, opportunities, and future growth.</p>' +
      '<div class="d-flex flex-wrap gap-2">' + cats + '</div><div class="cta-band mt-5"><div><h2 class="h3 mb-1">Ready to discover possibilities?</h2>' +
      '<p class="mb-0 opacity-75">Create your free local profile and begin exploring.</p></div><a class="btn btn-light btn-lg fw-semibold" href="' +
      href(profile() ? "dashboard" : "register") + '">Start Discovering</a></div></div></section>';
  }
  function renderRegister() {
    var stages = ["School Student (Grades 8-10)", "High School / Pre-University", "College / Undergraduate", "Self-Learner / Exploring Options"];
    main.innerHTML = '<div class="container auth-wrap"><div class="auth-card wide"><h1 class="h3 mb-1">Create your discovery profile</h1>' +
      '<p class="text-muted">Your profile and progress stay in this browser only. This static site does not use a server, password, or cloud account.</p>' +
      '<form id="register-form" class="needs-check" novalidate><div class="row g-3">' +
      '<div class="col-md-6"><label class="form-label" for="full_name">Full name</label><input class="form-control" id="full_name" name="full_name" required maxlength="60"></div>' +
      '<div class="col-md-6"><label class="form-label" for="email">Email (profile label)</label><input class="form-control" id="email" name="email" type="email" required maxlength="120"><div class="form-text">Used only to select this local profile; it is not sent anywhere.</div></div>' +
      '<div class="col-md-3"><label class="form-label" for="age">Age</label><input class="form-control" id="age" name="age" type="number" min="10" max="30" required></div>' +
      '<div class="col-md-5"><label class="form-label" for="stage">Current learning stage</label><select class="form-select" id="stage" name="stage" required><option value="">Choose…</option>' +
      stages.map(function (stage) { return '<option>' + esc(stage) + "</option>"; }).join("") + '</select></div>' +
      '<div class="col-md-4"><label class="form-label" for="location">Town or city</label><input class="form-control" id="location" name="location" maxlength="80" required></div>' +
      '<div class="col-md-6"><label class="form-label" for="language">Assistant language</label><select class="form-select" id="language" name="language"><option value="en">English</option><option value="te">తెలుగు (Telugu)</option></select></div>' +
      '<div class="col-12"><span class="form-label d-block">What sparks your curiosity? (pick 1 to 4)</span><div class="d-flex flex-wrap gap-2">' +
      db.curiosity_areas.map(function (area, index) { return '<input class="btn-check" type="checkbox" name="subjects" id="subject-' + index +
        '" value="' + esc(area) + '"><label class="btn btn-sm btn-outline-pill" for="subject-' + index + '">' + esc(area) + "</label>"; }).join("") +
      '</div></div></div><button class="btn btn-disha w-100 mt-4" type="submit">Start Discovering</button></form>' +
      '<p class="mt-3 mb-0 small">Already have a profile in this browser? <a href="' + href("login") + '">Switch to it</a></p>' +
      '<div class="small text-muted mt-3">Privacy note: browser storage is not encrypted or protected by a password. Do not use shared/public devices for personal information.</div>' +
      '</div></div>';
    document.getElementById("register-form").addEventListener("submit", function (event) {
      event.preventDefault();
      var form = event.currentTarget, values = new FormData(form);
      var name = String(values.get("full_name") || "").trim();
      var email = String(values.get("email") || "").trim().toLowerCase();
      var age = Number(values.get("age"));
      var subjects = values.getAll("subjects");
      if (!form.reportValidity() || name.length < 2 || /\d|[<>]/.test(name) ||
          age < 10 || age > 30 || String(values.get("location") || "").trim().length < 2 ||
          subjects.length < 1 || subjects.length > 4) {
        flash("Check your name, age, location, and choose 1 to 4 curiosity areas.", "warning");
        return;
      }
      if (state.profiles.some(function (item) { return item.email === email; })) {
        flash("This profile label already exists in this browser. Use Log in to switch to it.", "warning");
        return;
      }
      state.profiles.push({
        full_name: name, email: email, age: age, class_completed: String(values.get("stage")),
        location: String(values.get("location")).trim(), preferred_language: String(values.get("language")),
        subjects: subjects, hobbies: [], personality: {}, problem_style: "",
        assessment: null, challenge_results: {}, skills: {}, talents: {}, saved_keys: [],
        roadmap_done: {}, personal_done: [], chat: [], share_code: "", share_expires: 0
      });
      state.activeEmail = email;
      persist();
      flash("Your local profile is ready. Start with Discover Yourself.", "success");
      navigate("assessment");
    });
  }
  function renderLogin() {
    main.innerHTML = '<div class="container auth-wrap"><div class="auth-card"><h1 class="h3">Welcome back</h1>' +
      '<p class="text-muted">Select a profile saved in this browser. No password is stored or checked because GitHub Pages has no secure server.</p>' +
      '<form id="login-form"><label class="form-label" for="login-email">Profile email</label><input class="form-control" id="login-email" type="email" required autocomplete="email">' +
      '<button class="btn btn-disha w-100 mt-3" type="submit">Open local profile</button></form><p class="mt-3 mb-0 small">New here? <a href="' +
      href("register") + '">Create your profile</a></p><button class="btn btn-sm btn-link text-danger mt-3" id="delete-local">Delete all local DISHA profiles</button>' +
      '<p class="small text-muted mt-2">Deleting removes profiles and progress from this browser only.</p></div></div>';
    document.getElementById("login-form").addEventListener("submit", function (event) {
      event.preventDefault();
      var email = document.getElementById("login-email").value.trim().toLowerCase();
      if (!state.profiles.some(function (item) { return item.email === email; })) {
        flash("No matching profile was found in this browser. Create one to begin.", "warning");
        return;
      }
      state.activeEmail = email;
      persist();
      flash("Local profile opened.", "success");
      navigate("dashboard");
    });
    document.getElementById("delete-local").addEventListener("click", function () {
      if (!window.confirm("Delete all DISHA profiles and progress stored in this browser? This cannot be undone.")) return;
      state = { profiles: [], activeEmail: "" };
      persist();
      flash("Local profiles and progress were deleted.", "info");
      navigate("");
    });
  }
  function renderAssessment(query) {
    if (!ensureProfile()) return;
    var p = profile(), existing = p.assessment;
    if (existing && query.indexOf("retake=1") < 0) {
      var labels = topInterests(existing.scores, 7).map(function (entry) {
        var info = db.interests[entry[0]];
        return '<div class="mb-3"><div class="d-flex justify-content-between"><strong>' + esc(info.label) +
          ' · ' + interestLevel(entry[1]) + '</strong><span>' + entry[1] + '%</span></div>' +
          progressBar(entry[1]) + '<div class="small text-muted mt-1">' + esc(info.blurb) + "</div></div>";
      }).join("");
      var axisLabels = db.personality_axes.map(function (axis) {
        var value = (p.personality || {})[axis.key];
        var option = axis.options.find(function (item) { return item[0] === value; });
        return option ? "<li>" + esc(option[1]) + "</li>" : "";
      }).join("");
      main.innerHTML = '<div class="container page"><div class="d-flex justify-content-between flex-wrap gap-2"><div><span class="badge badge-soft mb-2">1. Self-Discovery Profile</span>' +
        '<h1 class="h2">Who You Are &amp; How You Think</h1><p class="text-muted">Your interests, hobbies, preferences, and problem-solving style.</p></div>' +
        '<a class="btn btn-outline-disha btn-sm align-self-start" href="' + href("assessment?retake=1") + '">Update Profile</a></div>' +
        '<div class="row g-4"><div class="col-lg-7">' + card("Your 7 Interest Dimensions", labels) + '</div><div class="col-lg-5">' +
        card("Problem-Solving Style", '<h3 class="h5">' + esc(p.problem_style) + '</h3><p class="small text-muted">' +
          esc((db.problem_styles[p.problem_style] || {}).blurb || "") + "</p>") +
        card("Personality Preferences", axisLabels ? "<ul>" + axisLabels + "</ul>" : '<p class="small text-muted">Not set.</p>') +
        card("Hobbies & Energy Boosters", (p.hobbies || []).length ? '<div class="d-flex flex-wrap gap-2">' +
          p.hobbies.map(function (hobby) { return '<span class="badge badge-soft py-2 px-3">' + esc(hobby) + "</span>"; }).join("") +
          "</div>" : '<p class="small text-muted">No hobbies selected.</p>') + '</div></div><div class="d-flex flex-wrap gap-2 mt-4">' +
        '<a class="btn btn-disha" href="' + href("talents") + '">Next: Hidden Talent Lab</a><a class="btn btn-outline-disha" href="' +
        href("challenges") + '">Go to Skill Challenges</a><a class="btn btn-outline-disha" href="' + href("dashboard") + '">Dashboard</a></div></div>';
      return;
    }
    var questions = db.questions;
    main.innerHTML = '<div class="container page"><span class="badge badge-soft mb-2">Step 1: Discover Yourself</span>' +
      '<h1 class="h2">Discover Your Interests, Hobbies &amp; Thinking Style</h1><p class="text-muted">Answer honestly based on what feels natural. There are no right or wrong answers.</p>' +
      '<form id="assessment-form"><div class="stepper-progress"><div class="d-flex justify-content-between small text-muted mb-1"><span>' +
      questions.length + ' interest prompts</span><span id="assessment-count">0 of ' + questions.length + ' rated</span></div>' +
      '<div class="progress progress-disha"><div class="progress-bar" id="assessment-bar"></div></div></div>' +
      '<div class="row g-3 mt-1">' + questions.map(function (question, index) {
        return '<div class="col-md-6"><fieldset class="panel question" data-question="' + index + '"><legend class="q-text">' +
          (index + 1) + ". " + esc(question.text) + '</legend><div class="likert">' +
          db.likert.map(function (option) { return '<input type="radio" class="btn-check" name="answer-' + index + '" id="answer-' +
            index + "-" + option[0] + '" value="' + option[0] + '"><label class="btn btn-likert" for="answer-' +
            index + "-" + option[0] + '" aria-label="' + option[0] + ": " + esc(option[1]) + '">' + option[0] + "</label>"; }).join("") +
          "</div></fieldset></div>";
      }).join("") + '</div><section class="panel mt-4"><h2 class="h5">Hobbies, Personality &amp; Problem-Solving Style</h2>' +
      '<label class="form-label fw-semibold">What do you enjoy in your free time? (pick any)</label><div class="d-flex flex-wrap gap-2">' +
      db.hobbies.map(function (hobby, index) { return '<input type="checkbox" class="btn-check" name="hobbies" id="hobby-' +
        index + '" value="' + esc(hobby) + '"><label class="btn btn-sm btn-outline-pill" for="hobby-' + index + '">' +
        esc(hobby) + "</label>"; }).join("") + '</div><input class="form-control mt-2" name="custom_hobby" maxlength="60" placeholder="Another hobby? (optional)">' +
      '<h3 class="h6 mt-4">Your natural personality preferences</h3>' +
      db.personality_axes.map(function (axis) { return '<fieldset class="mb-3"><legend class="small fw-semibold">' +
        esc(axis.prompt) + "</legend>" + axis.options.map(function (option, index) {
          var id = "personality-" + axis.key + "-" + index;
          return '<div class="form-check option-row"><input class="form-check-input" type="radio" name="personality-' +
            esc(axis.key) + '" id="' + id + '" value="' + esc(option[0]) + '"><label class="form-check-label" for="' +
            id + '">' + esc(option[1]) + "</label></div>";
        }).join("") + "</fieldset>"; }).join("") +
      '<fieldset><legend class="small fw-semibold">When you face a tricky challenge, what is your natural first instinct?</legend>' +
      Object.keys(db.problem_styles).map(function (style, index) {
        var id = "style-" + index;
        return '<div class="form-check option-row"><input class="form-check-input" type="radio" name="problem_style" id="' +
          id + '" value="' + esc(style) + '" required><label class="form-check-label" for="' + id + '"><strong>' +
          esc(style) + '</strong> — <span class="small text-muted">' + esc(db.problem_styles[style].blurb) + "</span></label></div>";
      }).join("") + '</fieldset></section><button class="btn btn-disha btn-lg mt-3" type="submit">Reveal My Self-Discovery Profile</button></form></div>';
    var form = document.getElementById("assessment-form");
    form.addEventListener("change", function () {
      var count = questions.filter(function (_question, index) {
        return form.querySelector('input[name="answer-' + index + '"]:checked');
      }).length;
      document.getElementById("assessment-count").textContent = count + " of " + questions.length + " rated";
      document.getElementById("assessment-bar").style.width = Math.round(count / questions.length * 100) + "%";
    });
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var answers = {}, totals = {};
      questions.forEach(function (question, index) {
        var choice = form.querySelector('input[name="answer-' + index + '"]:checked');
        if (choice) {
          answers[index] = Number(choice.value);
          if (!totals[question.category]) totals[question.category] = [];
          totals[question.category].push(Number(choice.value));
        }
      });
      if (Object.keys(answers).length !== questions.length || !form.querySelector('input[name="problem_style"]:checked')) {
        flash("Rate every interest prompt and choose a problem-solving style before finishing.", "warning");
        return;
      }
      var scores = {};
      Object.keys(db.interests).forEach(function (key) {
        var list = totals[key] || [], mean = list.length ? list.reduce(function (sum, item) { return sum + item; }, 0) / list.length : 1;
        scores[key] = Math.round((mean - 1) / 4 * 100);
      });
      var hobbies = Array.prototype.slice.call(form.querySelectorAll('input[name="hobbies"]:checked')).map(function (item) { return item.value; });
      var custom = String(new FormData(form).get("custom_hobby") || "").trim();
      if (custom && custom.indexOf("<") < 0 && custom.indexOf(">") < 0 && hobbies.indexOf(custom) < 0) hobbies.push(custom);
      var personality = {};
      db.personality_axes.forEach(function (axis) {
        var selected = form.querySelector('input[name="personality-' + axis.key + '"]:checked');
        if (selected) personality[axis.key] = selected.value;
      });
      p.assessment = { answers: answers, scores: scores, completed: new Date().toISOString() };
      p.hobbies = hobbies.slice(0, 8);
      p.personality = personality;
      p.problem_style = form.querySelector('input[name="problem_style"]:checked').value;
      persist();
      flash("Your Self-Discovery profile is ready. Next, explore the Hidden Talent Lab.", "success");
      renderAssessment("");
    });
  }
  function renderTalents() {
    if (!ensureProfile()) return;
    var p = profile(), completed = p.talents || {}, talents = talentSummary(p);
    var activityMarkup = db.activities.map(function (activity, index) {
      var prev = completed[activity.key];
      var fields = "";
      if (activity.key === "pattern_spotter") {
        fields = activity.puzzles.map(function (puzzle, pIndex) {
          return '<fieldset class="mb-3"><legend class="small fw-semibold">' + (pIndex + 1) + ". " +
            esc(puzzle.prompt) + "</legend>" + puzzle.options.map(function (option, optionIndex) {
              var id = activity.key + "-" + puzzle.id + "-" + optionIndex;
              return '<div class="form-check"><input class="form-check-input" required type="radio" name="' +
                esc(puzzle.id) + '" id="' + id + '" value="' + optionIndex + '"><label class="form-check-label small" for="' +
                id + '">' + esc(option) + "</label></div>";
            }).join("") + "</fieldset>";
        }).join("");
      } else if (activity.key === "lateral_inventor") {
        fields = '<label class="form-label small fw-semibold">' + esc(activity.pair_prompt) +
          '</label><textarea class="form-control mb-3" name="ideas" rows="4" maxlength="600" required placeholder="One practical idea per line"></textarea>' +
          '<fieldset><legend class="small fw-semibold">' + esc(activity.bridge_prompt) + "</legend>" +
          activity.bridge_options.map(function (option, optionIndex) {
            var id = "bridge-" + optionIndex;
            return '<input type="radio" class="btn-check" required name="bridge" id="' + id + '" value="' + optionIndex +
              '"><label class="btn btn-sm btn-outline-pill me-2 mb-2" for="' + id + '">' + esc(option) + "</label>";
          }).join("") + "</fieldset>";
      } else {
        fields = activity.scenario ? '<pre class="context small">' + esc(activity.scenario) + "</pre>" : "";
        if (activity.clues) {
          fields += '<p class="small fw-semibold">Inspect the field clues before diagnosing:</p>' +
            activity.clues.map(function (clue, clueIndex) {
              return '<div class="mb-2"><button class="btn btn-sm btn-outline-disha reveal-clue-btn" type="button" data-target="' +
                activity.key + "-clue-" + clueIndex + '">Inspect Clue #' + (clueIndex + 1) +
                '</button><div class="clue-box small mt-1" id="' + activity.key + "-clue-" + clueIndex + '" hidden>' +
                esc(clue) + "</div></div>";
            }).join("");
        }
        ["q1", "q2"].forEach(function (q) {
          var prompt = activity[q + "_prompt"], options = activity[q + "_options"];
          fields += '<fieldset class="mb-3"><legend class="small fw-semibold">' + esc(prompt) + "</legend>" +
            options.map(function (option, optionIndex) {
              var id = activity.key + "-" + q + "-" + optionIndex;
              return '<div class="form-check"><input class="form-check-input" type="radio" required name="' + q +
                '" id="' + id + '" value="' + optionIndex + '"><label class="form-check-label small" for="' + id +
                '">' + esc(option) + "</label></div>";
            }).join("") + "</fieldset>";
        });
      }
      return '<div class="col-lg-6"><article class="panel talent-card h-100 ' + (prev ? "done" : "") +
        '"><div class="d-flex justify-content-between align-items-start gap-2 mb-2"><div><span class="badge badge-soft">' +
        esc(activity.duration) + "</span><h2 class=\"h5 mt-2\">" + (index + 1) + ". " + esc(activity.title) +
        '</h2></div><span class="badge badge-talent">' + esc(activity.badge_pair[0]) + " &amp; " +
        esc(activity.badge_pair[1]) + "</span></div><p class=\"small text-muted\">" + esc(activity.intro) +
        '</p><form class="talent-activity-form" data-activity="' + esc(activity.key) + '">' + fields +
        '<button type="submit" class="btn btn-sm btn-disha">' + (prev ? "Re-run Activity" : "Discover Talent Signal") +
        '</button></form><div class="alert alert-success mt-3" id="result-' + esc(activity.key) + '"' +
        (prev ? "" : " hidden") + '><strong>Talent Signal: ' + (prev ? prev.score : 0) + '%</strong>' +
        (prev ? '<p class="small mb-1">' + esc(prev.evidence) + '</p><div>' + prev.tags.map(function (tag) {
          return '<span class="badge badge-talent me-1">' + esc(tag) + "</span>";
        }).join("") + "</div>" : "") + "</div></article></div>";
    }).join("");
    main.innerHTML = '<div class="container page"><div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-3"><div>' +
      '<span class="badge badge-talent mb-2"><i class="bi bi-stars me-1"></i>2. Hidden Talent Identification</span>' +
      '<h1 class="h2">Hidden Talent Lab</h1><p class="text-muted">Interactive mini-activities uncover natural gifts you might overlook.</p></div>' +
      '<span class="badge badge-soft fs-6 py-2 px-3">' + Object.keys(completed).length + " of " + db.activities.length +
      " labs completed</span></div>" + (talents.length ? '<section class="panel-accent mb-4"><h2 class="h5">Your Discovered Hidden Talents</h2><div class="row g-3">' +
        talents.map(function (talent) { return '<div class="col-md-6 col-lg-4"><div class="panel h-100"><span class="badge badge-talent">' +
          esc(talent.name) + '</span><span class="float-end small text-success fw-bold">' + talent.confidence +
          '% signal</span><p class="small fw-semibold mt-2 mb-1">' + esc(talent.meta.headline || "") +
          '</p><p class="small text-muted mb-0">' + esc(talent.evidence) + "</p></div></div>"; }).join("") +
        "</div></section>" : "") + '<div class="row g-4">' + activityMarkup + '</div><div class="d-flex flex-wrap gap-2 mt-4">' +
      '<a class="btn btn-disha" href="' + href("challenges") + '">Next: Prove Your 10 Skills</a><a class="btn btn-outline-disha" href="' +
      href("careers") + '">Explore Matched Careers</a><a class="btn btn-outline-disha" href="' + href("dashboard") + '">Dashboard</a></div></div>';
    main.querySelectorAll(".reveal-clue-btn").forEach(function (button) {
      button.addEventListener("click", function () {
        var clue = document.getElementById(button.dataset.target);
        if (clue) clue.hidden = false;
        button.disabled = true;
        button.textContent = "Clue inspected";
      });
    });
    main.querySelectorAll(".talent-activity-form").forEach(function (form) {
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        if (!form.reportValidity()) return;
        var activity = db.activities.find(function (item) { return item.key === form.dataset.activity; });
        var result = evaluateActivity(activity, new FormData(form));
        p.talents = p.talents || {};
        p.talents[activity.key] = result;
        persist();
        flash("Activity complete: " + activity.title + " (" + result.score + "%).", "success");
        renderTalents();
      });
    });
  }
  function renderChallenges() {
    if (!ensureProfile()) return;
    var p = profile(), prev = p.challenge_results || {};
    var answered = db.challenges.length && Object.keys(prev).length === db.challenges.length;
    if (answered && routeQuery().indexOf("retake=1") < 0) {
      var scores = summarizeSkills(p);
      var items = Object.keys(db.skills).filter(function (key) { return scores[key] != null; })
        .map(function (key) { return '<div class="mb-2"><div class="d-flex justify-content-between small"><strong>' +
          esc(db.skills[key].label) + " · " + skillLevel(scores[key]) + "</strong><span>" + scores[key] +
          "%</span></div>" + progressBar(scores[key]) + "</div>"; }).join("");
      var details = db.challenges.map(function (challenge, index) {
        var result = prev[challenge.id], answer = result.answer;
        var your = challenge.type === "mcq" ? (challenge.options[Number(answer)] || "(no answer)") : String(answer || "(blank)");
        return '<div class="col-md-6"><div class="panel h-100"><div class="d-flex justify-content-between"><span class="badge badge-soft">' +
          esc(db.skills[challenge.skill].label) + '</span><span class="badge ' + (result.correct ? "bg-success" : "bg-secondary") +
          '">' + Math.round(result.score * 100) + '%</span></div><h3 class="h6 mt-2">' + (index + 1) + ". " +
          esc(challenge.title) + '</h3><p class="small">' + esc(challenge.prompt) + '</p><p class="small"><strong>Your answer:</strong> ' +
          esc(your) + '</p><p class="small text-muted mb-0">' + esc(result.feedback) + "</p></div></div>";
      }).join("");
      var overall = Math.round(db.challenges.reduce(function (sum, challenge) { return sum + prev[challenge.id].score * 100; }, 0) / db.challenges.length);
      main.innerHTML = '<div class="container page"><div class="d-flex justify-content-between flex-wrap gap-2 mb-3"><div><span class="badge badge-soft mb-2">3. 10-Skill Practical Evaluation</span>' +
        '<h1 class="h2">What You Proved You Can Do</h1><p class="text-muted">Your practical strengths and areas to sharpen.</p></div>' +
        '<div class="panel py-2 px-3 text-center"><div class="small text-muted">Practical Score</div><div class="h4">' +
        overall + '%</div></div></div><div class="row g-4"><div class="col-lg-6">' + card("Detailed Skill Breakdown", items) +
        '</div><div class="col-lg-6">' + card("Practical Guidance", '<p class="small text-muted">Scores are based on transparent rules and are intended as reflection prompts, not formal evaluations.</p>') +
        '</div></div><h2 class="h4 mt-5">Challenge-by-Challenge Review</h2><div class="row g-3">' + details +
        '</div><div class="d-flex flex-wrap gap-2 mt-4"><a class="btn btn-disha" href="' + href("careers") +
        '">See Personalized Career Matches</a><a class="btn btn-outline-disha" href="' + href("my-roadmap") +
        '">View My Personal Roadmap</a><a class="btn btn-link" href="' + href("challenges?retake=1") +
        '">Retake Practical Challenges</a></div></div>';
      return;
    }
    main.innerHTML = '<div class="container page"><span class="badge badge-soft mb-2">Prove Your Potential</span>' +
      '<h1 class="h2">Practical Skill Challenges (All 10 Core Skills)</h1><p class="text-muted">' +
      db.challenges.length + ' hands-on tasks across Creativity, Logic, Communication, Leadership, Problem-solving, Technical, Analytical, Business, Artistic, and Practical skills.</p>' +
      '<form id="challenge-form"><div class="row g-3">' + db.challenges.map(function (challenge, index) {
        var control;
        if (challenge.type === "mcq") {
          control = challenge.options.map(function (option, optionIndex) {
            var id = "challenge-" + challenge.id + "-" + optionIndex;
            return '<div class="form-check option-row"><input class="form-check-input" required type="radio" name="challenge-' +
              challenge.id + '" id="' + id + '" value="' + optionIndex + '"><label class="form-check-label" for="' + id +
              '">' + esc(option) + "</label></div>";
          }).join("");
        } else if (challenge.type === "numeric") {
          control = '<input class="form-control" type="number" step="any" name="challenge-' + challenge.id +
            '" required placeholder="Enter your calculated number">';
        } else {
          control = '<textarea class="form-control" name="challenge-' + challenge.id + '" rows="' +
            (challenge.type === "written" ? 4 : 5) + '" maxlength="1000" ' + (challenge.type === "written" ? "" : "") +
            ' placeholder="' + (challenge.type === "written" ? "Write your practical response clearly…" : "Write one distinct idea per line…") + '"></textarea>';
        }
        return '<div class="col-lg-6"><section class="panel h-100"><span class="badge badge-soft">' +
          esc(db.skills[challenge.skill].label) + '</span><h2 class="h5 mt-2">' + (index + 1) + ". " +
          esc(challenge.title) + "</h2>" + (challenge.context ? '<pre class="context small">' + esc(challenge.context) + "</pre>" : "") +
          '<fieldset><legend class="q-text">' + esc(challenge.prompt) + "</legend>" + control + "</fieldset></section></div>";
      }).join("") + '</div><button class="btn btn-disha btn-lg mt-4" type="submit">Evaluate My Skills</button></form></div>';
    document.getElementById("challenge-form").addEventListener("submit", function (event) {
      event.preventDefault();
      var form = event.currentTarget;
      if (!form.reportValidity()) return;
      var fd = new FormData(form), results = {};
      db.challenges.forEach(function (challenge) {
        var answer = fd.get("challenge-" + challenge.id);
        var result = scoreChallenge(challenge, answer);
        results[challenge.id] = { answer: answer == null ? "" : String(answer), score: result.score,
          correct: result.correct, feedback: result.feedback };
      });
      p.challenge_results = results;
      p.skills = summarizeSkills(p);
      persist();
      flash("Practical skill evaluation complete. Review your strengths and growth areas below.", "success");
      renderChallenges();
    });
  }
  function renderCareers(query) {
    var p = profile(), matches = p ? careerMatches(p) : [];
    var params = new URLSearchParams(query), search = (params.get("q") || "").trim().toLowerCase();
    var category = params.get("category") || "";
    var saved = p ? p.saved_keys || [] : [];
    var catalogue = db.careers.filter(function (career) {
      if (category && career.category !== category) return false;
      if (!search) return true;
      return (career.name + " " + career.category + " " + career.summary + " " +
        (career.job_opportunities || []).join(" ")).toLowerCase().indexOf(search) >= 0;
    });
    var matchCards = matches.map(function (item) {
      return careerCard(item, saved.indexOf(item.career.key) >= 0, false);
    }).join("");
    var browseCards = catalogue.map(function (career) {
      return careerCard({ career: career, score: null, reasons: [], growth: [], unexpected: false },
        saved.indexOf(career.key) >= 0, true);
    }).join("");
    main.innerHTML = '<div class="container page"><span class="badge badge-soft mb-2">4. Personalized Matching &amp; Real-World Explorer</span>' +
      '<h1 class="h2">Real-World Career Opportunities</h1><p class="text-muted">Explore ' + db.careers.length +
      ' careers across ' + db.categories.length + ' domains—what people do, how to enter, and where opportunities lead.</p>' +
      (p && matches.length ? '<h2 class="h4 mt-4 mb-3">Personalized Matches for You</h2><div class="row g-3">' +
        matchCards + "</div>" : p ? alertBox("Complete Self-Discovery, Talent Lab, or Skill Challenges to unlock personalized matches.", "info") :
        alertBox("Create a browser-local profile and complete an activity to unlock personalized career matching.", "info")) +
      '<div class="d-flex flex-wrap justify-content-between align-items-end gap-3 mt-5 mb-3" id="browse"><div><h2 class="h4 mb-0">Browse All Career Worlds (' +
      catalogue.length + ')</h2><p class="small text-muted mb-0">Search by career, domain, or opportunity.</p></div>' +
      '<form id="career-search" class="d-flex gap-2"><input class="form-control form-control-sm" type="search" name="q" value="' +
      esc(params.get("q") || "") + '" placeholder="Search AI, drone, sports, design…"><button class="btn btn-sm btn-disha" type="submit">Search</button></form></div>' +
      '<div class="d-flex flex-wrap gap-2 mb-4"><a class="btn btn-sm ' + (!category ? "btn-disha" : "btn-outline-disha") +
      '" href="' + href("careers" + (search ? "?q=" + encodeURIComponent(search) : "")) + '">All Domains</a>' +
      db.categories.map(function (item) {
        var q = new URLSearchParams();
        if (item) q.set("category", item);
        if (search) q.set("q", search);
        return '<a class="btn btn-sm ' + (category === item ? "btn-disha" : "btn-outline-disha") +
          '" href="' + href("careers?" + q.toString()) + '">' + esc(item) + "</a>";
      }).join("") + '</div><div class="row g-3">' + (browseCards || '<div class="col-12"><div class="panel text-center">No careers matched your search. <a href="' +
        href("careers") + '">Reset filters</a>.</div></div>') + "</div></div>";
    document.getElementById("career-search").addEventListener("submit", function (event) {
      event.preventDefault();
      var value = new FormData(event.currentTarget).get("q") || "";
      var next = new URLSearchParams();
      if (category) next.set("category", category);
      if (value) next.set("q", value);
      navigate("careers" + (next.toString() ? "?" + next.toString() : ""));
    });
  }
  function renderCareer(key) {
    var career = db.careers.find(function (item) { return item.key === key; });
    if (!career) {
      main.innerHTML = '<div class="container page">' + alertBox("That career could not be found.", "warning") +
        '<a class="btn btn-disha" href="' + href("careers") + '">Back to Career Explorer</a></div>';
      return;
    }
    var p = profile(), matches = p ? careerMatches(p) : [];
    var match = matches.find(function (item) { return item.career.key === key; });
    var saved = p && (p.saved_keys || []).indexOf(key) >= 0;
    var talents = talentSummary(p), careerTalent = talents.filter(function (talent) {
      return (career.talents || []).indexOf(talent.name) >= 0;
    });
    var skillScores = summarizeSkills(p);
    var steps = careerSteps(career, p);
    var done = p ? doneFor(p, "career", key) : [];
    function section(title, icon, content) {
      return '<section class="panel mb-4"><h2 class="h5"><i class="bi ' + icon +
        ' me-2 text-primary"></i>' + esc(title) + "</h2>" + content + "</section>";
    }
    function sectionList(title, icon, items, ordered) {
      return section(title, icon, list(items, "mb-0"), ordered);
    }
    main.innerHTML = '<div class="container page"><a href="' + href("careers") +
      '" class="small text-decoration-none">← Back to Career Explorer</a><section class="panel-accent mt-2 mb-4"><div class="d-flex flex-wrap justify-content-between align-items-start gap-3">' +
      '<div class="d-flex gap-3"><div class="p-3 rounded-3 bg-white border"><i class="bi ' + esc(career.icon) +
      ' fs-2 text-primary"></i></div><div><span class="badge badge-soft mb-1">' + esc(career.category) +
      '</span><h1 class="h2 mb-1">' + esc(career.name) + '</h1><p class="text-muted mb-1">' + esc(career.tagline) +
      '</p><p class="small mb-0">' + esc(career.summary) + '</p></div></div><div class="d-flex flex-wrap align-items-center gap-2">' +
      (match ? '<span class="badge badge-tier tier-' + (match.score >= 72 ? "a" : match.score >= 56 ? "b" : "c") +
        ' fs-6 py-2 px-3">' + esc(match.tier) + " · " + match.score + "%</span>" : "") +
      (p ? '<button type="button" class="btn btn-sm ' + (saved ? "btn-disha" : "btn-outline-disha") +
        ' save-career-btn" data-key="' + esc(key) + '"><i class="bi ' + (saved ? "bi-bookmark-fill" : "bi-bookmark") +
        ' me-1"></i><span class="save-label">' + (saved ? "Saved" : "Save opportunity") +
        "</span></button>" : '<a class="btn btn-sm btn-outline-disha" href="' + href("register") + '">Create profile to save</a>') +
      '</div></div>' + (match || careerTalent.length ? '<div class="mt-3 pt-3 border-top">' +
        (match ? '<p class="small fw-semibold mb-1">Why this fits you:</p>' + list(match.reasons, "small mb-0") : "") +
        (careerTalent.length ? '<div class="mt-2"><span class="small fw-semibold me-2">Matching hidden talents:</span>' +
          careerTalent.map(function (talent) { return '<span class="badge badge-talent me-1">' + esc(talent.name) + "</span>"; }).join("") +
          "</div>" : "") + "</div>" : "") + '</section><div class="row g-4"><div class="col-lg-7">' +
      sectionList("1. What a " + career.name + " Actually Does", "bi-person-workspace", career.what_they_do) +
      '<div class="row g-4 mb-4"><div class="col-md-6">' +
      sectionList("2. Required Abilities", "bi-stars", career.required_abilities) + '</div><div class="col-md-6">' +
      sectionList("3. Skills to Learn", "bi-layers", career.skills_to_learn) + "</div></div>" +
      section("4. How to Enter the Field", "bi-door-open", list(career.how_to_enter, "mb-0 ps-3")) +
      '<div class="row g-4 mb-4"><div class="col-md-6">' + sectionList("5. Learning Resources", "bi-book", career.learning_resources) +
      '</div><div class="col-md-6">' + sectionList("6. Certifications", "bi-patch-check", career.certifications) +
      "</div></div><div class=\"row g-4\"><div class=\"col-md-6\">" +
      sectionList("7. Internships & Exposure", "bi-briefcase", career.internships) + '</div><div class="col-md-6">' +
      sectionList("8. Job Opportunities", "bi-building", career.job_opportunities) + '</div><div class="col-md-6">' +
      sectionList("9. Entrepreneurship Possibilities", "bi-rocket-takeoff", career.entrepreneurship) +
      '</div><div class="col-md-6">' + section("10. Future Growth Opportunities", "bi-graph-up-arrow", '<p class="small mb-0">' +
        esc(career.future_growth) + "</p>") + '</div></div></div><aside class="col-lg-5">' +
      '<section class="panel sticky-lg-top roadmap-checklist" style="top:90px"><div class="d-flex justify-content-between align-items-center mb-2"><h2 class="h5 mb-0">Actionable Career Roadmap</h2>' +
      '<span class="small text-muted progress-text">' + done.length + " of " + steps.length + " done (" +
      (steps.length ? Math.round(done.length / steps.length * 100) : 0) + '%)</span></div><div class="progress progress-disha mb-3"><div class="progress-bar" style="width:' +
      (steps.length ? Math.round(done.length / steps.length * 100) : 0) + '%"></div></div>' +
      (p ? checklist(steps, done, "career") : alertBox("Create a local profile to track roadmap progress.", "info")) +
      '<hr><h3 class="h6">Starter Mini-Projects</h3>' + list(career.projects, "small") +
      '<a class="btn btn-sm btn-outline-disha w-100" href="' + href("assistant") + '"><i class="bi bi-chat-dots me-1"></i>Ask the Career Assistant about ' +
      esc(career.name) + "</a></section></aside></div></div>";
    main.querySelectorAll(".step-check").forEach(function (box) {
      box.dataset.key = key;
      box.addEventListener("change", function () { if (p) setDone(box, p); });
    });
  }
  function renderDashboard() {
    if (!ensureProfile()) return;
    var p = profile(), matches = careerMatches(p), scores = summarizeSkills(p);
    var talents = talentSummary(p), interests = interestScores(p), doneTalents = Object.keys(p.talents || {}).length;
    var steps = personalSteps(p, matches), personalDone = p.personal_done || [];
    var saved = (p.saved_keys || []).map(function (key) { return db.careers.find(function (career) { return career.key === key; }); })
      .filter(Boolean);
    var stages = [
      ["Discover Yourself", "Interests, hobbies & style", !!interests, "assessment", "Start discovery"],
      ["Hidden Talent Lab", doneTalents + "/" + db.activities.length + " interactive labs", doneTalents > 0, "talents", "Uncover talents"],
      ["Prove Your Skills", Object.keys(scores).length + "/" + Object.keys(db.skills).length + " core skills", Object.keys(scores).length > 0, "challenges", "Take challenges"],
      ["Personal Roadmap", "Action steps & opportunities", personalDone.length > 0, "my-roadmap", "Open roadmap"]
    ];
    var journeys = stages.map(function (stage) {
      return '<div class="col-sm-6 col-xl-3"><div class="panel journey ' + (stage[2] ? "is-done" : "") +
        '"><i class="bi ' + (stage[2] ? "bi-check-circle-fill" : "bi-circle") +
        ' fs-4 bi-status"></i><div class="flex-grow-1"><strong class="d-block">' + esc(stage[0]) +
        '</strong><div class="small text-muted">' + esc(stage[1]) + '</div></div><a class="btn btn-sm ' +
        (stage[2] ? "btn-outline-disha" : "btn-disha") + '" href="' + href(stage[3]) + '">' +
        (stage[2] ? "Open" : esc(stage[4])) + "</a></div></div>";
    }).join("");
    var talentCards = talents.length ? talents.slice(0, 4).map(function (talent) {
      return '<div class="bg-white border rounded-3 p-2 mb-2"><span class="badge badge-talent">' +
        esc(talent.name) + '</span><span class="float-end small fw-bold text-success">' + talent.confidence +
        '%</span><div class="small text-muted mt-1">' + esc(talent.evidence) + "</div></div>";
    }).join("") : '<p class="small text-muted">Play the interactive mini-labs to uncover natural strengths.</p><a class="btn btn-sm btn-disha" href="' +
      href("talents") + '">Open Hidden Talent Lab</a>';
    var interestTop = interests ? topInterests(interests, 3).map(function (entry) {
      return '<div class="mb-2"><div class="d-flex justify-content-between small"><strong>' +
        esc(db.interests[entry[0]].label) + '</strong><span>' + entry[1] + '%</span></div>' + progressBar(entry[1]) + "</div>";
    }).join("") : '<p class="small text-muted">Complete Discover Yourself to see your interest profile.</p>';
    var skills = skillMarkup(scores);
    var domains = {};
    matches.forEach(function (item) { domains[item.career.category] = Math.max(domains[item.career.category] || 0, item.score); });
    var careerDomains = Object.keys(domains).sort(function (a, b) { return domains[b] - domains[a]; }).slice(0, 6)
      .map(function (domain) { return '<div class="mb-2"><div class="d-flex justify-content-between small"><strong>' +
        esc(domain) + '</strong><span>' + domains[domain] + '%</span></div>' + progressBar(domains[domain]) + "</div>"; }).join("");
    var strengths = Object.keys(scores).filter(function (key) { return scores[key] >= 70; })
      .sort(function (a, b) { return scores[b] - scores[a]; }).slice(0, 3);
    var improvements = skillAdvice(p).filter(function (item) { return item.score < 65; }).slice(0, 3);
    var shareActive = !!p.share_code && p.share_expires > Date.now();
    var shareContent = shareActive
      ? '<div class="d-flex flex-wrap gap-2 align-items-center"><code class="share-code" id="share-code">' + esc(p.share_code) +
        '</code><button class="btn btn-sm btn-outline-disha" id="copy-share">Copy code</button><span class="small text-muted">Expires ' +
        new Date(p.share_expires).toLocaleDateString() + ' · Only profiles on this browser can view this code.</span></div><button class="btn btn-sm btn-outline-danger mt-2" id="disable-share">Turn sharing off</button>'
      : '<p class="small text-muted">Create a temporary code for a privacy-safe summary. Codes work only for profiles stored in this same browser.</p><button class="btn btn-sm btn-disha" id="enable-share">Create Share Code</button>';
    main.innerHTML = '<div class="container page"><div class="d-flex flex-wrap justify-content-between align-items-end gap-3 mb-3"><div><span class="badge badge-soft mb-1">Student Discovery Dashboard</span>' +
      '<h1 class="h2 mb-1">Hello, ' + esc(p.full_name.split(/\s+/)[0]) + '</h1><p class="text-muted mb-0">Track what you have discovered, proved, and saved.</p></div>' +
      '<div class="d-flex flex-wrap gap-2"><a class="btn btn-sm btn-disha" href="' + href("assistant") + '"><i class="bi bi-stars me-1"></i>Career Assistant</a>' +
      '<a class="btn btn-sm btn-outline-disha" href="' + href("my-roadmap") + '"><i class="bi bi-map me-1"></i>My Roadmap</a></div></div>' +
      '<div class="row g-3">' + journeys + '</div><div class="row g-4 mt-1"><div class="col-lg-4">' +
      card("Self-Discovery Snapshot", '<dl class="profile-list mb-2"><dt>Name & Stage</dt><dd>' + esc(p.full_name) + " · " + esc(p.class_completed) +
        '</dd><dt>Location</dt><dd>' + esc(p.location) + '</dd><dt>Problem-Solving Style</dt><dd>' +
        esc(p.problem_style || "Complete Discover Yourself") + '</dd><dt>Curiosity Areas</dt><dd>' + esc((p.subjects || []).join(", ")) +
        '</dd><dt>Hobbies</dt><dd>' + esc((p.hobbies || []).join(", ") || "Not set") + '</dd></dl><a class="small" href="' +
        href("assessment") + '">View full profile →</a>') +
      '<section class="panel-accent mt-4"><div class="d-flex justify-content-between align-items-center mb-2"><h2 class="h5 mb-0">Discovered Hidden Talents</h2><a href="' +
        href("talents") + '" class="small">Talent Lab</a></div>' + talentCards + "</section>" +
      card("Strengths & Growth Areas", (strengths.length ? '<p class="small fw-semibold text-success mb-1">Proved strengths</p><ul class="small">' +
        strengths.map(function (key) { return "<li>" + esc(db.skills[key].label) + " (" + scores[key] + "%)</li>"; }).join("") + "</ul>" : "") +
        (improvements.length ? '<p class="small fw-semibold text-primary mb-1">Focus areas to develop</p><ul class="small mb-0">' +
          improvements.map(function (item) { return "<li><strong>" + esc(item.label) + ":</strong> " + esc(item.tip) + "</li>"; }).join("") +
          "</ul>" : '<p class="small text-muted mb-0">Complete a practical challenge to see skill growth suggestions.</p>')) +
      '</div><div class="col-lg-8"><div class="row g-4"><div class="col-md-6">' + card("Interest Assessment Results", interestTop) +
      '</div><div class="col-md-6">' + card("Practical Challenge Scores (10 Skills)", skills) + '</div><div class="col-12">' +
      card("Top Matching Career Worlds", careerDomains || '<p class="small text-muted">Complete an activity to see matched career worlds.</p>') +
      '</div></div><section class="panel mt-4"><div class="d-flex justify-content-between align-items-center mb-2"><h2 class="h5 mb-0">Personalized Career Matches</h2><a href="' +
      href("careers") + '" class="small">Explore all careers →</a></div>' + recommendationSummary(matches) + "</section>" +
      '<div class="row g-4 mt-0"><div class="col-md-6">' + card("Saved Opportunities", saved.length
        ? saved.map(function (career) { return '<div class="py-2 border-bottom"><a class="text-decoration-none text-navy small fw-semibold" href="' +
          href("career/" + encodeURIComponent(career.key)) + '">' + esc(career.name) + "</a></div>"; }).join("")
        : '<p class="small text-muted">Bookmark careers in the Career Explorer to build a shortlist.</p>') +
      '</div><div class="col-md-6">' + card("Learning & Roadmap Progress", (function () {
        var careerProgress = Object.keys(p.roadmap_done || {}).map(function (key) {
          var career = db.careers.find(function (item) { return item.key === key; });
          if (!career) return "";
          var total = careerSteps(career, p).length, finished = (p.roadmap_done[key] || []).length;
          return '<div class="mb-3"><div class="d-flex justify-content-between small"><a href="' +
            href("career/" + encodeURIComponent(key)) + '">' + esc(career.name) + "</a><span>" +
            finished + "/" + total + "</span></div>" + progressBar(total ? Math.round(finished / total * 100) : 0) + "</div>";
        }).join("");
        return careerProgress + '<div class="small text-muted">' + personalDone.length + " of " + steps.length +
          " personal roadmap steps complete.</div>";
      })()) + '</div></div><section class="panel mt-4" id="share"><h2 class="h5">Share with a Parent or Mentor</h2>' +
      '<p class="small text-muted">Share only a short-lived, privacy-safe summary. The code works within this browser; GitHub Pages cannot send profile data across devices.</p>' +
      shareContent + "</section></div></div></div></div>";
    var enable = document.getElementById("enable-share");
    if (enable) enable.addEventListener("click", function () {
      p.share_code = Array.from({ length: 8 }, function () { return alphabet[Math.floor(Math.random() * alphabet.length)]; }).join("");
      p.share_expires = Date.now() + 7 * 24 * 60 * 60 * 1000;
      persist();
      renderDashboard();
    });
    var disable = document.getElementById("disable-share");
    if (disable) disable.addEventListener("click", function () {
      p.share_code = "";
      p.share_expires = 0;
      persist();
      renderDashboard();
    });
    var copy = document.getElementById("copy-share");
    if (copy) copy.addEventListener("click", function () {
      var code = p.share_code;
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(code).then(function () { flash("Share code copied.", "success"); })
          .catch(function () { window.prompt("Copy this share code:", code); });
      } else window.prompt("Copy this share code:", code);
    });
  }
  function renderPersonalRoadmap() {
    if (!ensureProfile()) return;
    var p = profile(), matches = careerMatches(p), steps = personalSteps(p, matches), done = p.personal_done || [];
    main.innerHTML = '<div class="container page"><span class="badge badge-soft mb-2">Personal Development Roadmap</span>' +
      '<h1 class="h2">Your Personalized Ability &amp; Opportunity Roadmap</h1><p class="text-muted">Generated from your self-discovery, hidden talents, practical skills, and career matches. Check off steps to track your progress.</p>' +
      '<div class="row g-4 mt-1"><div class="col-lg-8"><section class="panel roadmap-checklist"><div class="d-flex justify-content-between align-items-center mb-2"><h2 class="h5 mb-0">Action Checklist</h2>' +
      '<span class="small text-muted progress-text">' + done.length + " of " + steps.length + " done (" +
      Math.round(done.length / steps.length * 100) + '%)</span></div><div class="progress progress-disha mb-3"><div class="progress-bar" style="width:' +
      Math.round(done.length / steps.length * 100) + '%"></div></div>' + checklist(steps, done, "personal") +
      '</section></div><div class="col-lg-4"><div class="panel-accent mb-4"><h2 class="h5">Built Around Your Profile</h2>' +
      '<p class="small"><strong>Thinking style:</strong> ' + esc(p.problem_style || "Exploring") + '</p><p class="small"><strong>Hidden talents:</strong> ' +
      esc(talentSummary(p).map(function (t) { return t.name; }).join(", ") || "Explore the Talent Lab") + '</p><p class="small mb-0"><strong>Target explorations:</strong> ' +
      esc(matches.slice(0, 3).map(function (item) { return item.career.name; }).join(", ") || "Complete an activity to unlock matches") +
      '</p></div>' + card("Career-Specific Roadmaps", matches.length ? '<div class="list-group list-group-flush">' +
        matches.slice(0, 4).map(function (item) { return '<a class="list-group-item list-group-item-action px-0 d-flex justify-content-between" href="' +
          href("career/" + encodeURIComponent(item.career.key)) + '">' + esc(item.career.name) + '<span class="badge badge-soft">' +
          item.score + "%</span></a>"; }).join("") + "</div>" : '<p class="small text-muted">Complete an activity to unlock career roadmaps.</p>') +
      "</div></div></div>";
    main.querySelectorAll(".step-check").forEach(function (box) {
      box.addEventListener("change", function () { setDone(box, p); });
    });
  }
  function assistantReply(message, language, p) {
    var matches = careerMatches(p), scores = summarizeSkills(p), talents = talentSummary(p);
    var chosen = language === "auto"
      ? (/[ఀ-౿]/.test(message) ? "te" : (p.preferred_language || "en"))
      : language;
    var text = message.toLowerCase();
    if (chosen === "te") {
      if (!interestScores(p) && !Object.keys(scores).length && !talents.length) {
        return "మీ ప్రొఫైల్‌లో ఇంకా ఫలితాలు లేవు. ముందుగా Discover Yourself, Talent Lab లేదా Skill Challenges పూర్తి చేయండి. మీ అభిరుచులు, బలాల ఆధారంగా నేను కెరీర్ మార్గాలను సూచిస్తాను.";
      }
      if (/career|కెరీర్|ఉద్యోగ|భవిష్య/.test(text)) {
        return matches.length
          ? "మీ ప్రొఫైల్ ఆధారంగా పరిశీలించదగిన కెరీర్లు: " + matches.slice(0, 3).map(function (item) { return item.career.name + " (" + item.score + "%)"; }).join(", ") +
            ". ప్రతి కెరీర్ పేజీలో ప్రవేశ మార్గాలు, నేర్చుకునే వనరులు, ప్రాజెక్టులు ఉన్నాయి. ఇవి సూచనలు మాత్రమే—మీ ఆసక్తులతో పోల్చి చూడండి."
          : "కెరీర్ సరిపోలికల కోసం Discover Yourself లేదా Skill Challenges పూర్తి చేయండి.";
      }
      if (/skill|స్కిల్|నైపుణ్య|improv/.test(text)) {
        var lowestTe = skillAdvice(p).slice(0, 2);
        return lowestTe.length ? "అభివృద్ధి చేయదగిన నైపుణ్యాలు: " + lowestTe.map(function (item) {
          return item.label + " (" + item.score + "%): " + item.tip;
        }).join(" ") : "మీ నైపుణ్యాలపై సూచనల కోసం Prove Your Skills ఛాలెంజ్‌లు పూర్తి చేయండి.";
      }
      return talents.length
        ? "మీ దాగి ఉన్న ప్రతిభ సంకేతాలు: " + talents.slice(0, 3).map(function (item) { return item.name; }).join(", ") +
          ". మీ బలాలు " + (topInterests(interestScores(p), 2).map(function (item) { return db.interests[item[0]].label; }).join(" మరియు ") || "మీ ప్రొఫైల్") +
          " వైపు కనిపిస్తున్నాయి. కొత్త అవకాశాలను పరీక్షిస్తూ ఉండండి."
        : "మీ బలాలను కనుగొనడానికి Hidden Talent Lab పూర్తి చేయండి. మీ ప్రొఫైల్ ఆధారంగా కెరీర్ ఎంపికలను కూడా పోల్చగలను.";
    }
    if (!interestScores(p) && !Object.keys(scores).length && !talents.length) {
      return "I don't have assessment results from you yet. Complete Discover Yourself, the Talent Lab, or Skill Challenges first. Then I can connect your interests and evidence to career ideas.";
    }
    if (/career|job|opportun|future|match|compare/.test(text)) {
      if (matches.length) {
        var named = db.careers.find(function (career) { return text.indexOf(career.name.toLowerCase()) >= 0; });
        var selected = named ? matches.find(function (item) { return item.career.key === named.key; }) : null;
        var chosenMatch = selected || matches[0];
        return "Based on your profile, start by exploring " + chosenMatch.career.name + " (" + chosenMatch.score +
          "% match). " + chosenMatch.reasons[0] + " Compare it with " +
          matches.slice(1, 3).map(function (item) { return item.career.name; }).join(" and ") +
          ". Open a career card for entry steps, learning resources, internships, and projects. A match is a starting point for exploration, not a decision.";
      }
      return "Complete an assessment or practical challenge so I can match careers to your profile.";
    }
    if (/skill|improv|weak|practice/.test(text)) {
      var lowest = skillAdvice(p).slice(0, 3);
      return lowest.length ? "Useful skills to practice next: " + lowest.map(function (item) {
        return item.label + " (" + item.score + "%): " + item.tip;
      }).join(" ") : "Take Prove Your Skills to get practical skill scores and specific practice suggestions.";
    }
    if (/talent|strength|good at|ability/.test(text)) {
      var top = topInterests(interestScores(p), 2).map(function (item) {
        return db.interests[item[0]].label + " (" + item[1] + "%)";
      });
      var skillTop = Object.keys(scores).sort(function (a, b) { return scores[b] - scores[a]; }).slice(0, 2)
        .map(function (key) { return db.skills[key].label + " (" + scores[key] + "%)"; });
      return "Your current evidence points to " + (top.concat(skillTop).join(", ") || "the abilities you are exploring") +
        (talents.length ? ". Talent Lab signals: " + talents.slice(0, 3).map(function (item) { return item.name; }).join(", ") : "") +
        ". These are clues to test through projects and conversations, not fixed labels.";
    }
    if (/intern|certif|learn|resource|study/.test(text)) {
      var focus = matches[0] && matches[0].career;
      return focus ? "For " + focus.name + ", begin with " + focus.learning_resources[0] +
        ". Explore this entry step: " + focus.how_to_enter[0] + " The career page lists more learning resources, certifications, projects, and exposure options." :
        "Browse the career catalogue for learning resources and entry steps, or complete an activity to get personalized suggestions.";
    }
    return "I can help explain your assessment patterns, suggest practical skill exercises, compare matched careers, and find entry or learning steps. Because this site is fully static, I use a local rule-based guide—not a cloud AI service—and your chat stays in this browser.";
  }
  function formatAssistantText(text) {
    return esc(text).replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/_([^_]+)_/g, "<em>$1</em>");
  }
  function renderAssistant() {
    if (!ensureProfile()) return;
    var p = profile(), messages = p.chat || [], matches = careerMatches(p);
    if (!messages.length) messages.push({ role: "assistant", content: "Hello! I can help explore your profile, careers, and next steps. Your chat stays in this browser." });
    var quick = [
      ["en", "What are my strongest abilities and hidden talents?", "What are my strongest abilities & hidden talents?"],
      ["en", "Which careers match me and why?", "Which careers match me and why?"],
      ["en", "How can I improve my lowest skills and what is my next step?", "How can I improve my skills?"],
      ["en", "Show me emerging careers I might not know about", "Show emerging careers I didn't know existed"],
      ["te", "నా బలాలు మరియు దాగి ఉన్న ప్రతిభ ఏమిటి?", "నా బలాలు మరియు దాగి ఉన్న ప్రతిభ ఏమిటి?"],
      ["te", "నాకు ఏ కెరీర్‌లు సరిపోతాయి మరియు ఎందుకు?", "నాకు ఏ కెరీర్‌లు సరిపోతాయి?"],
      ["te", "నా స్కిల్స్ ఎలా మెరుగుపరుచుకోవాలి?", "నా స్కిల్స్ ఎలా మెరుగుపరుచుకోవాలి?"],
      ["te", "కొత్త మరియు భవిష్యత్తు కెరీర్ అవకాశాలు ఏంటి?", "కొత్త భవిష్యత్తు కెరీర్ అవకాశాలు ఏంటి?"]
    ];
    main.innerHTML = '<div class="container page"><div class="d-flex flex-wrap justify-content-between align-items-end gap-2 mb-3"><div>' +
      '<span class="badge badge-soft mb-1"><i class="bi bi-stars me-1"></i>Bilingual Career Assistant</span>' +
      '<h1 class="h2">DISHA AI Mentor (English &amp; తెలుగు)</h1><p class="text-muted">Ask about abilities, careers, learning resources, or next steps.</p></div>' +
      '<div class="d-flex align-items-center gap-2"><label class="small text-muted" for="chat-lang">Language:</label><select class="form-select form-select-sm" id="chat-lang" style="width:auto">' +
      '<option value="auto">Auto Detect</option><option value="en"' + (p.preferred_language === "en" ? " selected" : "") +
      '>English</option><option value="te"' + (p.preferred_language === "te" ? " selected" : "") +
      '>తెలుగు (Telugu)</option></select><button class="btn btn-sm btn-outline-disha" id="chat-clear" type="button">New Chat</button></div></div>' +
      '<div class="row g-4"><div class="col-lg-8"><div class="chat-shell"><div class="chat-messages" id="chat-messages" aria-live="polite">' +
      messages.map(function (message) { return '<div class="msg-bubble ' + (message.role === "user" ? "msg-user" : "msg-assistant") +
        '">' + formatAssistantText(message.content) + "</div>"; }).join("") +
      '</div><form class="chat-composer" id="assistant-form"><div class="input-group"><input class="form-control" id="chat-input" maxlength="800" placeholder="Ask in English or తెలుగు…" autocomplete="off" required>' +
      '<button class="btn btn-disha" type="submit" id="chat-send"><i class="bi bi-send-fill me-1"></i>Send</button></div></form></div>' +
      '<p class="small text-muted mt-2">Static/offline mode: responses use your local profile and built-in guidance; no API key or cloud AI request is used.</p></div><div class="col-lg-4">' +
      card("Quick Questions", '<div class="d-grid gap-2">' + quick.map(function (item) {
        return '<button type="button" class="btn btn-sm ' + (item[0] === "te" ? "btn-outline-pill" : "btn-outline-disha") +
          ' text-start quick-prompt" data-lang="' + item[0] + '" data-prompt="' + esc(item[1]) + '">' + esc(item[2]) + "</button>";
      }).join("") + matches.slice(0, 3).map(function (item) {
        var prompt = "Tell me about " + item.career.name + ": how to enter, learning resources and internships";
        return '<button type="button" class="btn btn-sm btn-light border text-start quick-prompt" data-lang="en" data-prompt="' +
          esc(prompt) + '"><i class="bi ' + esc(item.career.icon) + ' me-1 text-primary"></i>Explain ' +
          esc(item.career.name) + "</button>";
      }).join("") + "</div>") + "</div></div></div>";
    var box = document.getElementById("chat-messages");
    box.scrollTop = box.scrollHeight;
    function send(text, lang) {
      text = String(text || "").trim();
      if (!text) return;
      var response = assistantReply(text, lang, p);
      p.chat = p.chat || [];
      p.chat.push({ role: "user", content: text });
      p.chat.push({ role: "assistant", content: response });
      p.chat = p.chat.slice(-60);
      if (lang === "en" || lang === "te") p.preferred_language = lang;
      persist();
      renderAssistant();
      document.getElementById("chat-input").focus();
    }
    document.getElementById("assistant-form").addEventListener("submit", function (event) {
      event.preventDefault();
      send(document.getElementById("chat-input").value, document.getElementById("chat-lang").value);
    });
    main.querySelectorAll(".quick-prompt").forEach(function (button) {
      button.addEventListener("click", function () { send(button.dataset.prompt, button.dataset.lang); });
    });
    document.getElementById("chat-clear").addEventListener("click", function () {
      p.chat = [];
      persist();
      renderAssistant();
    });
  }
  function renderGuardian() {
    var params = routeQuery(), code = (new URLSearchParams(params).get("code") || "").trim().toUpperCase();
    var shared = code && state.profiles.find(function (item) {
      return item.share_code === code && item.share_expires > Date.now();
    });
    if (!shared) {
      main.innerHTML = '<div class="container page"><div class="auth-card wide mx-auto" style="max-width:660px"><h1 class="h3">Parents &amp; Mentors View</h1>' +
        '<p class="text-muted">Enter the student\'s temporary share code. This browser-only version can display summaries for profiles stored on this same device and browser.</p>' +
        '<form id="guardian-form" class="d-flex flex-wrap gap-2"><input class="form-control" style="max-width:250px" id="share-code-input" maxlength="8" required autocomplete="off" aria-label="Share code" placeholder="8-character code">' +
        '<button class="btn btn-disha" type="submit">View Summary</button></form><p class="small text-muted mt-3 mb-0">GitHub Pages has no backend, so share codes do not transfer profile data between devices. The student can share a summary in person instead.</p>' +
        '<h2 class="h6 mt-4">How you can support the student</h2><ul class="small text-muted"><li>Encourage curiosity and mini-projects before locking into one path.</li><li>Celebrate demonstrated abilities, not just marks.</li><li>Discuss multiple career ideas openly together.</li></ul></div></div>';
      document.getElementById("guardian-form").addEventListener("submit", function (event) {
        event.preventDefault();
        var value = document.getElementById("share-code-input").value.trim().toUpperCase().replace(/\s/g, "");
        navigate("guardian?code=" + encodeURIComponent(value));
      });
      return;
    }
    var skills = summarizeSkills(shared), interests = interestScores(shared), matches = careerMatches(shared), talents = talentSummary(shared);
    var skillBlock = Object.keys(skills).length ? skillMarkup(skills) : '<p class="small text-muted">Skill challenges not completed yet.</p>';
    var interestBlock = interestMarkup(interests);
    main.innerHTML = '<div class="container page"><div class="alert alert-info small">Shared by the student until ' +
      new Date(shared.share_expires).toLocaleDateString() + '. Personal contact details and raw answers are not shown.</div><h1 class="h2">' +
      esc(shared.full_name.split(/\s+/)[0]) + '\'s Ability &amp; Opportunity Summary</h1><p class="text-muted">Natural problem-solving style: <strong>' +
      esc(shared.problem_style || "Not set") + '</strong></p><div class="row g-4"><div class="col-lg-6">' +
      card("Discovered Hidden Talents", talents.length ? talents.map(function (talent) { return '<p><span class="badge badge-talent">' +
        esc(talent.name) + '</span> <small class="text-muted">' + esc(talent.evidence) + "</small></p>"; }).join("") :
        '<p class="small text-muted">Hidden Talent Lab not completed yet.</p>') + card("Interests", interestBlock) +
      '</div><div class="col-lg-6">' + card("Proved Practical Skills", skillBlock) +
      card("Matched Career Opportunities", matches.length ? matches.slice(0, 5).map(function (match) {
        return '<p class="mb-2"><strong>' + esc(match.career.name) + '</strong> <span class="small text-muted">(' +
          esc(match.career.category) + " · " + match.score + "%)</span><br><span class=\"small\">" +
          esc(match.reasons[0]) + "</span></p>";
      }).join("") : '<p class="small text-muted">No career matches yet.</p>') +
      card("Suggested Skill Growth", skillAdvice(shared).map(function (item) {
        return '<p><strong>' + esc(item.label) + '</strong><br><span class="small text-muted">' + esc(item.tip) + "</span></p>";
      }).join("") || '<p class="small text-muted">Complete the skill challenges to see growth suggestions.</p>') +
      "</div></div></div>";
  }
  function routeQuery() {
    var raw = window.location.hash.replace(/^#\/?/, "");
    var question = raw.indexOf("?");
    return question < 0 ? "" : raw.slice(question + 1);
  }
  function navigate(route) {
    var clean = String(route || "").replace(/^#\/?/, "");
    window.location.hash = "#/" + clean;
    if (window.location.hash === "#/" + clean) render();
  }
  function render() {
    flash("", "info");
    setNav();
    var raw = window.location.hash.replace(/^#\/?/, "");
    var split = raw.indexOf("?");
    var route = split < 0 ? raw : raw.slice(0, split);
    var query = split < 0 ? "" : raw.slice(split + 1);
    var parts = route.split("/").filter(Boolean).map(decodeURIComponent);
    var page = parts[0] || "";
    try {
      if (!page) renderLanding();
      else if (page === "register") renderRegister();
      else if (page === "login") renderLogin();
      else if (page === "dashboard") renderDashboard();
      else if (page === "assessment") renderAssessment(query);
      else if (page === "talents") renderTalents();
      else if (page === "challenges") renderChallenges();
      else if (page === "careers") renderCareers(query);
      else if (page === "career" && parts[1]) renderCareer(parts[1]);
      else if (page === "my-roadmap") renderPersonalRoadmap();
      else if (page === "assistant") renderAssistant();
      else if (page === "guardian") renderGuardian();
      else renderLanding();
      setNav();
      window.scrollTo(0, 0);
    } catch (error) {
      console.error("DISHA AI page error:", error);
      main.innerHTML = '<div class="container page"><div class="alert alert-danger" role="alert">' +
        esc(error.message || "The page could not be displayed.") + '</div><a class="btn btn-outline-disha" href="' +
        href("") + '">Go to home</a></div>';
    }
  }
  function start() {
    readState();
    window.addEventListener("hashchange", render);
    main.addEventListener("click", function (event) {
      var button = event.target.closest(".save-career-btn");
      if (!button) return;
      if (!ensureProfile()) return;
      var p = profile(), key = button.dataset.key;
      p.saved_keys = p.saved_keys || [];
      var index = p.saved_keys.indexOf(key);
      if (index >= 0) p.saved_keys.splice(index, 1);
      else p.saved_keys.push(key);
      persist();
      render();
      flash(index >= 0 ? "Opportunity removed from your saved list." : "Opportunity saved to your list.", "success");
    });
    render();
  }
  fetch("./static/data/app-data.json")
    .then(function (response) {
      if (!response.ok) throw new Error("Could not load DISHA AI content data (" + response.status + ").");
      return response.json();
    })
    .then(function (payload) {
      db = payload;
      start();
    })
    .catch(function (error) {
      console.error("DISHA AI content load error:", error);
      main.innerHTML = '<div class="container page"><div class="alert alert-danger" role="alert">' +
        esc(error.message) + ' Make sure the site is served from its folder and static/data/app-data.json is present.</div></div>';
    });
})();
