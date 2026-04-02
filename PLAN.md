# DigitalSense — Website plan (aligned with project PDF)

This document translates the **DigitalSense: Interactive Digital Literacy Simulator** brief into a concrete site structure, user journeys, and build phases. It matches the PDF’s problem statement, objectives, core features, and technical stack (Django MVT, relational data, auth, scoring, dashboard, admin).

---

## 1. Goals and audience

| PDF element | Website implication |
|-------------|---------------------|
| **Problem** — phishing, scams, fake sites, misinformation, privacy risks | Content and scenarios must cover these threat types explicitly. |
| **Passive vs active learning** | Every learning path is **choice-based** with immediate consequences, not long text-only pages. |
| **Objectives** — awareness, training, assessment, tracking, responsible behavior | Site must support **practice**, **measurement** (score), and **reflection** (explanations + dashboard). |

**Primary users:** learners practicing digital safety.  
**Secondary users:** admins/teachers adding scenarios and reviewing aggregate performance.

---

## 2. Information architecture (site map)

```
Public
├── Home (value proposition, trust, CTA to simulations)
├── Simulations index (list by category / all)
├── Scenario play (situation + choices)
└── Result / feedback (per decision — can be same URL after POST)

Auth
├── Register
├── Login
└── Logout

Authenticated
└── Dashboard (score, category breakdown, trend, weak areas, recent activity)

Admin (staff)
└── Django Admin
    ├── Scenarios (+ choices, categories, copy, red flags, publish flag)
    ├── Attempts (monitoring / analytics export via list filters)
    └── Users (standard)
```

Optional later (PDF “future scope”): certificates, badges, adaptive difficulty, multilingual — **not** in v1 IA unless required.

---

## 3. Page-level plan

### 3.1 Home

- **Purpose:** State the mission (interactive literacy, not passive reading), list 3 pillars: scenarios, feedback, analytics.
- **Content:** Short elevator pitch matching PDF abstract; primary CTA **Start simulations**; secondary **Register** / **Dashboard** if signed in.
- **PDF trace:** Proposed solution + innovation (simulation-first).

### 3.2 Simulations index

- **Purpose:** Entry to all published scenarios.
- **Content:** Card or list per scenario with **title** + **category** (Phishing, Privacy, Misinformation).
- **PDF trace:** Core feature 1 — “suspicious email, fake job, OTP, malicious link” as scenario *types* implemented as tagged content.

### 3.3 Scenario play

- **Purpose:** Present realistic situation text; user selects **one** action.
- **Behavior:** POST records choice; server evaluates correctness against defined “safe” option(s).
- **PDF trace:** Decision evaluation logic + scenario-based simulation.

### 3.4 Result / feedback

- **Purpose:** Core feature 2 — instant feedback.
- **Content:** Whether choice was safe; **explanation** for chosen option; if wrong, show **recommended safe action** and its explanation; optional **red flags** block (from PDF “highlights red flags / corrective guidance”).
- **PDF trace:** Instant feedback mechanism.

### 3.5 Register / Login

- **Purpose:** Persist attempts and power the dashboard (PDF: user profile + analytics).
- **Note:** Guests may still **play** for demos; PDF emphasis on “measurable” learning favors **authenticated** use.

### 3.6 Dashboard (authenticated)

- **Purpose:** Core features 3 + 4 — score + smart dashboard.
- **Metrics:** Overall **accuracy** (or equivalent literacy score), **attempts**, **correct count**, **category-wise** performance, **trend over time**, **weak area** callouts (categories below a threshold).
- **Visualization:** Charts (e.g. Chart.js) for category bars and time trend — PDF technical section.
- **PDF trace:** Digital awareness score + learning analytics dashboard.

### 3.7 Admin panel

- **Purpose:** Core feature 5.
- **Capabilities:** Add/edit scenarios; assign **category**; maintain **choices**, **correct flags**, **explanations**; publish/unpublish; review **attempts** for monitoring.
- **PDF trace:** Admin panel bullet list.

---

## 4. User flows

```mermaid
flowchart LR
  A[Home] --> B[Simulations]
  B --> C[Play scenario]
  C --> D[Submit choice]
  D --> E[Feedback view]
  E --> B
  E --> F[Dashboard]
  R[Register/Login] --> F
  F --> B
```

**Happy path (learner):** Home → pick scenario → read situation → choose → read feedback → repeat; periodically open Dashboard to see progress.

**Admin path:** Login → Admin → CRUD scenarios → monitor attempts / categories over time.

---

## 5. Data model (conceptual)

Aligned with PDF backend requirements:

| Concept | Role |
|--------|------|
| **User** | Identity for attempts and dashboard. |
| **Scenario** | Title, category (threat type), situation text, optional red-flag notes, ordering, published flag. |
| **Choice** | Linked to scenario; label; `is_correct`; explanation text (feedback). |
| **Attempt** | User + scenario + chosen choice + correctness + timestamp — drives scoring and trends. |

**Scoring (PDF):** Derive **accuracy** and **category aggregates** from `Attempt`; **improvement trend** from attempts grouped by day (or session), not a separate “score table” unless you add gamification later.

---

## 6. Non-functional considerations

- **Security:** CSRF on forms; no storing secrets in templates; admin restricted to staff; teach users not to paste real OTPs/passwords into demos (copy can warn in footer or scenario disclaimers).
- **Accessibility:** Readable contrast, logical heading order, keyboard-accessible choice controls, labels on inputs.
- **Performance:** SQLite fine for coursework; index attempts by user and date for dashboard queries.

---

## 7. Phased delivery (if building from scratch)

| Phase | Scope |
|-------|--------|
| **P1** | Models, admin, seed scenarios, play + feedback pages (guest + optional auth). |
| **P2** | Registration, login, persist attempts, basic dashboard (numbers + table). |
| **P3** | Charts (Chart.js), weak-area logic, polish UI and copy to match PDF tone. |
| **P4 (optional)** | PDF future scope: badges, certificates, AI hints, adaptive difficulty, i18n. |

Current codebase in this repo implements **P1–P3** in line with the PDF; **P4** remains optional extensions.

---

## 8. Traceability checklist (PDF → site)

- [x] Scenario-based simulations (multiple threat types)
- [x] Interactive decisions + server-side evaluation
- [x] Real-time / immediate feedback with explanations and red-flag content
- [x] Accuracy and category performance (awareness score)
- [x] Progress / trend visualization (dashboard + charts)
- [x] Admin: scenarios, categories, explanations, performance monitoring
- [x] Django MVT, relational DB, auth, templates, Chart.js

---

*This plan is the single reference for scope and IA when extending the site or writing documentation for submission.*
