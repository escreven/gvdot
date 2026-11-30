--
-- An SQLite schema definition for the registration.ipynb example notebook.
--

begin transaction;

drop table if exists person;
drop table if exists instructor;
drop table if exists student;
drop table if exists term;
drop table if exists course;
drop table if exists prerequisite;
drop table if exists satisfier;
drop table if exists room;
drop table if exists class;
drop table if exists assistant;
drop table if exists section;
drop table if exists meeting;
drop table if exists registration;

create table person (
    id        integer not null primary key,
    name      text    not null,
    email     text    not null unique,
    role      text    not null,
    check (role in ('instructor', 'student', 'staff'))
) strict;

create table instructor (
    id        integer not null primary key references person,
    office_id integer references room
) strict;

create table student (
    id    integer not null primary key references person,
    level text    not null,
    check (level in ('undergraduate', 'graduate'))
) strict;

create table term (
    id         integer not null primary key,
    name       text    not null unique,
    start_date text    not null,
    end_date   text    not null,
    check (start_date <= end_date)
) strict;

create table course (
    id    integer not null primary key,
    code  text    not null unique,
    title text    not null
) strict;

create table prerequisite (
    course_id    integer not null,
    prereq_no    integer not null,
    satisfier_id integer not null,
    primary key (course_id, prereq_no, satisfier_id),
    foreign key (course_id) references course,
    foreign key (satisfier_id) references course
) strict, without rowid;

create table room (
    id       integer not null primary key,
    building text    not null,
    number   text    not null,
    floor    integer not null,
    type     text    not null,
    capacity integer not null default 0,
    check (capacity >= 0),
    check (type in ('lecture', 'classroom', 'seminar',
                    'conference','office','lab')),
    unique (building, number)
) strict;

create table class (
    id            integer not null primary key,
    course_id     integer not null references course,
    term_id       integer not null references term,
    instructor_id integer not null references instructor
) strict;

create table assistant (
    class_id   integer not null references class,
    student_id integer not null references student,
    primary key (class_id, student_id)
) strict, without rowid;

create table section (
    class_id   integer not null,
    section_no integer not null,
    lead_ta_id integer,
    primary key (class_id, section_no),
    foreign key (class_id) references class,
    foreign key (class_id, lead_ta_id) references assistant
) strict, without rowid;

create table meeting (
    class_id    integer not null,
    meeting_no  integer not null,
    day_of_week integer not null,
    start_time  text    not null,
    end_time    text    not null,
    section_no  integer,
    room_id     integer not null,
    kind        text    not null,
    primary key (class_id, meeting_no),
    foreign key (class_id) references class,
    foreign key (room_id) references room,
    foreign key (class_id, section_no) references section,
    check (day_of_week between 1 and 7),
    check (start_time < end_time),
    check (end_time glob '[0-2][0-9]:[0-5][0-9]' and end_time < '24:00'),
    check (start_time glob '[0-2][0-9]:[0-5][0-9]' and start_time < '24:00'),
    check (kind in ('lecture', 'discussion'))
    check (kind = 'lecture' and section_no is null or
           kind = 'discussion' and section_no is not null)
) strict, without rowid;

create table registration (
    student_id integer not null,
    class_id   integer not null,
    section_no integer not null,
    status     text    not null default 'pending',
    waitlist_priority integer,
    primary key (student_id, class_id, section_no),
    foreign key (student_id) references student,
    foreign key (class_id, section_no) references section,
    check (status in ('pending', 'approved', 'waitlist', 'completed',
                      'dropped', 'incomplete')),
    check (status = 'waitlist' and waitlist_priority is not null
           and waitlist_priority > 0 or
           status <> 'waitlist' and waitlist_priority is null)
) strict, without rowid;

commit;
