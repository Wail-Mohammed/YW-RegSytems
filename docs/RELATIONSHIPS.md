# Relationship constraints

The ER model uses Chen notation: rectangles for entities, diamonds for relationships, and ovals for selected attributes. Underlined attributes are entity keys. A `(1,1)` label beside an entity means every instance participates exactly once in that relationship; `(0,N)` means participation is optional and may occur many times. Both roles of REQUIRES are labeled separately.

REGISTERS maps to `registrations`, WAITLISTS maps to `waitlist_entries`, and REQUIRES maps to `course_prerequisites`. The relational schema diagram shows every field and all twelve foreign keys. The table below describes those physical parent/child references.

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

All these child references are `NOT NULL` foreign keys. Every child participates totally in its parent relationship. A parent can exist without children, so its participation is partial. A department can have no courses, an instructor can have no assigned sections, and a student can have no registrations.

A student registers for a **section**, which identifies its catalog course, term, and instructor. The conceptual M:N relationship between students and sections is implemented through registrations. `UNIQUE(student_id, section_id)` ensures one registration per pair while allowing a retake in another section. The waitlist is a separate M:N association with a composite primary key. Registration and waitlist membership have different meanings and are not duplicate relationships.

The recursive prerequisite relationship uses two named roles. For example, `(course_id=2, prerequisite_id=1)` means CS 201 requires CS 101. It does not mean CS 101 requires CS 201. Both columns reference courses; their composite key prevents duplicate prerequisite links. The database rejects self-reference; the transaction checks cycles.

Major is an optional text attribute of students, with `NULL` meaning undeclared. It has no foreign-key relationship to departments. Final grades are nullable until completion; hold-clearing times are nullable while a hold is active.

Section capacity, prerequisite satisfaction, active holds, and waitlist FIFO are business constraints across multiple rows. They are explained separately from static ER cardinalities and enforced in transactions. For example, a section’s 0..N registrations include dropped/history rows; capacity limits only ENROLLED and COMPLETED records under P07.

The diagrams are `er-diagram.svg` and `schema-diagram.svg`. Both editable pages are in `registration-design.drawio`. `sql/schema.sql` specifies the attributes, keys, and constraints. The report documents naming changes and added identifiers.
