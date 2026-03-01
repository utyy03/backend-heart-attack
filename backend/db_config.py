import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="heart_risk_db"
)

cursor = db.cursor()
print("Database connected successfully!")
