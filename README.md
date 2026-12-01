# Academic Registration Portal

**Wail Mohammed and Yesenia Ruiz**

**Team 14 — YW-RegSytems**

Instructor: Tian Zhou

We built this application from our College Course Registration SRS, ER diagram, and database schema. It lets a registrar find course sections, maintain student and course records, register students, and view enrollment reports.

[Project report](team14.pdf) · [ER diagram](docs/er-diagram.svg) · [Relationship constraints](docs/RELATIONSHIPS.md) · [SQL examples](docs/feature-queries.sql)

**Demo video:** not yet provided.

## Architecture

The Angular frontend sends requests to Express. The server runs SQL through `Repository.js` and `DAO.js`, then returns the results to the browser. Express serves the frontend and API at the same local address.

| Part | Technology |
|---|---|
| Frontend | Angular 22, TypeScript, HTML, CSS |
| Backend | Node.js and Express |
| Database | Local MySQL; parameterized SQL through mysql2 |

## Prerequisites

- Node.js 24.15 or newer in the 24.x series
- MySQL 8.0.16 or newer, installed and running locally
- npm and a modern browser

## Setup instructions

### 1. Install dependencies

Clone the repository, or extract the submitted ZIP and open its `CollegeCourseRegistration` folder.

```sh
git clone https://github.com/Wail-Mohammed/YW-RegSytems.git
cd YW-RegSytems
npm ci
```

### 2. Configure MySQL

Create a local configuration file:

```sh
cp .env.example .env
```

Enter your MySQL host, port, username, password, and database name in `.env`. Then create the database and load the sample records:

```sh
npm run db:setup
```

Database setup creates the schema and sample records in an empty database and preserves a complete existing database. The setup account needs permission to create the database and tables. The scripts in `sql/` can also be executed in MySQL Workbench.

### 3. Start the application

```sh
npm start
```

Open **http://localhost:8002/**. This command builds Angular and starts Express. Use Ctrl+C to stop it. To use a different port, change `PORT` in `.env`.

In IntelliJ, open the project folder, select Node 24 as the JavaScript runtime, and run the `start` npm script.

## Features and SQL operations

| Feature | Screen | Database operation |
|---|---|---|
| Find sections by text, term, department, instructor, or availability | Sections | Parameterized SELECT with filters and JOINs |
| Add and edit student records | Students | INSERT and targeted UPDATE on students |
| Add and edit courses and sections | Course catalog; Sections | INSERT and targeted UPDATE on courses and sections |
| View a roster or a student's registration history | Sections; Students | JOIN registrations, students, sections, courses, terms, and instructors |
| Enroll students, enter grades, and manage holds and queues | Registrations; Student holds; Waitlists | Transactional INSERT and UPDATE with eligibility checks |
| Compare enrollment, capacity, and available seats | Reports | GROUP BY with aggregate functions |

Forms provide validation, Cancel, and clear feedback. The server validates inputs and binds values to SQL parameters. Enrollment checks holds, passing prerequisites, capacity, and queue order inside transactions.

## Database design

The ten tables are departments, students, instructors, terms, courses, sections, registrations, course_prerequisites, waitlist_entries, and student_holds. The report explains the functional dependencies and 3NF. Each relationship in the updated ER diagram identifies the required parent and optional child records, including both roles in the course prerequisite relationship.

Documented refinements include consistent SQL names, a unique `course_code`, and `registration_id` for editing. The original student–section key remains enforced by a UNIQUE constraint. Major remains optional. ENROLLED and COMPLETED registrations occupy seats. The local application assumes an authorized registrar.

## Project structure

```text
client/src/                Angular components, forms, styles, and API service
index.js                   Express routes and application startup
Repository.js              SQL queries and registration transactions
DAO.js                     MySQL connections and transactions
config.js                  Local configuration
sql/schema.sql             Tables, keys, and constraints
sql/seed.sql               Sample records
docs/                      ER sources, relationship notes, and SQL examples
test/                      Validation and database integration tests
scripts/                   Database setup and development utilities
team14.pdf                 Project report
```

## Testing

```sh
npm test
npm run check
npm run build
npm run test:integration
npm run test:browser
```

Testing on macOS 26.7 with Chrome 158 passed seven validation, twelve MySQL integration, and seventeen browser checks. Cases covered invalid inputs, duplicate keys, foreign-key violations, business constraints, saved changes after reload, and SQL reports. Wide-screen and 390px viewport checks passed; a physical phone has not been tested.

Integration and browser checks use temporary databases and require CREATE/DROP DATABASE permission. Browser checks require Chrome and a completed Angular build.

## References

- Wail Mohammed and Yesenia Ruiz, *College Course Registration System SRS, ER Design, and Database Schema*.
- Tian Zhou, `Web_App_Assignment.pdf` and the `TodoMySQL` Express/MySQL example.
- Registration-form and course-search screenshots used as visual references.
- [Angular](https://angular.dev/overview), [version compatibility](https://angular.dev/reference/versions), [reactive forms](https://angular.dev/guide/forms/reactive-forms), and [HttpClient](https://angular.dev/guide/http).
- [Node.js](https://nodejs.org/en/docs), [Express](https://expressjs.com/), [mysql2 prepared statements](https://sidorares.github.io/node-mysql2/docs/examples/queries/prepared-statements), and [MySQL constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html).

Codex was used for implementation assistance.
