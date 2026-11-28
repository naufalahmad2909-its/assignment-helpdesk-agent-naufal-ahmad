# Bukti pengujian Docker — tugas 4

Image berhasil dibangun dari Dockerfile proyek, container dijalankan dengan key dari environment host, dan endpoint diuji melalui HTTP dari Windows host ke port 18004 container. **9/9 skenario lulus dalam mode live.**

- Waktu verifikasi (UTC): `2026-11-28T16:31:30.8021730Z`.
- Lingkungan: Docker Desktop 4.100.1 (247138); engine 29.9.3; Linux/amd64, backend WSL2.
- Image: `sha256:7ee46248dfecd942588915491655d5935ef4033b2ee154444abf862cc3782e16`.
- Container pengujian: `800d95c243c9992b1fab0d407fc00fda04edfe91b15d42b11b60ffafc1aa9c0e`.
- Proses aplikasi: Uvicorn `0.0.0.0:8000`, UID non-root 10001.
- Akses pengujian host: `http://127.0.0.1:18004/ask` (port mapping host 18004 → container 8000).
- Tiga panggilan Gemini baru menghasilkan response ID yang berbeda dari cache pengujian lokal sebelumnya. Key tidak dicantumkan dalam source, log bukti, metadata image, atau paket ZIP.

## Skenario dan hasil aktual

| Query | Intent | HTTP / status | Hasil |
|---|---|---|---|
| Berapa jatah cuti tahunan karyawan tetap? | faq | 200 / success | Lulus |
| Bagaimana cara reset password VPN perusahaan? | faq | 200 / success | Lulus |
| Cek status TICKET-0002 | ticket_status | 200 / success | Lulus |
| Cek status TICKET-9999 | ticket_status | 200 / not_found | Lulus |
| Bagaimana cuaca besok? | unknown | 200 / clarification_needed | Lulus |
| Cek status tiket saya | ticket_status | 200 / clarification_needed | Lulus |
| Cek TICKET-0001 dan TICKET-0002 | ticket_status | 200 / clarification_needed | Lulus |
| Bagaimana cara mendapatkan akses ke sistem internal baru? | faq | 200 / success | Lulus |
| (input kosong) | unknown | 422 / error | Lulus |

## Bukti yang dapat diperiksa

- [Log build image](docker-live-build-log.txt): tahapan base image, instalasi dependency, penyalinan source, dan keberhasilan export image.
- [Hasil HTTP dari luar container](docker-live-test-results.json): input, expected result, HTTP status, respons aktual, timing, dan passed/failed.
- [Log aplikasi di container](docker-live-logs.txt): startup Uvicorn dan permintaan HTTP.
- [Identitas pengujian](docker-live-verification.json): timestamp, ID image/container, mode live, status build/run/external HTTP.
- [Rekaman Gemini dari container](docker-live-llm-responses.json): prompt, response ID, model version, timestamp, penggunaan token, dan respons mentah dari tiga pertanyaan FAQ.
- [Lingkungan Docker](docker-environment.json): versi engine, OS/arsitektur, UID dan ringkasan pemeriksaan key pada metadata image.

## Cara mengulang

Jalankan Docker Desktop. Siapkan `GEMINI_API_KEY` pada environment host atau `.env` lokal. Dari root repository jalankan:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/test_docker.ps1 -Mode live
```

Skrip membuat container sementara, menguji endpoint dari host, menyimpan bukti aktual, kemudian menghentikan dan menghapus container pengujiannya. Image `helpdesk-assignment:local` tetap tersedia. Log disimpan untuk menggantikan kebutuhan mempertahankan container tetap menyala saat pengumpulan. Screenshot merupakan pendukung opsional; laporan ini berasal dari eksekusi nyata.

Pengujian ini memverifikasi skenario assignment, bukan jaminan akurasi semua pertanyaan atau kesiapan produksi. Cloud deployment dan Docker Compose tidak diperlukan.
