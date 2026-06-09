import copy
from datetime import datetime, timezone
import re
import logging
from typing import List

logger = logging.getLogger("GoldenTicket")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def now_str():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')

def is_bullet_line(line):
    s = line.lstrip()
    if not s: return False
    bullet_chars = "*-\u2022\u25AA•▪"
    if s[0] in bullet_chars: return True
    i = 0
    while i < len(s) and s[i].isdigit(): i += 1
    return i > 0 and i < len(s) and s[i] in ".)"

def normalize_phrase(phrase):
    filler = {"the","a","an","of","is","in","to","for","by","at","on","and","with"}
    return " ".join([w.lower() for w in phrase.strip().split() if w.lower() not in filler])

def count_true_sentences(text):
    """
    - Each bullet or list line (≥6 words): count once, even if dense.
    - Every non-bullet line: splits on .!?; and counts every unique 3+ word substantial phrase.
    - No double-count across all input—it’s as outlier-robust, do-no-harm, and exec/board-ready as possible.
    """
    if not text or not isinstance(text, str) or not text.strip():
        return 0
    lines = text.splitlines()
    seen = set()
    count = 0
    for raw in lines:
        s = raw.lstrip()
        if not s: continue
        # Bullets/numbered list
        if is_bullet_line(s) and len(s.split()) >= 6:
            norm = normalize_phrase(s)
            if norm not in seen:
                count += 1
                seen.add(norm)
            continue
        # Non-bullets: (do not split commas, only true clauses)
        segs = [f.strip() for f in re.split(r'[.!?;]', s) if f.strip()]
        for seg in segs:
            norm = normalize_phrase(seg)
            if len(seg.split()) >= 3 and norm not in seen:
                count += 1
                seen.add(norm)
    return count

class GoldenTicketApplicant:
    def __init__(self, name, email, projects=None):
        self.name = name or "Candidate"
        self.email = email or "no@email.com"
        self.projects = copy.deepcopy(projects) if projects else []
        self.impact_story = ""
        self.feedback = ""
        self.sim_result = ""
        self.readme = ""
        self.golden_award = False
        self.audit = []
        self.submitted_at = now_str()
    def submit(self, story, feedback, sim, readme):
        self.impact_story = str(story).strip()
        self.feedback = str(feedback).strip()
        self.sim_result = str(sim).strip()
        self.readme = str(readme).strip()
        self.audit.append(f"📝 Updated at {now_str()}")
    def award(self):
        self.golden_award = True
        self.audit.append(f"🏆 Golden Ticket Awarded at {now_str()}")
    def log_preview(self):
        logger.info(f"\n🟦 Golden Ticket Application ({self.name})")
        logger.info(f"Email: {self.email} | Projects: {self.projects if self.projects else 'N/A'}")
        logger.info(f"Impact: {self.impact_story or '(missing)'}")
        logger.info(f"Feedback: {self.feedback or '(missing)'}")
        logger.info(f"Simulation: {self.sim_result or '(missing)'}")
        logger.info(f"README: {self.readme or '(missing)'}")
        logger.info("Audit Log:")
        for line in self.audit: logger.info(line)
        logger.info("🏅" if self.golden_award else "⌛ Awaiting validation.")

class GoldenTicketAIAssessor:
    def __init__(self, app):
        self.app = app
        self.visual = []
        self.issues = []
        self.points = 0
    def validate(self, min_pct=90):
        issues, visual, points = [], [], 0
        valid_proj = self.app.projects and any(isinstance(p, str) and len(p.strip()) >= 8 for p in self.app.projects)
        if valid_proj:
            points += 1; visual.append("🚀 Project: PASS")
        else:
            issues.append("🟥 Add a business-grade, user-facing project.")
        words = [w for w in self.app.impact_story.split() if w.isalpha()]
        story_ok = self.app.impact_story and len(words) >= 10
        if story_ok:
            points += 1; visual.append("📢 Impact: PASS")
        else:
            issues.append("🟥 Outcome/clarity/audit-focused impact (min 10 words) required.")
        fb = self.app.feedback
        fb_ok = fb and len(fb) > 8 and any(x in fb.lower() for x in ["review", "audit", "test", "change"])
        if fb_ok:
            points += 1; visual.append("💬 Feedback/audit: PASS")
        else:
            issues.append("🟥 Process/code review, audit, or changelog needed.")
        sim = self.app.sim_result
        simok = sim and len(sim.split()) > 10 and "preview" in sim.lower() and any(x in sim.lower() for x in ["rollback","undo","audit","safe"])
        if simok:
            points += 1; visual.append("🔬 Simulation: PASS")
        else:
            issues.append("🟥 Add simulation/preview covering do-no-harm/rollback/audit.")
        rscore = count_true_sentences(self.app.readme)
        ok_readme = rscore >= 5 and any(k in self.app.readme.lower() for k in ["audit", "do-no-harm", "user", "clarity", "rollback"])
        if ok_readme:
            points += 1; visual.append("🦄 README: PASS")
        else:
            issues.append("🟥 README must be 5+ user-readable sentences/bullets and reference safety/audit/clarity.")
        score = (points / 5) * 100
        self.visual, self.issues, self.points = visual, issues, points
        if score >= min_pct:
            visual.append(f"🏅 Golden Ticket certified ({score:.0f}%). #HireMe")
            self.app.award()
        return score >= min_pct, score
    def print_validation(self):
        for v in self.visual: logger.info(v)
        if self.issues:
            logger.info("Needed for pass:")
            for i in self.issues: logger.info(i)
        logger.info(f"Score: {self.points}/5\n")

def demo_cross_validator():
    adam = GoldenTicketApplicant("Adam Clark", "adam@email.com", [
        "Wicket Max: user-first, clarity, modular, audit, outlier."
    ])
    adam.submit(
        "Built do-no-harm user-safe automation. Outcome: clarity, rollback, audit, user trust, and safety.",
        "Audited by peers, migration logs tested, board review complete.",
        "Preview all changes, rollback on risk, fully readable logs/audit, never partial.",
        "• Rollback, audit, clarity, modular, outcome.\n* User-first, readable, always safe. Exec log, audit, plain English."
    )
    jane = GoldenTicketApplicant("Jane Dev", "jane@email.com", ["demo"])
    jane.submit("Coded.", "Peer check.", "Preview done.", "- Too short.")
    apps = [adam, jane]
    print("\n🏆 GOLDEN TICKET VALIDATION")
    for app in apps:
        assessor = GoldenTicketAIAssessor(app)
        passed, score = assessor.validate(min_pct=90)
        if passed:
            logger.info(f"🚀 {app.name} auto-forwarded for review (score: {score:.1f}%). #HireMe\n")
        assessor.print_validation()
        app.log_preview()

if __name__ == "__main__":
    demo_cross_validator()