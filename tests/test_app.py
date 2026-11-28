"""Regression checks run offline using the recorded real Gemini responses."""
import os
os.environ["RAG_MODE"]="replay"
import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app
from app import rag

class HelpdeskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context=TestClient(app)
        cls.client=cls.context.__enter__()
    @classmethod
    def tearDownClass(cls):
        cls.context.__exit__(None,None,None)
    def ask(self,q):
        return self.client.post("/ask",json={"query":q})
    def test_faq_leave_replay(self):
        r=self.ask("Berapa jatah cuti tahunan karyawan tetap?")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["intent"],"faq")
        self.assertIn("12",r.json()["data"])
        self.assertIn("FAQ 1",r.json()["data"])
    def test_faq_vpn_replay(self):
        r=self.ask("Bagaimana cara reset password VPN perusahaan?")
        self.assertEqual(r.json()["status"],"success")
        self.assertIn("FAQ 8",r.json()["data"])
    def test_ticket_exact_and_case_insensitive(self):
        r=self.ask("Cek status ticket-0002")
        self.assertEqual(r.json()["intent"],"ticket_status")
        self.assertIn("Diproses",r.json()["data"])
        self.assertNotIn("Sari",r.json()["data"])
    def test_ticket_not_found_is_not_crash(self):
        r=self.ask("Cek status TICKET-9999")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["status"],"not_found")
    def test_missing_and_multiple_ticket_ids(self):
        for q in ["Cek status tiket saya","Cek TICKET-0001 dan TICKET-0002"]:
            with self.subTest(q=q):
                self.assertEqual(self.ask(q).json()["status"],"clarification_needed")
    def test_reject_partial_id_match(self):
        r=self.ask("Cek status tiket TICKET-00021")
        self.assertEqual(r.json()["status"],"clarification_needed")
    def test_unsupported_query(self):
        self.assertEqual(self.ask("Bagaimana cuaca besok?").json()["intent"],"unknown")
    def test_validation(self):
        for body in [{},{"query":"  "},{"query":42},{"query":"a"*2001}]:
            with self.subTest(body_type=type(body.get("query")).__name__):
                r=self.client.post("/ask",json=body)
                self.assertEqual(r.status_code,422)
                self.assertEqual(set(r.json()),{"status","intent","data"})
    def test_faq_mentions_ticket_still_uses_rag(self):
        r=self.ask("Bagaimana cara mendapatkan akses ke sistem internal baru?")
        self.assertEqual(r.json()["intent"],"faq")
        self.assertIn("FAQ 10",r.json()["data"])
    def test_llm_failure_is_structured(self):
        with patch("app.router.answer_from_knowledge_base",new=AsyncMock(side_effect=RuntimeError("test failure"))):
            r=self.ask("Bagaimana cara reset password VPN perusahaan?")
        self.assertEqual(r.status_code,503)
        self.assertNotIn("test failure",r.text)
        self.assertEqual(r.json()["status"],"error")
    def test_replay_never_calls_provider_for_unseen_query(self):
        with patch("app.rag.get_client",side_effect=AssertionError("Network is forbidden in replay")):
            self.assertEqual(self.ask("Berapa sisa cuti untuk karyawan kontrak baru XYZ?").status_code,503)
    def test_retrieval_and_index_integrity(self):
        for q,faq in [("Berapa jatah cuti tahunan karyawan tetap?",1),("Bagaimana cara reset password VPN perusahaan?",8)]:
            self.assertEqual(rag.semantic_search(q)[0]["faq_id"],faq)
        self.assertEqual(self.client.get("/health").json()["index_vectors"],31)
    def test_llm_cannot_cite_unretrieved_faq(self):
        with self.assertRaises(ValueError):
            rag.validate_answer({"answer":"Invented","source_faq_ids":[9999],"status":"answered"},[{"faq_id":1}])

if __name__=="__main__": unittest.main(verbosity=2)
