import sqlite3
from flask import Flask, render_template, redirect, url_for

app = Flask(__name__)
DB_NAME = "real_estate.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS units (unit_code TEXT PRIMARY KEY, area REAL, rating INTEGER)''')
    units_data = [('R-B1-F6-A1', 230, 3), ('R-B1-F6-A2', 171, 2), ('R-B1-F6-A3', 198, 2), ('R-B1-F6-A4', 231, 4),
                  ('R-B1-F11-A1', 230, 3), ('R-B2-F6-A1', 220, 5), ('R-B3-F6-A1', 165, 5), ('R-B3-F11-A8', 146, 3)]
    cursor.executemany('INSERT OR IGNORE INTO units VALUES (?,?,?)', units_data)
    conn.commit(); conn.close()

# السطرين دول بيخلوا الصفحة الرئيسية تفتح صفحة العملاء تلقائياً
@app.route('/')
def index():
    return redirect(url_for('customers'))

@app.route('/customers')
def customers():
    conn = sqlite3.connect(DB_NAME)
    units = conn.execute("SELECT unit_code FROM units").fetchall()
    conn.close()
    return render_template('customers.html', units=units)

@app.route('/unit/<unit_code>')
def unit(unit_code):
    conn = sqlite3.connect(DB_NAME)
    data = conn.execute("SELECT area, rating FROM units WHERE unit_code=?", (unit_code,)).fetchone()
    conn.close()
    if not data: return "الوحدة غير موجودة"
    price = data[0] * {1: 21500, 2: 22500, 3: 23500, 4: 24000, 5: 25000}.get(data[1], 0)
    
    systems = [
        {'name': 'النظام 1', 'down': 0.20, 'years': 4, 'disc': 0.00},
        {'name': 'النظام 2', 'down': 0.30, 'years': 5, 'disc': 0.00},
        {'name': 'النظام 3', 'down': 0.40, 'years': 4, 'disc': 0.10},
        {'name': 'النظام 4', 'down': 0.40, 'years': 3, 'disc': 0.15}
    ]
    results = []
    for s in systems:
        after = price * (1 - s['disc'])
        down_p = after * s['down']
        install = (after - down_p) / (s['years'] * 4) 
        results.append({'name': s['name'], 'after': after, 'down': down_p, 'install': install})
        
    return render_template('unit.html', unit_code=unit_code, total=price, results=results)

if __name__ == '__main__': init_db(); app.run(debug=True)