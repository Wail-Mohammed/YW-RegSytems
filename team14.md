# Academic Registration Portal

**Team 14 — YW-RegSytems** · Wail Mohammed and Yesenia Ruiz

## Overview

### Application summary

Academic Registration Portal implements the college course-registration database from our previous SRS and ER assignment. A registrar uses a browser to search course sections, maintain students and courses, enroll students, update statuses and grades, manage holds and waitlists, and review rosters, schedules, and enrollment totals. Angular 22 and TypeScript 6 provide the interface, compiled to JavaScript, HTML, and CSS. Node.js and Express handle requests; local MySQL stores the records.
<img width="1532" height="888" alt="image" src="https://github.com/user-attachments/assets/2a541b04-39f1-4e26-b221-38129f14e880" />

*Figure 1: Overview of Application*

### Connection to our earlier design

The same ten relations remain: department, student, instructor, term, course, section, registration, course prerequisite, waitlist entry, and student hold. The implementation keeps catalog courses separate from term-specific sections and uses association tables for registrations, prerequisites, and queues. It implements the stated meanings of seat occupancy, passing grades, active holds, and latest registration status.

### Changes from the initial schema

1. Table and attribute names use consistent plural snake_case. Department.department_name becomes departments.name; term_name/academic_year become terms.name/year; max_capacity becomes sections.capacity; registration_status becomes registrations.status; prerequisite_course_id becomes prerequisite_id. The relationship cardinalities remain the same.

2. courses.course_code is a new unique, readable catalog identifier, such as CS 101. The numeric course_id remains the key used by other tables.

3. registrations adds registration_id as its primary key for selecting one record in an edit form. UNIQUE(student_id, section_id) preserves the original composite candidate key, so a student still has at most one registration per section.

4. students.major is optional free text, with NULL representing an undeclared major. Waitlists have no configured size limit. Section capacity controls occupied seats, and waitlist positions are ordered by joining time and student ID.

### Scope

This is a local registrar demonstration rather than a public student portal. It has no production login or role system and retains the latest registration status rather than a full action audit log.

## Updated ER diagram

![ER model](docs/er-diagram.svg)

The ER model uses Chen notation with selected keys and relationship attributes. Participation labels apply to the adjacent entity. REGISTERS maps to `registrations`, WAITLISTS to `waitlist_entries`, and REQUIRES to `course_prerequisites`. The relational schema shows all fields and keys.

## Relationships and cardinalities

Every foreign key below is NOT NULL. Each child row therefore references exactly one parent (1..1, total participation). Each parent may have zero or many child rows (0..N, partial participation). A foreign key does not require the parent to have any children. Both roles of the course prerequisite relationship are shown separately.

| Parent → child | Children for one parent | Parents for one child | Enforced reference / SRS |
|---|---|---|---|
| departments → courses | 0..N | exactly 1 | courses.department_id; R01 |
| departments → instructors | 0..N | exactly 1 | instructors.department_id; R01 |
| courses → sections | 0..N | exactly 1 | sections.course_id; R06 |
| instructors → sections | 0..N | exactly 1 | sections.instructor_id; R06 |
| terms → sections | 0..N | exactly 1 | sections.term_id; R06 |
| students → registrations | 0..N | exactly 1 | registrations.student_id; R08 |
| sections → registrations | 0..N | exactly 1 | registrations.section_id; R08 |
| students → waitlist_entries | 0..N | exactly 1 | waitlist_entries.student_id; R18 |
| sections → waitlist_entries | 0..N | exactly 1 | waitlist_entries.section_id; R18 |
| students → student_holds | 0..N | exactly 1 | student_holds.student_id; R19 |
| courses → course_prerequisites, dependent role | 0..N | exactly 1 | course_prerequisites.course_id; R15 |
| courses → course_prerequisites, required role | 0..N | exactly 1 | course_prerequisites.prerequisite_id; R15 |

