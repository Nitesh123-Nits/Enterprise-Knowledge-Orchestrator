import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), "enterprise_data.db")

def create_database():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.executescript("""
    DROP TABLE IF EXISTS performance_reviews;
    DROP TABLE IF EXISTS project_assignments;
    DROP TABLE IF EXISTS sales;
    DROP TABLE IF EXISTS projects;
    DROP TABLE IF EXISTS employees;
    DROP TABLE IF EXISTS departments;

    CREATE TABLE departments (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        head TEXT,
        budget INTEGER,
        location TEXT
    );

    CREATE TABLE employees (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT,
        department TEXT NOT NULL,
        role TEXT,
        salary INTEGER,
        hire_date TEXT,
        manager_id INTEGER REFERENCES employees(id)
    );

    CREATE TABLE sales (
        id INTEGER PRIMARY KEY,
        employee_id INTEGER REFERENCES employees(id),
        product TEXT,
        client TEXT,
        amount REAL,
        region TEXT,
        sale_date TEXT,
        status TEXT DEFAULT 'closed'
    );

    CREATE TABLE projects (
        id INTEGER PRIMARY KEY,
        name TEXT,
        department TEXT,
        status TEXT,
        start_date TEXT,
        end_date TEXT,
        budget_allocated REAL
    );

    CREATE TABLE project_assignments (
        id INTEGER PRIMARY KEY,
        project_id INTEGER REFERENCES projects(id),
        employee_id INTEGER REFERENCES employees(id),
        role_in_project TEXT,
        hours_per_week INTEGER
    );

    CREATE TABLE performance_reviews (
        id INTEGER PRIMARY KEY,
        employee_id INTEGER REFERENCES employees(id),
        reviewer_id INTEGER REFERENCES employees(id),
        rating INTEGER,
        review_period TEXT,
        comments TEXT,
        review_date TEXT
    );
    """)

    # Departments
    c.executemany("INSERT INTO departments VALUES (?,?,?,?,?)", [
        (1, 'Engineering',  'Alice Smith',   2000000, 'San Francisco'),
        (2, 'Sales',        'Charlie Brown', 1500000, 'New York'),
        (3, 'Marketing',    'Diana Prince',  800000,  'Austin'),
        (4, 'HR',           'Eve Adams',     600000,  'Chicago'),
        (5, 'Finance',      'Frank Miller',  900000,  'Boston'),
    ])

    # Employees (20)
    c.executemany("INSERT INTO employees VALUES (?,?,?,?,?,?,?,?)", [
        (1,  'Alice Smith',    'alice@corp.com',   'Engineering', 'VP Engineering',       140000, '2019-03-15', None),
        (2,  'Bob Johnson',    'bob@corp.com',     'Sales',       'Senior Sales Rep',     95000,  '2021-01-10', 3),
        (3,  'Charlie Brown',  'charlie@corp.com', 'Sales',       'Sales Director',       110000, '2020-11-05', None),
        (4,  'Diana Prince',   'diana@corp.com',   'Marketing',   'Marketing Manager',    100000, '2022-06-01', None),
        (5,  'Eve Adams',      'eve@corp.com',     'HR',          'HR Director',          95000,  '2018-09-20', None),
        (6,  'Frank Miller',   'frank@corp.com',   'Finance',     'CFO',                  150000, '2017-05-10', None),
        (7,  'Grace Lee',      'grace@corp.com',   'Engineering', 'Senior Engineer',      125000, '2020-07-22', 1),
        (8,  'Henry Wilson',   'henry@corp.com',   'Engineering', 'Engineer',             105000, '2021-03-08', 1),
        (9,  'Iris Chen',      'iris@corp.com',    'Sales',       'Sales Rep',            80000,  '2022-02-14', 3),
        (10, 'Jack Torres',    'jack@corp.com',    'Sales',       'Sales Rep',            78000,  '2023-01-05', 3),
        (11, 'Karen Hall',     'karen@corp.com',   'Marketing',   'Content Strategist',   85000,  '2021-08-30', 4),
        (12, 'Leo Martin',     'leo@corp.com',     'Engineering', 'DevOps Engineer',      115000, '2020-12-01', 1),
        (13, 'Mia White',      'mia@corp.com',     'HR',          'HR Manager',           82000,  '2022-04-18', 5),
        (14, 'Noah Clark',     'noah@corp.com',    'Finance',     'Financial Analyst',    90000,  '2021-10-10', 6),
        (15, 'Olivia Davis',   'olivia@corp.com',  'Engineering', 'QA Engineer',          95000,  '2022-09-05', 1),
        (16, 'Paul Evans',     'paul@corp.com',    'Sales',       'Enterprise AE',        105000, '2020-05-20', 3),
        (17, 'Quinn Foster',   'quinn@corp.com',   'Marketing',   'Brand Designer',       80000,  '2023-03-12', 4),
        (18, 'Rachel Green',   'rachel@corp.com',  'Engineering', 'ML Engineer',          130000, '2021-06-25', 1),
        (19, 'Sam Hughes',     'sam@corp.com',     'Finance',     'Controller',           110000, '2019-11-15', 6),
        (20, 'Tina Nguyen',    'tina@corp.com',    'Engineering', 'Frontend Engineer',    100000, '2023-07-01', 1),
    ])

    # Sales (30)
    c.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?,?,?)", [
        (1,  2,  'Enterprise License A', 'Acme Corp',     15000, 'East',  '2024-01-15', 'closed'),
        (2,  2,  'Support Package',      'Globex',        5000,  'East',  '2024-02-01', 'closed'),
        (3,  3,  'Enterprise License B', 'Initech',       25000, 'West',  '2024-01-22', 'closed'),
        (4,  3,  'Cloud Storage',        'Umbrella Corp', 8000,  'West',  '2024-03-05', 'closed'),
        (5,  9,  'Starter Pack',         'Dunder Mifflin',3500,  'East',  '2024-02-20', 'closed'),
        (6,  9,  'Pro License',          'Vandelay Ind',  7200,  'East',  '2024-04-10', 'closed'),
        (7,  10, 'Basic Plan',           'Bluth Company', 2800,  'West',  '2024-03-18', 'closed'),
        (8,  16, 'Enterprise Suite',     'Soylent Corp',  45000, 'North', '2024-01-30', 'closed'),
        (9,  16, 'Consulting Package',   'Massive Dyn',   18000, 'North', '2024-02-28', 'closed'),
        (10, 2,  'Renewal - License A',  'Acme Corp',     16000, 'East',  '2024-05-15', 'closed'),
        (11, 3,  'AI Add-on',            'Initech',       12000, 'West',  '2024-05-20', 'closed'),
        (12, 16, 'Premium Support',      'Soylent Corp',  9000,  'North', '2024-06-01', 'closed'),
        (13, 9,  'Team License',         'Globex',        11000, 'East',  '2024-06-15', 'closed'),
        (14, 10, 'Enterprise License C', 'Buy-n-Large',   20000, 'West',  '2024-07-05', 'closed'),
        (15, 2,  'Analytics Module',     'Acme Corp',     6500,  'East',  '2024-07-22', 'closed'),
        (16, 16, 'Global Contract',      'Massive Dyn',   60000, 'North', '2024-08-01', 'closed'),
        (17, 3,  'Security Package',     'Cyberdyne',     15000, 'West',  '2024-08-10', 'closed'),
        (18, 9,  'Data Pipeline',        'Vandelay Ind',  8500,  'East',  '2024-09-01', 'closed'),
        (19, 10, 'Premium License',      'Dunder Mifflin',12000, 'West',  '2024-09-15', 'closed'),
        (20, 2,  'Platform License',     'Globex',        22000, 'East',  '2024-10-01', 'closed'),
        (21, 16, 'AI Enterprise Suite',  'Oscorp',        75000, 'North', '2024-10-20', 'closed'),
        (22, 3,  'Cloud Migration',      'Initech',       30000, 'West',  '2024-11-01', 'closed'),
        (23, 9,  'Pro Upgrade',          'Acme Corp',     4500,  'East',  '2024-11-15', 'closed'),
        (24, 10, 'Support Renewal',      'Buy-n-Large',   5500,  'West',  '2024-11-28', 'closed'),
        (25, 16, 'Custom Dev Package',   'Massive Dyn',   35000, 'North', '2024-12-05', 'closed'),
        (26, 2,  'SMB License',          'Dunder Mifflin',9000,  'East',  '2024-12-10', 'closed'),
        (27, 3,  'Enterprise Renewal',   'Cyberdyne',     28000, 'West',  '2024-12-15', 'closed'),
        (28, 9,  'Analytics Pro',        'Globex',        14000, 'East',  '2025-01-08', 'closed'),
        (29, 10, 'Full Platform',        'Bluth Company', 18000, 'West',  '2025-01-20', 'closed'),
        (30, 16, 'Enterprise License D', 'Oscorp',        40000, 'North', '2025-02-01', 'closed'),
    ])

    # Projects (8)
    c.executemany("INSERT INTO projects VALUES (?,?,?,?,?,?,?)", [
        (1, 'AI Platform v2',         'Engineering', 'active',    '2024-01-01', '2024-12-31', 500000),
        (2, 'CRM Integration',        'Sales',       'active',    '2024-03-01', '2024-09-30', 150000),
        (3, 'Brand Refresh',          'Marketing',   'completed', '2024-01-01', '2024-06-30', 80000),
        (4, 'HR Portal Upgrade',      'HR',          'active',    '2024-06-01', '2025-03-31', 120000),
        (5, 'Financial Reporting 2.0','Finance',     'active',    '2024-04-01', '2024-12-31', 200000),
        (6, 'Mobile App',             'Engineering', 'active',    '2024-07-01', '2025-06-30', 350000),
        (7, 'Customer Success Portal','Sales',       'planning',  '2025-01-01', '2025-12-31', 175000),
        (8, 'Data Warehouse',         'Engineering', 'active',    '2024-02-01', '2025-01-31', 420000),
    ])

    # Project assignments (25)
    c.executemany("INSERT INTO project_assignments VALUES (?,?,?,?,?)", [
        (1,  1, 1,  'Project Sponsor',   5),
        (2,  1, 7,  'Tech Lead',         40),
        (3,  1, 8,  'Backend Engineer',  40),
        (4,  1, 18, 'ML Engineer',       40),
        (5,  1, 12, 'DevOps Lead',       30),
        (6,  2, 3,  'Project Owner',     10),
        (7,  2, 9,  'Sales Ops',         20),
        (8,  2, 16, 'Sales Architect',   15),
        (9,  3, 4,  'Project Lead',      30),
        (10, 3, 11, 'Content Creator',   40),
        (11, 3, 17, 'Lead Designer',     40),
        (12, 4, 5,  'Project Sponsor',   5),
        (13, 4, 13, 'Project Manager',   40),
        (14, 5, 6,  'Project Sponsor',   5),
        (15, 5, 14, 'Lead Analyst',      40),
        (16, 5, 19, 'Finance Controller',25),
        (17, 6, 1,  'Executive Sponsor', 5),
        (18, 6, 7,  'Architect',         20),
        (19, 6, 15, 'QA Lead',           40),
        (20, 6, 20, 'Frontend Lead',     40),
        (21, 7, 3,  'Project Owner',     10),
        (22, 7, 10, 'Sales Rep',         20),
        (23, 8, 1,  'Sponsor',           5),
        (24, 8, 12, 'Infrastructure Lead',40),
        (25, 8, 8,  'Data Engineer',     30),
    ])

    # Performance reviews (15)
    c.executemany("INSERT INTO performance_reviews VALUES (?,?,?,?,?,?,?)", [
        (1,  7,  1,  5, '2024-H1', 'Exceptional architecture work on AI Platform',      '2024-06-30'),
        (2,  8,  1,  4, '2024-H1', 'Strong backend contributions',                      '2024-06-30'),
        (3,  2,  3,  4, '2024-H1', 'Solid pipeline growth',                             '2024-06-30'),
        (4,  3,  6,  5, '2024-H1', 'Record-breaking revenue quarter',                   '2024-06-30'),
        (5,  16, 3,  5, '2024-H1', 'Enterprise deals significantly above target',       '2024-06-30'),
        (6,  9,  3,  3, '2024-H1', 'Meets expectations, growing client base',           '2024-06-30'),
        (7,  11, 4,  4, '2024-H1', 'Excellent brand refresh deliverables',              '2024-06-30'),
        (8,  18, 1,  5, '2024-H1', 'Outstanding ML model performance improvements',     '2024-06-30'),
        (9,  12, 1,  4, '2024-H1', 'Infrastructure reliability at 99.9% uptime',       '2024-06-30'),
        (10, 14, 6,  4, '2024-H1', 'Financial reporting automation saved 200hrs/month','2024-06-30'),
        (11, 7,  1,  5, '2024-H2', 'Led successful Mobile App architecture',            '2024-12-31'),
        (12, 16, 3,  5, '2024-H2', 'Largest enterprise deal in company history',        '2024-12-31'),
        (13, 18, 1,  5, '2024-H2', 'Deployed production ML pipeline',                  '2024-12-31'),
        (14, 10, 3,  4, '2024-H2', 'Excellent growth, closed 5 new accounts',          '2024-12-31'),
        (15, 20, 1,  4, '2024-H2', 'Mobile app frontend delivered on schedule',        '2024-12-31'),
    ])

    conn.commit()
    conn.close()
    print(f"Database created: {DB_PATH}")
    print("   6 tables | 20 employees | 30 sales | 8 projects | 25 assignments | 15 reviews")

if __name__ == "__main__":
    create_database()
