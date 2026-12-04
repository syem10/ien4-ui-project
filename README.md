# Personal Expense & Income Tracker

A desktop personal-finance application built with Python, Tkinter, and SQLite. It supports income and expense records, full CRUD, search/filter, monthly summaries, category breakdowns, currency display preferences, and CSV export.

## Features
- Dashboard with total income, expenses, and balance
- Add, view, edit, and delete transactions
- Search by description, category, or amount; filter by type and category
- Monthly report with category expense bars
- Field-level validation and delete confirmation
- Persistent SQLite database in `data/expenses.db`
- CSV export, currency display setting, resizable window
- Keyboard shortcuts: Ctrl+N (new), Ctrl+F (search), Ctrl+E (export), F5 (refresh)

## Requirements
- Python 3.10+ recommended
- Tkinter (normally included with Python)
- No third-party Python packages required

## Run on Windows
1. Extract the ZIP.
2. Open the `ien4-ui-project` folder in VS Code.
3. Open Terminal and run `python --version`.
4. Run `python main.py`.

If `python` is not recognized, try `py main.py`.

## Project structure
```text
ien4-ui-project/
├── main.py
├── app/                 # database, validation, GUI
├── data/                # SQLite database is created here
├── docs/                # requirements, wireframes, tests, screenshots
├── tests/               # automated unit tests
├── README.md
└── requirements.txt
```

## Requirements and user stories
See `docs/requirements.md`. Wireframe concepts and navigation are in `docs/wireframes/`.

## Testing
Run automated tests with `python -m unittest discover -s tests -v`. Manual usability testing with three participants is still required; do not invent participant results. Use the template in `docs/usability-tests/`.

## Nielsen heuristic review
See `docs/usability-tests/nielsen-heuristics.md`. Complete the review against the running application and record evidence.

## Known limitations
- Currency preference changes the displayed symbol only; it does not convert stored amounts.
- Reports currently show monthly income/expense totals and expense totals by category; no PDF report export.
- The usability test must be conducted with three real people and screenshots must be captured from actual test sessions.
- This project does not include authentication or cloud synchronization.

## Demo video
Add your own 3–5 minute screen recording link here after recording the finished application.

## GitHub submission checklist
- Create a **public** repository named `ien4-ui-project`.
- Push the source code and commit regularly.
- Add GitHub user `themanoftalent` as a collaborator (confirm the exact username in GitHub before inviting).
- Add the demo video link above.
- Submit the repository URL to your instructor.