Consequently students and sections have an M:N relationship resolved by registrations, and separately by waitlist_entries. Courses have a recursive M:N prerequisite relationship resolved by course_prerequisites. Unique student–section pairs prevent duplicates. The free-text major is not a relationship or foreign key.

## Relational schema diagram

![Relational schema](docs/schema-diagram.svg)

All ten tables and twelve foreign keys are shown. Underlined fields are primary keys; blue fields are foreign keys; `?` marks nullable fields.

## Relational schema and integrity

PK = primary key; UQ = alternate unique key; FK = foreign key. “?” means nullable. The executable definition, including types and index names, is sql/schema.sql.

```text
departments(department_id PK, name UQ)

students(student_id PK, first_name, last_name, email UQ, major?)

instructors(instructor_id PK, department_id FK→departments, first_name, last_name, email UQ)

terms(term_id PK, name, year, start_date, end_date)
UQ(name, year)

courses(course_id PK, department_id FK→departments, course_code UQ, title, credits)

sections(section_id PK, course_id FK→courses, instructor_id FK→instructors, term_id FK→terms, section_number, meeting_time, location, capacity)
UQ(course_id, term_id, section_number)

registrations(registration_id PK, student_id FK→students, section_id FK→sections, registered_at, status, final_grade?)
UQ(student_id, section_id)

course_prerequisites(course_id PK/FK→courses, prerequisite_id PK/FK→courses)
Composite PK(course_id, prerequisite_id)

waitlist_entries(student_id PK/FK→students, section_id PK/FK→sections, joined_at)
Composite PK(student_id, section_id)

student_holds(hold_id PK, student_id FK→students, reason, placed_at, cleared_at?)
```

### Constraints in MySQL

All primary keys are non-null. Every association references an existing parent, and foreign keys use RESTRICT for updates and deletes. Required text cannot be blank. Unique constraints cover department names, emails within each person table, course codes, term name/year, section identity, and registration pairs. Credits are 1–6; section capacity is positive; term years are 1900–9999; dates are ordered.

Registration statuses are ENROLLED, COMPLETED, DROPPED, and WITHDRAWN. A COMPLETED registration must have an allowed final grade; all other statuses require NULL. Hold clearing cannot precede placement. A prerequisite cannot point to its own course. Cross-row rules are handled transactionally as described later.

## Functional dependencies and 3NF

Under our stated domain rules, each determinant below is a candidate key. Names of people may repeat; person email is unique within its own relation. Attributes are single values, and no association stores copied course, department, or student descriptions.

```text
departments: department_id → name; name → department_id.

students: student_id → first_name, last_name, email, major.
email → student_id, first_name, last_name, major.

instructors: instructor_id → department_id, first_name, last_name, email.
email → instructor_id, department_id, first_name, last_name.

terms: term_id → name, year, start_date, end_date.
(name, year) → term_id, start_date, end_date.

courses: course_id → department_id, course_code, title, credits.
course_code → course_id, department_id, title, credits.

sections: section_id → course_id, instructor_id, term_id, section_number, meeting_time, location, capacity.
(course_id, term_id, section_number) → section_id, instructor_id, meeting_time, location, capacity.

registrations: registration_id → student_id, section_id, registered_at, status, final_grade.
(student_id, section_id) → registration_id, registered_at, status, final_grade.

course_prerequisites: the entire (course_id, prerequisite_id) pair is the key. There are no non-key attributes.

waitlist_entries: (student_id, section_id) → joined_at.
Neither student_id nor section_id alone determines joined_at.

student_holds: hold_id → student_id, reason, placed_at, cleared_at.
```

### Why the relations satisfy 3NF

Each non-key attribute depends on a whole candidate key. The composite associations have no dependency on only part of their key. There is no dependency in which a non-key attribute determines another non-key attribute. For example, sections stores course_id but not the course title; courses stores department_id but not the department name. Those descriptions are obtained with joins. Thus the listed functional dependencies satisfy 3NF; with these domain assumptions, their nontrivial determinants are also superkeys.

