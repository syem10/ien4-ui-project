"""Validation and formatting helpers (kept separate from the GUI)."""
from datetime import datetime

CATEGORIES = ['Salary','Wolt','Bolt Food','Other Income','Fuel','Food','Groceries','Car Maintenance','Transport','Shopping','Bills','Entertainment','Health','Other Expense']
CURRENCIES = {'EUR':'€','USD':'$','GBP':'£','BDT':'৳'}

def validate_transaction(kind, amount_text, category, date_text):
    errors={}
    if kind not in ('Income','Expense'): errors['kind']='Choose Income or Expense.'
    try:
        amount=float(amount_text.replace(',','.'))
        if amount <= 0: errors['amount']='Amount must be greater than zero.'
    except (ValueError, AttributeError):
        errors['amount']='Enter a valid number, for example 12.50.'
        amount=0
    if not category.strip(): errors['category']='Please select a category.'
    try: datetime.strptime(date_text,'%Y-%m-%d')
    except (ValueError, TypeError): errors['date']='Use date format YYYY-MM-DD (e.g. 2026-12-04).'
    return errors, amount

def money(value, currency='EUR'):
    symbol=CURRENCIES.get(currency,'€')
    return f"{symbol}{value:,.2f}"
