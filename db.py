import pyodbc

def get_connection():
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=LAPTOP-JM9SJVV9\SQLEXPRESS08;'
        'DATABASE=OnlineExamDB;'
        'Trusted_Connection=yes;'
    )
    return conn
