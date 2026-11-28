import os,sys,time,json
from pathlib import Path
from unittest.mock import AsyncMock,patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ['RAG_MODE']='live'
from fastapi.testclient import TestClient
from app.main import app
from app import rag

cases=[
 ('S01','Berapa jatah cuti tahunan karyawan tetap?','faq','success',200,1,'12'),
 ('S02','Bagaimana cara reset password VPN perusahaan?','faq','success',200,8,'self-service'),
 ('S03','Cek status TICKET-0002','ticket_status','success',200,None,'Diproses'),
 ('S04','Cek status TICKET-9999','ticket_status','not_found',200,None,'tidak ditemukan'),
 ('S05','Bagaimana cuaca besok?','unknown','clarification_needed',200,None,'jelaskan'),
 ('S06','Cek status tiket saya','ticket_status','clarification_needed',200,None,'tepat satu'),
 ('S07','Cek TICKET-0001 dan TICKET-0002','ticket_status','clarification_needed',200,None,'tepat satu'),
 ('S08','Bagaimana cara mendapatkan akses ke sistem internal baru?','faq','success',200,10,'persetujuan'),
 ('S09','   ','unknown','error',422,None,'Input'),
]
results=[]
with TestClient(app) as client:
 for name,query,intent,status,http,faq,text in cases:
  start=time.perf_counter()
  response=client.post('/ask',json={'query':query})
  body=response.json()
  ok=response.status_code==http and body['intent']==intent and body['status']==status and text.lower() in body['data'].lower()
  retrieval=rag.semantic_search(query) if faq else []
  if faq: ok=ok and retrieval[0]['faq_id']==faq and f'FAQ {faq}' in body['data']
  results.append({'id':name,'query':query,'expected':{'http_status':http,'intent':intent,'status':status,'top1_faq_id':faq,'contains':text},'http_status':response.status_code,'response':body,'retrieved':retrieval,'elapsed_seconds':round(time.perf_counter()-start,3),'passed':bool(ok),'execution':'real_endpoint_real_gemini' if faq else 'real_endpoint_csv_or_validation'})
  print(name,response.status_code,body['intent'],'PASS' if ok else 'FAIL',flush=True)
 with patch('app.router.answer_from_knowledge_base',new=AsyncMock(side_effect=RuntimeError('injected failure'))):
  response=client.post('/ask',json={'query':'Bagaimana cara reset password VPN perusahaan?'})
  results.append({'id':'S10','query':'Bagaimana cara reset password VPN perusahaan?','expected':{'http_status':503,'status':'error'},'http_status':response.status_code,'response':response.json(),'passed':response.status_code==503 and response.json()['status']=='error','execution':'fault_injection_not_real_provider_outage'})
 profile=rag.load_knowledge_base()[1]
report={'created_at_utc':rag.now(),'transport':'FastAPI TestClient (ASGI), bukan container Docker','mode':'live','llm_model':rag.LLM_MODEL,'embedding_model':rag.EMBED_MODEL,'data_profile':profile,'total':len(results),'passed':sum(x['passed'] for x in results),'cases':results}
rag.save_json(ROOT/'documentation/api_test_results.json',report)
assert report['passed']==report['total'], 'Some endpoint scenarios failed; inspect report.'
print('ALL ENDPOINT SCENARIOS PASSED',flush=True)
