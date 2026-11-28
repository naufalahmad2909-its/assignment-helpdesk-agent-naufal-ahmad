"""Exercise a running HTTP service; save actual responses, not expected fixtures."""
import argparse,json,time,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone

def verify(base_url,output,environment):
    cases=[
        ("Berapa jatah cuti tahunan karyawan tetap?","faq","success",200,"12"),
        ("Bagaimana cara reset password VPN perusahaan?","faq","success",200,"FAQ 8"),
        ("Cek status TICKET-0002","ticket_status","success",200,"Diproses"),
        ("Cek status TICKET-9999","ticket_status","not_found",200,"tidak ditemukan"),
        ("Bagaimana cuaca besok?","unknown","clarification_needed",200,"jelaskan"),
        ("Cek status tiket saya","ticket_status","clarification_needed",200,"tepat satu"),
        ("Cek TICKET-0001 dan TICKET-0002","ticket_status","clarification_needed",200,"tepat satu"),
        ("Bagaimana cara mendapatkan akses ke sistem internal baru?","faq","success",200,"FAQ 10"),
        ("   ","unknown","error",422,"Input")]
    records=[]
    for q,intent,status,expected_http,text in cases:
        start=time.perf_counter()
        req=urllib.request.Request(base_url.rstrip('/')+'/ask',data=json.dumps({'query':q}).encode(),headers={'Content-Type':'application/json'},method='POST')
        try:
            response=urllib.request.urlopen(req,timeout=180)
        except urllib.error.HTTPError as error:
            response=error
        with response:
            code=response.code
            body=json.loads(response.read())
        ok=code==expected_http and body['intent']==intent and body['status']==status and text.lower() in body['data'].lower()
        records.append({'query':q,'http_status':code,'response':body,'expected':{'http_status':expected_http,'intent':intent,'status':status,'contains':text},'passed':ok,'elapsed_seconds':round(time.perf_counter()-start,3)})
        print(intent,code,'PASS' if ok else 'FAIL',flush=True)
    report={'created_at_utc':datetime.now(timezone.utc).isoformat(),'environment':environment,'base_url':base_url,'transport':'real HTTP request from outside service process','total':len(records),'passed':sum(x['passed'] for x in records),'cases':records}
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    if report['passed']!=report['total']: raise SystemExit('Some HTTP cases failed.')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--base-url',default='http://127.0.0.1:8000')
    p.add_argument('--output',default='documentation/http-test-results.json')
    p.add_argument('--environment',default='local-http')
    a=p.parse_args(); verify(a.base_url,a.output,a.environment)
