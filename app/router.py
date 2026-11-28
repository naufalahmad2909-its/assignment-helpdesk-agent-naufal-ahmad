"""Router keyword deterministik yang diizinkan brief; alasan dan batasan di README."""
import re
from app.rag import answer_from_knowledge_base
from app.tools import get_ticket_status, tickets

TICKET=re.compile(r"(?<!\w)TICKET-\d{4}(?!\w)",re.I)
DOMAIN=re.compile(r"\b(cuti|absensi|izin|sakit|vpn|password|sandi|email|akses|laptop|perangkat|software|onboarding|gaji|rekening|asuransi|reimbursement|atasan|hybrid|lembur|kerja|slack|workspace|tiket)\b",re.I)

async def detect_intent(query):
    if TICKET.search(query) or ("tiket" in query.lower() and re.search(r"\b(status|cek|lacak|progres|progress)\b",query,re.I)):
        return "ticket_status"
    return "faq" if DOMAIN.search(query) else "unknown"

def extract_ticket_id(query):
    ids=list(dict.fromkeys(x.upper() for x in TICKET.findall(query)))
    if len(ids)!=1:
        raise ValueError("Sebutkan tepat satu ID tiket dengan format TICKET-XXXX, misalnya TICKET-0002.")
    return ids[0]

async def handle_query(query):
    intent=await detect_intent(query)
    if intent=="ticket_status":
        try:
            ticket_id=extract_ticket_id(query)
        except ValueError as error:
            return {"status":"clarification_needed","intent":intent,"data":str(error)}
        found=ticket_id in set(tickets().ticket_id)
        return {"status":"success" if found else "not_found","intent":intent,"data":get_ticket_status(ticket_id)}
    if intent=="faq":
        return {"status":"success","intent":"faq","data":await answer_from_knowledge_base(query)}
    return {"status":"clarification_needed","intent":"unknown","data":"Saya membantu informasi kebijakan internal/IT atau pengecekan status tiket. Mohon jelaskan permintaan Anda."}
