# init_db.py — создаёт базу hotel.db из create_hotel.sql
import sqlite3, os

BASE = os.path.dirname(os.path.abspath(__file__))

def main():
    db_path = os.path.join(BASE, 'hotel.db')
    if os.path.exists(db_path):
        os.remove(db_path)  # пересоздаём с нуля
    con = sqlite3.connect(db_path)
    with open(os.path.join(BASE, 'create_hotel.sql'), encoding='utf-8') as f:
        con.executescript(f.read())
    con.commit()
    cur = con.execute('SELECT COUNT(*) FROM rooms')
    print('База hotel.db создана. Номеров в справочнике:', cur.fetchone()[0])
    con.close()

if __name__ == '__main__':
    main()
