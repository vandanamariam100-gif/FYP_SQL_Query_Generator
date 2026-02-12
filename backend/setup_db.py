import sqlite3
conn = sqlite3.connect('employee_db.sqlite')
cursor = conn.cursor()
# Creating the table exactly as she requested
cursor.execute("""
CREATE TABLE IF NOT EXISTS Employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT, Age INTEGER, Salary INTEGER, 
    City TEXT, Department TEXT, Joining_Date TEXT
);""")
# Adding her test data
cursor.execute("INSERT INTO Employees (Name, Age, Salary, City, Department) VALUES ('Ali Khan', 25, 50000, 'Lahore', 'IT')")
conn.commit()
conn.close()
print("Database 'employee_db.sqlite' is ready!")