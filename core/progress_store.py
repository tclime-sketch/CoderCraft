"""Additive v1 → v2 migration: original lesson rows, XP, hints and drafts stay intact.

Bonus XP is a separate idempotent ledger. A replay never clears normal completion.
Every reward and its completion marker share one SQLite transaction.
"""
from __future__ import annotations
import json
import sqlite3
import time
import uuid
from datetime import date, timedelta
from pathlib import Path
from config import data_dir, PRESTIGE_COURSES
from core.prestige import WEEKLY_XP, MASTERY_HINT_LIMIT, week_key, mastery_seconds
from strings import tr


class ProgressStore:
    def __init__(self, directory: Path | None = None):
        self.directory = directory if directory is not None else data_dir()
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.directory / "progress.sqlite3"
        existed = path.exists()
        self.db = sqlite3.connect(path, timeout=5)
        self.session_id = uuid.uuid4().hex
        self.db.execute("PRAGMA journal_mode=WAL")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version > 2:
            self.db.close()
            raise sqlite3.DatabaseError(tr("storage_newer"))
        if existed and version < 2:
            backup = self.directory / "progress-v1-backup.sqlite3"
            if not backup.exists():
                with sqlite3.connect(backup) as destination:
                    self.db.backup(destination)
        # executescript's transaction makes the schema switch all-or-nothing.
        self.db.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS lessons(
                course TEXT NOT NULL, lesson TEXT NOT NULL,
                completed TEXT, xp INTEGER NOT NULL DEFAULT 0,
                draft TEXT, hints INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY(course, lesson));
            CREATE TABLE IF NOT EXISTS activity(day TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS xp_events(
                id TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK(amount > 0),
                day TEXT NOT NULL, reason TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS constellation_stars(
                course TEXT PRIMARY KEY, title TEXT NOT NULL, earned TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS prestige(
                id INTEGER PRIMARY KEY CHECK(id=1), unlocked TEXT NOT NULL,
                baseline_xp INTEGER NOT NULL, cycle INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS prestige_required(
                cycle INTEGER NOT NULL, course TEXT NOT NULL, lesson TEXT NOT NULL,
                PRIMARY KEY(cycle,course,lesson));
            CREATE TABLE IF NOT EXISTS mastery_credits(
                cycle INTEGER NOT NULL, course TEXT NOT NULL, lesson TEXT NOT NULL,
                PRIMARY KEY(cycle,course,lesson));
            CREATE TABLE IF NOT EXISTS prestige_rings(
                cycle INTEGER PRIMARY KEY, earned TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS mastery_runs(
                id TEXT PRIMARY KEY, course TEXT NOT NULL, lesson TEXT NOT NULL,
                cycle INTEGER NOT NULL, started REAL NOT NULL, deadline REAL NOT NULL,
                status TEXT NOT NULL, hints INTEGER NOT NULL DEFAULT 0,
                draft TEXT NOT NULL DEFAULT '', elapsed_ms INTEGER);
            CREATE INDEX IF NOT EXISTS mastery_lesson ON mastery_runs(course,lesson,status);
            CREATE TABLE IF NOT EXISTS weekly_challenges(
                week TEXT PRIMARY KEY, course TEXT NOT NULL, lesson TEXT NOT NULL,
                payload TEXT NOT NULL, completed TEXT, draft TEXT, hints INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS walkthroughs(
                course TEXT NOT NULL, lesson TEXT NOT NULL, content_key TEXT NOT NULL,
                phase TEXT NOT NULL, question INTEGER NOT NULL DEFAULT 0,
                attempts INTEGER NOT NULL DEFAULT 0, draft TEXT NOT NULL DEFAULT '',
                pending TEXT, owner TEXT, feedback TEXT NOT NULL DEFAULT '{}',
                PRIMARY KEY(course,lesson));
            CREATE TABLE IF NOT EXISTS walkthrough_hints(
                course TEXT NOT NULL, lesson TEXT NOT NULL, revealed INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY(course,lesson));
            PRAGMA user_version=2;
            COMMIT;
        """)

    def get(self, key: str, default=None):
        row = self.db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    def set(self, key: str, value):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, json.dumps(value)))

    def completed(self, course: str) -> set[str]:
        return {r[0] for r in self.db.execute(
            "SELECT lesson FROM lessons WHERE course=? AND completed IS NOT NULL", (course,))}

    def complete(self, course: str, lesson: str, today: date | None = None) -> bool:
        guide = self.walkthrough(course, lesson)
        if guide and guide["phase"] in {"guide", "check", "reread", "practice"}:
            return False
        day = (today or date.today()).isoformat()
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO lessons(course,lesson) VALUES(?,?)", (course, lesson))
            cursor = self.db.execute(
                "UPDATE lessons SET completed=?,xp=25 WHERE course=? AND lesson=? AND completed IS NULL",
                (day, course, lesson))
            if cursor.rowcount:
                self.db.execute("INSERT OR IGNORE INTO activity VALUES(?)", (day,))
        return bool(cursor.rowcount)

    def walkthrough(self, course, lesson):
        names = ("content_key", "phase", "question", "attempts", "draft", "pending", "owner", "feedback")
        row = self.db.execute(
            "SELECT content_key,phase,question,attempts,draft,pending,owner,feedback "
            "FROM walkthroughs WHERE course=? AND lesson=?", (course, lesson)).fetchone()
        if not row:
            return None
        state = dict(zip(names, row))
        # A previous process did not finish grading. Refund only its ungraded
        # reservation; confirmed failures and recovery locks stay persisted.
        if state["pending"] and state["owner"] != self.session_id:
            with self.db:
                self.db.execute("UPDATE walkthroughs SET attempts=MAX(0,attempts-1),pending=NULL,owner=NULL "
                                "WHERE course=? AND lesson=? AND pending=?",
                                (course, lesson, state["pending"]))
            return self.walkthrough(course, lesson)
        state["feedback"] = json.loads(state["feedback"])
        hints = self.db.execute("SELECT revealed FROM walkthrough_hints WHERE course=? AND lesson=?",
                                (course, lesson)).fetchone()
        state["check_hints"] = hints[0] if hints else 0
        return state

    def start_walkthrough(self, course, lesson, key, starter):
        state = self.walkthrough(course, lesson)
        if state and state["content_key"] == key:
            if state["phase"] in {"reread", "practice"}:
                raise ValueError("Re-read and rebuild before reopening the guide")
            if state["phase"] in {"guide", "check"}:
                return state
        with self.db:
            self.db.execute("""
                INSERT INTO walkthroughs(course,lesson,content_key,phase,draft)
                VALUES(?,?,?,'guide',?)
                ON CONFLICT(course,lesson) DO UPDATE SET
                    content_key=excluded.content_key,phase='guide',question=0,
                    attempts=0,draft=excluded.draft,pending=NULL,owner=NULL,feedback='{}'
            """, (course, lesson, key, starter))
            self.db.execute("DELETE FROM walkthrough_hints WHERE course=? AND lesson=?", (course, lesson))
        return self.walkthrough(course, lesson)

    def walkthrough_question(self, course, lesson, question):
        state = self.walkthrough(course, lesson)
        if (not state or state["phase"] != "guide" or not 1 <= question <= 10
                or question > state["question"] + 1):
            raise ValueError("Questions must be opened in order")
        with self.db:
            self.db.execute("UPDATE walkthroughs SET question=MAX(question,?) WHERE course=? AND lesson=?",
                            (question, course, lesson))
        return self.walkthrough(course, lesson)

    def start_walkthrough_check(self, course, lesson, starter):
        state = self.walkthrough(course, lesson)
        if not state or state["phase"] != "guide" or state["question"] != 10:
            raise ValueError("Finish the ten questions first")
        with self.db:
            self.db.execute("UPDATE walkthroughs SET phase='check',draft=?,feedback='{}' "
                            "WHERE course=? AND lesson=?", (starter, course, lesson))
            self.db.execute("DELETE FROM walkthrough_hints WHERE course=? AND lesson=?", (course, lesson))
        return self.walkthrough(course, lesson)

    def walkthrough_hint(self, course, lesson, number):
        state = self.walkthrough(course, lesson)
        if (not state or state["phase"] != "check" or state["pending"]
                or not 1 <= number <= 5 or number > state["check_hints"] + 1):
            raise ValueError("Five check hints must be opened in order")
        with self.db:
            self.db.execute("""
                INSERT INTO walkthrough_hints(course,lesson,revealed) VALUES(?,?,?)
                ON CONFLICT(course,lesson) DO UPDATE SET revealed=MAX(revealed,excluded.revealed)
            """, (course, lesson, number))
        return self.walkthrough(course, lesson)

    def save_walkthrough_draft(self, course, lesson, draft):
        with self.db:
            self.db.execute("UPDATE walkthroughs SET draft=? WHERE course=? AND lesson=? "
                            "AND phase IN ('check','practice')", (draft, course, lesson))

    def reserve_walkthrough_attempt(self, course, lesson):
        token = uuid.uuid4().hex
        with self.db:
            changed = self.db.execute(
                "UPDATE walkthroughs SET attempts=attempts+1,pending=?,owner=? "
                "WHERE course=? AND lesson=? AND phase='check' AND attempts<10 AND pending IS NULL",
                (token, self.session_id, course, lesson))
            if changed.rowcount != 1:
                raise ValueError("No independent-check attempt is available")
        return token

    def finish_walkthrough_attempt(self, course, lesson, token, status, feedback):
        from core.walkthrough import UNCHARGED
        state = self.walkthrough(course, lesson)
        if not state or state["pending"] != token or state["phase"] != "check":
            return None  # Late or duplicate callback cannot spend another attempt.
        attempts = state["attempts"] - int(status in UNCHARGED)
        phase = "passed" if status == "success" else "reread" if attempts >= 10 else "check"
        with self.db:
            self.db.execute(
                "UPDATE walkthroughs SET phase=?,attempts=?,pending=NULL,owner=NULL,feedback=? "
                "WHERE course=? AND lesson=? AND pending=?",
                (phase, attempts, json.dumps(feedback), course, lesson, token))
        return self.walkthrough(course, lesson)

    def acknowledge_walkthrough_read(self, course, lesson, starter):
        state = self.walkthrough(course, lesson)
        if not state or state["phase"] != "reread":
            raise ValueError("A re-read is not pending")
        with self.db:
            self.db.execute("UPDATE walkthroughs SET phase='practice',draft=?,feedback='{}' "
                            "WHERE course=? AND lesson=?", (starter, course, lesson))

    def finish_walkthrough_practice(self, course, lesson):
        with self.db:
            changed = self.db.execute("UPDATE walkthroughs SET phase='ready',feedback='{}' "
                                      "WHERE course=? AND lesson=? AND phase='practice'", (course, lesson))
        return changed.rowcount == 1

    def draft(self, course: str, lesson: str) -> tuple[str | None, int]:
        row = self.db.execute("SELECT draft,hints FROM lessons WHERE course=? AND lesson=?", (course, lesson)).fetchone()
        return row if row else (None, 0)

    def save_draft(self, course: str, lesson: str, text: str, hints: int):
        with self.db:
            self.db.execute("""
                INSERT INTO lessons(course,lesson,draft,hints) VALUES(?,?,?,?)
                ON CONFLICT(course,lesson) DO UPDATE SET draft=excluded.draft,hints=excluded.hints
            """, (course, lesson, text, hints))

    @property
    def xp(self) -> int:
        base = self.db.execute("SELECT COALESCE(SUM(xp),0) FROM lessons").fetchone()[0]
        bonus = self.db.execute("SELECT COALESCE(SUM(amount),0) FROM xp_events").fetchone()[0]
        return base + bonus

    def streak(self, today: date | None = None) -> int:
        day = today or date.today()
        days = {r[0] for r in self.db.execute("SELECT day FROM activity")}
        if day.isoformat() not in days:
            day -= timedelta(days=1)
        count = 0
        while day.isoformat() in days:
            count += 1
            day -= timedelta(days=1)
        return count

    def sync_prestige(self, courses, today: date | None = None):
        day = (today or date.today()).isoformat()
        with self.db:
            for course in courses:
                ids = {lesson.id for lesson in course.lessons}
                if course.id in PRESTIGE_COURSES and course.installed and ids and ids <= self.completed(course.id):
                    self.db.execute("INSERT OR IGNORE INTO constellation_stars VALUES(?,?,?)",
                                    (course.id, course.title, day))
            # Missing/placeholder courses never count as completed. Stars already
            # earned remain permanent even if their course pack is later removed.
            if set(PRESTIGE_COURSES) <= self.stars:
                self.db.execute("INSERT OR IGNORE INTO prestige VALUES(1,?,?,1)", (day, self.xp))
                self._snapshot_cycle(courses)

    @property
    def stars(self) -> set[str]:
        return {r[0] for r in self.db.execute("SELECT course FROM constellation_stars")}

    @property
    def prestige_state(self):
        row = self.db.execute("SELECT baseline_xp,cycle FROM prestige WHERE id=1").fetchone()
        return {"baseline_xp": row[0], "cycle": row[1]} if row else None

    @property
    def rings(self):
        return self.db.execute("SELECT COUNT(*) FROM prestige_rings").fetchone()[0]

    def _snapshot_cycle(self, courses):
        state = self.prestige_state
        available = {c.id: c for c in courses if c.installed and c.lessons}
        if not state or not set(PRESTIGE_COURSES) <= available.keys():
            return
        cycle = state["cycle"]
        if self.db.execute("SELECT 1 FROM prestige_required WHERE cycle=? LIMIT 1", (cycle,)).fetchone():
            return
        for course_id in PRESTIGE_COURSES:
            self.db.executemany("INSERT INTO prestige_required VALUES(?,?,?)",
                                [(cycle, course_id, lesson.id) for lesson in available[course_id].lessons])

    def mastery_progress(self):
        state = self.prestige_state
        if not state:
            return 0, 0
        cycle = state["cycle"]
        total = self.db.execute("SELECT COUNT(*) FROM prestige_required WHERE cycle=?", (cycle,)).fetchone()[0]
        done = self.db.execute("""
            SELECT COUNT(*) FROM prestige_required r JOIN mastery_credits m
            USING(cycle,course,lesson) WHERE r.cycle=?
        """, (cycle,)).fetchone()[0]
        return done, total

    def start_mastery(self, course, lesson, now=None, restart=False):
        if not self.prestige_state:
            raise ValueError(tr("mastery_unlock"))
        if lesson.id not in self.completed(course.id):
            raise ValueError(tr("mastery_need_completion"))
        now = time.time() if now is None else now
        cycle = (self.prestige_state or {"cycle": 0})["cycle"]
        with self.db:
            old = self.db.execute("""
                SELECT id FROM mastery_runs WHERE course=? AND lesson=? AND cycle=?
                ORDER BY started DESC,rowid DESC LIMIT 1
            """, (course.id, lesson.id, cycle)).fetchone()
            if old and self.mastery_run(old[0])["status"] in {"open", "expired"}:
                run = self.mastery_run(old[0])
                if not restart:
                    if now > run["deadline"] or now < run["started"]:
                        self.db.execute("UPDATE mastery_runs SET status='expired' WHERE id=?", (old[0],))
                    return self.mastery_run(old[0])
                self.db.execute("UPDATE mastery_runs SET status=? WHERE id=?",
                                ("abandoned" if restart else "expired", old[0]))
            token = uuid.uuid4().hex
            self.db.execute("""
                INSERT INTO mastery_runs(id,course,lesson,cycle,started,deadline,status)
                VALUES(?,?,?,?,?,?,'open')
            """, (token, course.id, lesson.id, cycle, now, now + mastery_seconds(lesson)))
        return self.mastery_run(token)

    def mastery_run(self, token):
        row = self.db.execute("SELECT * FROM mastery_runs WHERE id=?", (token,)).fetchone()
        if not row:
            return None
        keys = ("id", "course", "lesson", "cycle", "started", "deadline", "status", "hints", "draft", "elapsed_ms")
        return dict(zip(keys, row))

    def save_mastery(self, token, text, hints):
        if not 0 <= hints <= MASTERY_HINT_LIMIT:
            raise ValueError(tr("mastery_hint_limit"))
        with self.db:
            self.db.execute("""
                UPDATE mastery_runs SET draft=?,hints=MAX(hints,?) WHERE id=? AND status IN ('open','expired')
            """, (text, hints, token))

    def finish_mastery(self, token, courses, now=None):
        now = time.time() if now is None else now
        with self.db:
            run = self.mastery_run(token)
            if not run or run["status"] != "open":
                return {"status": "already_finished", "xp": 0}
            if now > run["deadline"] or now < run["started"] or run["hints"] > MASTERY_HINT_LIMIT:
                self.db.execute("UPDATE mastery_runs SET status='expired' WHERE id=?", (token,))
                return {"status": "expired", "xp": 0}
            elapsed = max(1, round((now - run["started"]) * 1000))
            self.db.execute("UPDATE mastery_runs SET status='passed',elapsed_ms=? WHERE id=?", (elapsed, token))
            amount = 75 if run["hints"] == 0 else 50
            day = date.today().isoformat()
            event = f"mastery:{run['cycle']}:{run['course']}:{run['lesson']}"
            awarded = self.db.execute("INSERT OR IGNORE INTO xp_events VALUES(?,?,?,?)",
                                      (event, amount, day, "mastery")).rowcount
            self.db.execute("INSERT OR IGNORE INTO activity VALUES(?)", (day,))
            state = self.prestige_state
            ring = False
            if state and state["cycle"] == run["cycle"]:
                required = self.db.execute(
                    "SELECT 1 FROM prestige_required WHERE cycle=? AND course=? AND lesson=?",
                    (run["cycle"], run["course"], run["lesson"])).fetchone()
                if required:
                    self.db.execute("INSERT OR IGNORE INTO mastery_credits VALUES(?,?,?)",
                                    (run["cycle"], run["course"], run["lesson"]))
                    done, total = self.mastery_progress()
                    if total and done == total:
                        ring = bool(self.db.execute("INSERT OR IGNORE INTO prestige_rings VALUES(?,?)",
                                                    (run["cycle"], day)).rowcount)
                        if ring:
                            self.db.execute("UPDATE prestige SET cycle=cycle+1 WHERE id=1")
                            self._snapshot_cycle(courses)
            return {"status": "passed", "xp": amount if awarded else 0, "elapsed_ms": elapsed, "ring": ring}

    def best_time(self, course, lesson):
        return self.db.execute("""
            SELECT MIN(elapsed_ms) FROM mastery_runs WHERE course=? AND lesson=? AND status='passed'
        """, (course, lesson)).fetchone()[0]

    def mastered_this_cycle(self, course, lesson):
        state = self.prestige_state
        return bool(state and self.db.execute(
            "SELECT 1 FROM mastery_credits WHERE cycle=? AND course=? AND lesson=?",
            (state["cycle"], course, lesson)).fetchone())

    def required_this_cycle(self, course, lesson):
        state = self.prestige_state
        return bool(state and self.db.execute(
            "SELECT 1 FROM prestige_required WHERE cycle=? AND course=? AND lesson=?",
            (state["cycle"], course, lesson)).fetchone())

    def weekly(self, week=None):
        week = week or week_key()
        row = self.db.execute(
            "SELECT payload,completed,draft,hints FROM weekly_challenges WHERE week=?", (week,)).fetchone()
        if not row:
            return None
        return {"week": week, "payload": json.loads(row[0]), "completed": row[1], "draft": row[2], "hints": row[3]}

    def put_weekly(self, week, course, lesson, payload):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO weekly_challenges(week,course,lesson,payload) VALUES(?,?,?,?)",
                            (week, course, lesson, json.dumps(payload, ensure_ascii=False)))
        return self.weekly(week)

    def save_weekly(self, week, text, hints):
        with self.db:
            self.db.execute("UPDATE weekly_challenges SET draft=?,hints=MAX(hints,?) WHERE week=?",
                            (text, hints, week))

    def finish_weekly(self, week, today=None):
        today = today or date.today()
        if not self.prestige_state or week != week_key(today):
            return 0
        with self.db:
            changed = self.db.execute(
                "UPDATE weekly_challenges SET completed=? WHERE week=? AND completed IS NULL",
                (today.isoformat(), week)).rowcount
            if not changed:
                return 0
            self.db.execute("INSERT INTO xp_events VALUES(?,?,?,?)",
                            ("weekly:" + week, WEEKLY_XP, today.isoformat(), "weekly"))
            self.db.execute("INSERT OR IGNORE INTO activity VALUES(?)", (today.isoformat(),))
            return WEEKLY_XP

    @property
    def trophies(self):
        return self.db.execute("SELECT COUNT(*) FROM weekly_challenges WHERE completed IS NOT NULL").fetchone()[0]

    def close(self):
        self.db.close()
