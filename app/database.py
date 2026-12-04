"""SQLite persistence layer for the Personal Expense & Income Tracker."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "expenses.db"

class Database:
    def __init__(self, path=DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        return con

    def initialize(self):
        with self.connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL CHECK(kind IN ('Income','Expense')),
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                tx_date TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                include_report INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            con.execute("""CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY, value TEXT NOT NULL
            )""")
            con.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('currency','EUR')")

    def list_transactions(self, search='', kind='All', category='All', month='All'):
        sql = "SELECT * FROM transactions WHERE 1=1"
        args=[]
        if search.strip():
            q=f"%{search.strip()}%"
            sql += " AND (category LIKE ? OR description LIKE ? OR CAST(amount AS TEXT) LIKE ?)"
            args += [q,q,q]
        if kind != 'All': sql += " AND kind=?"; args.append(kind)
        if category != 'All': sql += " AND category=?"; args.append(category)
        if month != 'All': sql += " AND substr(tx_date,1,7)=?"; args.append(month)
        sql += " ORDER BY tx_date DESC, id DESC"
        with self.connect() as con:
            return con.execute(sql,args).fetchall()

    def get_transaction(self, tx_id):
        with self.connect() as con:
            return con.execute("SELECT * FROM transactions WHERE id=?",(tx_id,)).fetchone()

    def add_transaction(self, data):
        with self.connect() as con:
            cur=con.execute("""INSERT INTO transactions(kind,amount,category,tx_date,description,include_report)
                VALUES(?,?,?,?,?,?)""",(data['kind'],data['amount'],data['category'],data['tx_date'],data['description'],data['include_report']))
            return cur.lastrowid

    def update_transaction(self, tx_id, data):
        with self.connect() as con:
            con.execute("""UPDATE transactions SET kind=?,amount=?,category=?,tx_date=?,description=?,include_report=? WHERE id=?""",
                (data['kind'],data['amount'],data['category'],data['tx_date'],data['description'],data['include_report'],tx_id))

    def delete_transaction(self, tx_id):
        with self.connect() as con:
            con.execute("DELETE FROM transactions WHERE id=?",(tx_id,))

    def totals(self, month=None):
        sql="SELECT kind, SUM(amount) total FROM transactions WHERE include_report=1"
        args=[]
        if month: sql += " AND substr(tx_date,1,7)=?"; args.append(month)
        sql += " GROUP BY kind"
        with self.connect() as con:
            rows=con.execute(sql,args).fetchall()
        values={r['kind']:float(r['total'] or 0) for r in rows}
        income=values.get('Income',0.0); expenses=values.get('Expense',0.0)
        return income,expenses,income-expenses

    def category_totals(self, month, kind='Expense'):
        with self.connect() as con:
            return con.execute("""SELECT category, SUM(amount) total FROM transactions
                WHERE include_report=1 AND kind=? AND substr(tx_date,1,7)=?
                GROUP BY category ORDER BY total DESC""",(kind,month)).fetchall()

    def get_setting(self,key,default=''):
        with self.connect() as con:
            row=con.execute("SELECT value FROM settings WHERE key=?",(key,)).fetchone()
            return row['value'] if row else default

    def set_setting(self,key,value):
        with self.connect() as con:
            con.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,value))

    def months(self):
        with self.connect() as con:
            return [r[0] for r in con.execute("SELECT DISTINCT substr(tx_date,1,7) m FROM transactions ORDER BY m DESC")]