Schedules, occupied-seat counts, and queue positions are derived by SQL instead of stored as duplicate attributes. Unique keys identify records; checks and transactions enforce the separate business rules. Normalization does not by itself enforce capacity or eligibility.

## SQL for searches and joined views

The statements below illustrate the application’s SQL operations. A ? is a value bound by mysql2. Optional filters are assembled from a fixed allowlist, never by inserting user text as SQL syntax. Complete representative statements are in docs/feature-queries.sql.

### Section search: find an offering and its instructor

```sql
SELECT s.section_id, c.course_code, c.title, d.name AS department,
       t.name, t.year, s.section_number, s.meeting_time, s.location,
       CONCAT(i.first_name, ' ', i.last_name) AS instructor
FROM sections s
JOIN courses c ON c.course_id = s.course_id
JOIN departments d ON d.department_id = c.department_id
JOIN terms t ON t.term_id = s.term_id
JOIN instructors i ON i.instructor_id = s.instructor_id
WHERE (c.course_code LIKE ? OR c.title LIKE ?)
  AND s.term_id = ?
ORDER BY c.course_code, s.section_number;
```

A registrar can filter by course text and term and see descriptive information from five tables. The database performs the join and filtering. Instructor and department filters use the same parameterized pattern. Seat counts are computed from registration statuses, not from a stored counter.

<img width="1504" height="569" alt="Screenshot 2026-12-02 at 7 59 12 PM" src="https://github.com/user-attachments/assets/856c566d-bcb2-4382-b3ea-301efe524c6d" />

*Figure 2: Section search filtered by department.*
   
### Student schedule/history

```sql
SELECT r.registration_id, c.course_code, c.title, c.credits,
       s.section_number, t.name, t.year, s.meeting_time,
       s.location, r.status, r.final_grade
FROM registrations r
JOIN sections s ON s.section_id = r.section_id
JOIN courses c ON c.course_id = s.course_id
JOIN terms t ON t.term_id = s.term_id
WHERE r.student_id = ?
ORDER BY t.year DESC, t.start_date DESC, c.course_code;
```

This identifies one student’s current and historical registrations. A section roster joins registrations to students and filters by one section_id. Instructor schedules filter sections by instructor_id. Registrars use these views to find student histories, section rosters, and instructor schedules.

<img width="1135" height="735" alt="Screenshot 2026-12-02 at 8 14 26 PM" src="https://github.com/user-attachments/assets/36a0d559-d8f3-44a0-b7f6-921643ad0637" />

*Figure 3: Student schedule*

## SQL for reports and modifications

### Enrollment summary: compare section demand

```sql
SELECT d.name AS department, c.course_code, s.section_id,
       s.section_number, s.capacity,
       COUNT(r.registration_id) AS registration_records,
       SUM(CASE WHEN r.status IN ('ENROLLED','COMPLETED')
                THEN 1 ELSE 0 END) AS occupied_seats,
       SUM(CASE WHEN r.status = 'ENROLLED' THEN 1 ELSE 0 END)
         AS enrolled
FROM sections s
JOIN courses c ON c.course_id = s.course_id
JOIN departments d ON d.department_id = c.department_id
LEFT JOIN registrations r ON r.section_id = s.section_id
WHERE s.term_id = ?
GROUP BY d.name, c.course_code, s.section_id,
         s.section_number, s.capacity
ORDER BY d.name, c.course_code, s.section_number;
```

GROUP BY creates one row per section. Conditional SUM counts seat-occupying and enrolled registrations. The LEFT JOIN includes sections with no registrations. This helps the registrar compare section demand without confusing historical dropped rows with occupied seats.

<img width="1115" height="775" alt="Screenshot 2026-12-02 at 8 15 22 PM" src="https://github.com/user-attachments/assets/876cf4a0-5854-4e51-91cf-f8f25291964a" />

*Figure 4: Reports of courses grouped by term and department*

