import sqlite3

def create_database():
    # 1. Database file connect (ya create) karein
    conn = sqlite3.connect('employee_db.sqlite')
    cursor = conn.cursor()

    # 2. Purani table hatayein (agar pehle se ho) taaki duplicate data na aaye
    cursor.execute('DROP TABLE IF EXISTS Employees')

    # 3. Nayi Table banayein
    cursor.execute('''
        CREATE TABLE Employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Age INTEGER,
            Department TEXT,
            Salary INTEGER,
            JoinDate TEXT
        )
    ''')

    # 4. Dummy Data Insert karein
    employees = [
        ('Ali', 30, 'HR', 70000, '2020-01-15'),
        ('Sara', 25, 'Engineering', 80000, '2021-03-10'),
        ('Ahmed', 35, 'Engineering', 120000, '2019-11-05'),
        ('Zara', 28, 'Marketing', 65000, '2022-07-20'),
        ('Bilal', 40, 'Finance', 95000, '2018-05-12')
    ]

    cursor.executemany('''
        INSERT INTO Employees (Name, Age, Department, Salary, JoinDate)
        VALUES (?, ?, ?, ?, ?)
    ''', employees)

    # 5. Save aur Close karein
    conn.commit()
    conn.close()
    print("✅ Database 'employee_db.sqlite' successfully created with dummy data!")

if __name__ == "__main__":  # <-- Ye colon (:) zaroori hai
    create_database()