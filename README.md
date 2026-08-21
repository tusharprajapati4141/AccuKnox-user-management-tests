# AccuKnox QA Trainee Practical Assessment

This repo contains the solutions for both problem statements of the AccuKnox QA Trainee practical assessment.

## Contents

```
AccuKnox-user-management-tests/
├── pages/                        # Page Object Model classes
│   ├── LoginPage.js
│   └── AdminPage.js
├── tests/
│   └── userManagement.spec.js    # Problem Statement 1 - Playwright tests
├── scripts/                      # Problem Statement 2 - Bash/Python scripts
│   ├── system_health_monitor.py
│   └── log_file_analyzer.py
├── playwright.config.js
├── package.json
└── README.md
```

---

## Problem Statement 1 — User Management E2E Flow (OrangeHRM)

**AUT:** https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
**Credentials:** Admin / admin123

### Playwright version used
`@playwright/test ^1.47.0`

### Tech stack
- JavaScript
- Playwright Test runner
- Page Object Model (POM) pattern

### Project setup

1. Install Node.js (v18+ recommended).
2. Clone the repo and install dependencies:
   ```bash
   git clone https://github.com/tusharprajapati4141/AccuKnox-user-management-tests.git
   cd AccuKnox-user-management-tests
   npm install
   npx playwright install --with-deps
   ```

### How to run the tests

```bash
# Run all tests headless
npm test

# Run with browser UI visible
npm run test:headed

# Run in Playwright's interactive UI mode
npm run test:ui

# View the HTML report after a run
npm run report
```

### Test cases automated (`tests/userManagement.spec.js`)

| ID | Scenario |
|----|----------|
| TC01 | Navigate to Admin > User Management module |
| TC02 | Add a new user successfully |
| TC03 | Search for the newly created user |
| TC04 | Search with a non-existent username shows no records |
| TC05 | Edit user details (status) and save |
| TC06 | Validate the updated user details persisted |
| TC07 | Delete the created user |
| TC08 | Validate deleted user no longer exists |

Tests run serially (`test.describe.serial`) since they share one user record across the create → search → edit → validate → delete flow. A timestamp-based username (`qa_auto_<timestamp>`) is generated each run so re-runs never collide with leftover data.

The corresponding **manual test cases** are documented in `AccuKnox_UserManagement_TestCases.xlsx` (submitted separately per the assessment's Google Form).

---

## Problem Statement 2 — Health & Log Scripts (Python)

Two objectives were chosen: **System Health Monitoring** and **Log File Analyzer**.

### 1. System Health Monitoring Script (`scripts/system_health_monitor.py`)

Monitors CPU usage, memory usage, disk space (`/`), and running processes. Logs an alert (console + `system_health.log`) whenever a metric crosses its threshold (default 80%).

```bash
pip install psutil

# Single check (good for cron)
python3 system_health_monitor.py --once

# Continuous monitoring every 60s (Ctrl+C to stop)
python3 system_health_monitor.py --interval 60
```

### 2. Log File Analyzer (`scripts/log_file_analyzer.py`)

Parses an Apache/Nginx access log (common/combined format) and reports: total requests, 404/4xx/5xx error counts, most requested pages, and top IP addresses by request count.

```bash
# Analyze a real log file
python3 log_file_analyzer.py /var/log/nginx/access.log --top 5

# No log file handy? Run the bundled demo sample
python3 log_file_analyzer.py --demo
```

---

## Bugs / issues encountered during testing

- The "Employee Name" field on the Add/Edit User form is an autocomplete input — the script waits for and selects the first suggestion; if OrangeHRM's demo data resets, the sample employee name (`Amelia`) may need to be swapped for whatever demo employee exists at run time.
- OrangeHRM's demo server occasionally resets its dataset, which can cause a stale username to already exist — the spec avoids this by generating a unique, timestamped username per run.

## Author
Tushar Kumar — https://github.com/tusharprajapati4141