### INSERT and UPDATE across two distinct tables

```sql
INSERT INTO students (first_name, last_name, email, major)
VALUES (?, ?, ?, ?);
UPDATE students
SET first_name = ?, last_name = ?, email = ?, major = ?
WHERE student_id = ?;

INSERT INTO courses (department_id, course_code, title, credits)
VALUES (?, ?, ?, ?);
UPDATE courses
SET department_id = ?, course_code = ?, title = ?, credits = ?
WHERE course_id = ?;
```

Separate forms add and edit student and course records. The server validates required fields, ranges, and IDs, and binds user values. The UPDATE targets the selected primary key. Duplicate email/code and missing foreign-key references return clear errors. Registration, grade, hold, section, prerequisite, and queue workflows provide further modifications.

<img width="979" height="540" alt="Screenshot 2026-12-02 at 8 16 57 PM" src="https://github.com/user-attachments/assets/a735dfa3-aaf0-4d4e-9de4-4e1dd9cbfb23" />

*Figure 5: Adding a student*

<img width="1124" height="137" alt="Screenshot 2026-12-02 at 8 17 20 PM" src="https://github.com/user-attachments/assets/3b3c1593-072f-4020-9baa-5add4d299338" />

*Figure 6: Confirmed new student was added.*

<img width="1114" height="118" alt="Screenshot 2026-12-02 at 8 17 51 PM" src="https://github.com/user-attachments/assets/83fb15a6-a4f8-489d-967d-b89d22f292ed" />

*Figure 7: Updated student.*

## Registration rules and sample data

### Rules involving more than one row

Enrollment locks the affected section, checks the student and active holds, checks all direct prerequisites against COMPLETED non-F grades, counts ENROLLED/COMPLETED seats in SQL, and writes only if capacity permits. The transaction either commits the whole operation or rolls back. Capacity changes use the same section lock and reject a value below the occupied count.

Status/grade updates preserve the original student–section pair. COMPLETED requires a valid grade, while other statuses clear it. Entering ENROLLED rechecks eligibility; existing enrollment is not removed automatically when a later hold is added. Completed historical results follow the SRS import assumption.

A waitlist addition requires a full section and no occupied seat for that student. The queue order is joined_at then student_id. Promotion chooses the first entry, rechecks eligibility, inserts or reactivates its registration, and removes the queue row in one transaction. If a check fails, the queue entry remains.

Prerequisite insertion rejects self-reference and uses the existing prerequisite graph to reject cycles. The user interface exposes registrar operations; direct SQL writes bypassing these cross-row checks are outside the normal workflow. MySQL still enforces foreign keys, uniqueness, and local checks.

### Initial fictional dataset

6 departments; 24 students; 8 instructors; 3 academic terms; 16 courses; 26 sections; 118 registrations; 10 prerequisite links; 2 active waitlist entries; 4 holds. Registrations initially include 56 COMPLETED, 60 ENROLLED, one DROPPED, and one WITHDRAWN. The seed contains no real student records.

## Design decisions and application architecture

### Relationship to our earlier design

We based the application on our College Course Registration SRS and ten-entity ER/schema assignment. Catalog courses remain separate from term-specific sections. Registrations and waitlist entries connect students to sections, and the prerequisite association connects two named course roles. The seven application screens use these ten tables.

### Relationship constraints

The ER diagram shows one required parent for each child foreign key and zero or many children for a parent. The prerequisite roles are named separately. These choices follow NOT NULL foreign keys; they do not require a department to have a course or a student to have a registration. RELATIONSHIPS.md explains both directions for every relationship.

### Request and persistence flow

The backend follows the Express/Repository/DAO organization of the course's TodoMySQL starter. Angular forms call the Express API in index.js through an injected, typed HttpClient service. Repository.js contains SQL and transaction workflows. DAO.js manages mysql2 connections and transactions. Backend validation rejects invalid values; parameter bindings separate values from SQL syntax; MySQL constraints enforce keys and local row rules. The interface displays success or error messages and reloads saved data.

