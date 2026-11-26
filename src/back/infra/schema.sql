CREATE TABLE IF NOT EXISTS courses (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  title       TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  total_weeks INTEGER NOT NULL DEFAULT 8,
  price       INTEGER
);

CREATE TABLE IF NOT EXISTS lessons (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  course_id    INTEGER NOT NULL REFERENCES courses(id),
  week_no      INTEGER NOT NULL,
  stage        TEXT NOT NULL,
  title        TEXT NOT NULL,
  practice     TEXT NOT NULL,
  safety_topic TEXT NOT NULL,
  UNIQUE (course_id, week_no)
);

CREATE TABLE IF NOT EXISTS students (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  name       TEXT NOT NULL,
  phone      TEXT NOT NULL UNIQUE,
  email      TEXT,
  age_group  TEXT CHECK (age_group IN ('40s','50s')),
  persona    TEXT CHECK (persona IN ('manager','owner')),
  industry   TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS cohorts (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  course_id  INTEGER NOT NULL REFERENCES courses(id),
  name       TEXT NOT NULL,
  start_date TEXT NOT NULL,
  capacity   INTEGER NOT NULL CHECK (capacity > 0),
  status     TEXT NOT NULL DEFAULT 'open'
             CHECK (status IN ('open','closed','finished'))
);

CREATE TABLE IF NOT EXISTS enrollments (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id  INTEGER NOT NULL REFERENCES students(id),
  cohort_id   INTEGER NOT NULL REFERENCES cohorts(id),
  status      TEXT NOT NULL DEFAULT 'active'
              CHECK (status IN ('active','cancelled','completed')),
  enrolled_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (student_id, cohort_id)
);

CREATE TABLE IF NOT EXISTS attendance (
  enrollment_id INTEGER NOT NULL REFERENCES enrollments(id),
  lesson_id     INTEGER NOT NULL REFERENCES lessons(id),
  attended      INTEGER NOT NULL DEFAULT 0 CHECK (attended IN (0,1)),
  PRIMARY KEY (enrollment_id, lesson_id)
);

CREATE INDEX IF NOT EXISTS idx_enroll_cohort ON enrollments(cohort_id, status);
