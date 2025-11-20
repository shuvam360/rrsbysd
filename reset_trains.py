"""
Utility script to reset and add dummy trains to the database
Run this script to populate the database with sample trains
"""
import sqlite3

DB_NAME = "railway.db"

def reset_and_add_dummy_trains():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Clear existing trains
    c.execute("DELETE FROM trains")
    
    from datetime import datetime, timedelta
    # Generate dates for next 7 days
    base_date = datetime.now()
    
    # Add dummy trains
    dummy_trains = [
        ('TR001', 'Rajdhani Express', 150, 150, (base_date + timedelta(days=1)).strftime('%Y-%m-%d'), '08:00'),
        ('TR002', 'Shatabdi Express', 120, 120, (base_date + timedelta(days=1)).strftime('%Y-%m-%d'), '09:30'),
        ('TR003', 'Duronto Express', 200, 200, (base_date + timedelta(days=2)).strftime('%Y-%m-%d'), '10:15'),
        ('TR004', 'Garib Rath', 180, 180, (base_date + timedelta(days=2)).strftime('%Y-%m-%d'), '14:00'),
        ('TR005', 'Gatimaan Express', 100, 100, (base_date + timedelta(days=3)).strftime('%Y-%m-%d'), '06:00'),
        ('TR006', 'Tejas Express', 110, 110, (base_date + timedelta(days=3)).strftime('%Y-%m-%d'), '11:30'),
        ('TR007', 'Humsafar Express', 170, 170, (base_date + timedelta(days=4)).strftime('%Y-%m-%d'), '16:45'),
        ('TR008', 'Vande Bharat Express', 90, 90, (base_date + timedelta(days=4)).strftime('%Y-%m-%d'), '07:20'),
        ('TR009', 'Intercity Express', 140, 140, (base_date + timedelta(days=5)).strftime('%Y-%m-%d'), '13:15'),
        ('TR010', 'Superfast Express', 160, 160, (base_date + timedelta(days=5)).strftime('%Y-%m-%d'), '18:30')
    ]
    
    c.executemany("INSERT INTO trains (number, name, seats, available, date, time) VALUES (?, ?, ?, ?, ?, ?)", dummy_trains)
    conn.commit()
    conn.close()
    
    print("✅ Successfully reset and added 10 dummy trains!")
    print("\nTrain List:")
    for train in dummy_trains:
        print(f"  {train[0]} - {train[1]} ({train[2]} seats) - Date: {train[4]} Time: {train[5]}")

if __name__ == "__main__":
    reset_and_add_dummy_trains()

