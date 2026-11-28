"""Tool lookup exact pada data mock; bukan semantic retrieval atau aksi perubahan."""
from pathlib import Path
from functools import lru_cache
import pandas as pd

PATH=Path(__file__).resolve().parents[1]/"data/mock_tickets.csv"

@lru_cache(maxsize=1)
def tickets():
    df=pd.read_csv(PATH)
    if df.isna().any().any() or not df.ticket_id.is_unique:
        raise ValueError("Data tiket tidak valid.")
    return df

def get_ticket_status(ticket_id):
    found=tickets().loc[lambda d:d.ticket_id==ticket_id.upper()]
    if found.empty:
        return f"Tiket {ticket_id} tidak ditemukan pada data mock. Periksa ID tiket Anda."
    row=found.iloc[0]
    return f"{row.ticket_id}: {row.subject}. Status: {row.status}. Pembaruan terakhir: {row.last_update}."
