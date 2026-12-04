# Requirements and Design

## Project description
A desktop application that helps individuals record and review daily income and expenses.

## Target users
University students, employees, freelancers, and delivery workers who want to track personal finances.

## Personas
### Persona A — University student
- Age: 22; occupation: student.
- Goal: understand daily spending and save money.
- Frustration: small cash/card purchases are easily forgotten.

### Persona B — Delivery worker
- Age: 27; occupation: delivery driver.
- Goal: compare delivery earnings with fuel, food, and maintenance costs.
- Frustration: gross earnings do not show the actual amount left after expenses.

## User stories
1. As a user, I want to add income, so that I can track my earnings.
2. As a user, I want to add expenses, so that I can monitor spending.
3. As a user, I want to view all transactions, so that I can review financial history.
4. As a user, I want to edit a transaction, so that I can correct mistakes.
5. As a user, I want to delete a transaction, so that I can remove incorrect records.
6. As a user, I want to search transactions, so that I can find records quickly.
7. As a user, I want to filter by type and category, so that I can focus on relevant records.
8. As a user, I want to see my balance, so that I can understand my current position.
9. As a user, I want monthly reports, so that I can analyze spending patterns.
10. As a user, I want records saved after closing, so that I do not lose data.
11. As a user, I want to export transactions to CSV, so that I can use them in a spreadsheet.

## Functional requirements
- FR1 Create income and expense records.
- FR2 Read and display transaction records.
- FR3 Update an existing record.
- FR4 Delete a record after confirmation.
- FR5 Search by amount, category, or description.
- FR6 Filter by transaction type and category.
- FR7 Calculate income, expenses, and balance.
- FR8 Display monthly totals and category expense breakdown.
- FR9 Persist records in SQLite.
- FR10 Export all transactions to CSV.
- FR11 Save currency display preference.

## Non-functional requirements
- NFR1 Simple, consistent interface and readable labels.
- NFR2 Typical local interactions should complete within 2 seconds for a normal student-sized dataset.
- NFR3 Validate numeric amount, required category, and ISO date.
- NFR4 Show clear field-level validation and confirmation dialogs.
- NFR5 Support resizing with Tkinter layout managers.
- NFR6 Separate UI, database access, and validation logic.
- NFR7 Keep data locally between application sessions.
- NFR8 Use keyboard shortcuts for common actions.

## Technology
Python 3, Tkinter, SQLite, VS Code, Git and GitHub.