### Framework role

Angular standalone components render the seven views and shared dialogs. Signals manage view state; reactive forms validate fields and enable final grades only for COMPLETED registrations. TypeScript models describe API responses. Express serves the Angular build and routes API requests. The database operations remain in the Express/MySQL layer.

### Source organization and setup

README.md explains prerequisites, configuration, setup and startup. client/src contains the Angular interface; SQL definitions and sample records are in sql/. Editable ER sources and representative SQL queries are in docs/. The source and report are published at https://github.com/Wail-Mohammed/YW-RegSytems.

## Testing

| Environment | Status |
|---|---|
| macOS 26.7 (Apple Silicon), Chrome 158, local MySQL, MySQL Workbench 8.0.47 | Verified |
| Windows | Not yet tested |

Searches, joined rosters and registration histories, and grouped enrollment reports returned the expected records. A new student and course were added and edited through the browser forms. Both changes remained visible after reloading the pages.

A fresh connection in MySQL Workbench confirmed the student's updated major, Computer Science, and the course's updated title and credit value of 4. Workbench also returned results for the JOIN and GROUP BY queries. These SQL checks used Workbench's built-in scripting interface. Existing student and course records were left unchanged.

Missing required fields, invalid values, duplicate keys, and invalid foreign-key references were checked. Cancel closed unfinished forms without saving. Holds, prerequisites, section capacity, and waitlist ordering were checked, including rollback when an operation could not complete.

<img width="956" height="594" alt="Screenshot 2026-12-02 at 8 18 24 PM" src="https://github.com/user-attachments/assets/d83d816d-907a-4eb3-bd38-7a7b7e6d4f6c" />

*Figure 8: Shows error when trying to add duplicate email.*

<img width="965" height="669" alt="Screenshot 2026-12-02 at 8 18 40 PM" src="https://github.com/user-attachments/assets/89b5470c-9c91-4698-8982-2787b44886df" />

*Figure 9: Shows error when trying to add an empty course.*

<img width="1772" height="598" alt="image" src="https://github.com/user-attachments/assets/d93e5c6d-4116-4fb4-9231-b3cb2e5738ee" />

*Figure 10: SQL confirmation of updated student major from figure 7.*

The Angular production build completed successfully. Desktop and narrow browser layouts were checked. 

<img width="1206" height="2486" alt="IMG_6070" src="https://github.com/user-attachments/assets/fa3382f0-2264-4887-a59e-5ab1dc334433" />
<img width="1206" height="2436" alt="IMG_6069" src="https://github.com/user-attachments/assets/7350d3c2-c3d7-4629-987e-3d6f0f81fe57" />

*Figure 11: Mobile layout. The table scrolls horizontally on narrow screens.*

## Setup and references

### Reproduction

Install Node.js 24.15 or newer in the 24.x series and local MySQL. The README provides commands to install dependencies, configure the database connection, create the schema, load fictional sample data, build Angular, and start Express at http://localhost:8002/. The schema.sql and seed.sql files recreate the demonstration data in an empty database.

### Demo video

**Demo video:** - [Desktop demo](https://youtu.be/DVBi-XQigKk)

**Mobile Demo video:** - [Mobile demo](https://www.youtube.com/shorts/TAUYvbugk1A)

### References and assistance

- [Node.js documentation](https://nodejs.org/en/docs)
- [Express documentation](https://expressjs.com/)
- [mysql2 documentation](https://sidorares.github.io/node-mysql2/docs)
- [MySQL Reference Manual](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html)
- [Angular documentation](https://angular.dev/overview)
- [Angular version compatibility](https://angular.dev/reference/versions)
- [Angular reactive forms](https://angular.dev/guide/forms/reactive-forms)
- [Angular HttpClient](https://angular.dev/guide/http)
- Registration-form and course-search screenshots supplied as visual references.

Codex was used for implementation assistance.
