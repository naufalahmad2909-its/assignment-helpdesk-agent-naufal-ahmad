# Hasil pengujian tugas 4

## Ringkasan bukti

- 10/10 skenario `/ask` melalui FastAPI TestClient (ASGI) lulus.
- S01/S02/S08: real Gemini query embedding dan real Gemini answer generation. Sumber rekaman: `llm_responses.json` (response ID, model version, penggunaan token, timestamp UTC, prompt, respons mentah) dan `../artifacts/*metadata*.json`.
- 13/13 regression test lulus menggunakan cache asli dalam mode replay tanpa key.
- 9/9 skenario tambahan lulus melalui HTTP Uvicorn dari proses host lain, dengan mode replay tanpa key. Ini menguji integrasi server dan jaringan lokal.
- **Docker build/run sudah berhasil.** Linux container berjalan pada Docker Desktop/WSL2. Sebanyak 9/9 skenario HTTP host ke container lulus pada port 18004 dalam mode live. Tiga pertanyaan FAQ menghasilkan response ID Gemini baru. Bukti terpisah dari HTTP Uvicorn lokal tersedia di `docker-live-*` dan `docker-report.md`.

## Skenario endpoint

| ID | Pertanyaan / kondisi | Intent | HTTP / status | Hasil |
|---|---|---|---|---|
| S01 | Berapa jatah cuti tahunan karyawan tetap? | faq | 200 / success | Lulus |
| S02 | Bagaimana cara reset password VPN perusahaan? | faq | 200 / success | Lulus |
| S03 | Cek status TICKET-0002 | ticket_status | 200 / success | Lulus |
| S04 | Cek status TICKET-9999 | ticket_status | 200 / not_found | Lulus |
| S05 | Bagaimana cuaca besok? | unknown | 200 / clarification_needed | Lulus |
| S06 | Cek status tiket saya | ticket_status | 200 / clarification_needed | Lulus |
| S07 | Cek TICKET-0001 dan TICKET-0002 | ticket_status | 200 / clarification_needed | Lulus |
| S08 | Bagaimana cara mendapatkan akses ke sistem internal baru? | faq | 200 / success | Lulus |
| S09 |     | unknown | 422 / error | Lulus |
| S10 | Bagaimana cara reset password VPN perusahaan? (simulasi LLM gagal) | unknown | 503 / error | Lulus |

## Observasi

- S01 mengambil FAQ 1 pada rank pertama dan jawaban memuat jatah cuti 12 hari. S02 mengambil FAQ 8 pada rank pertama dan menjelaskan reset VPN melalui self-service IT. S08 mengambil FAQ 10 dan menjelaskan persetujuan atasan. ID referensi pada respons sesuai konteks retrieval.
- S03 mengembalikan status **Diproses** sesuai CSV untuk TICKET-0002, tanpa panggilan LLM. S04 menghasilkan `not_found`, aplikasi tetap berjalan.
- S05 di luar cakupan meminta klarifikasi. S06/S07 tidak menebak ID tiket.
- S09 input kosong menghasilkan HTTP 422. S10 memakai fault injection, menghasilkan HTTP 503 generik tanpa membocorkan error/key. Ini bukan outage provider yang nyata.
- Hasil tiga contoh FAQ ditinjau terhadap FAQ sumber. Jumlah contoh terbatas; tidak cukup untuk menyatakan akurasi umum 100%.
- Pengujian Docker dijalankan dengan `scripts/test_docker.ps1 -Mode live` dan berhasil. Key diteruskan dari environment host saat runtime, tidak disalin ke image. Container sementara dihentikan dan dihapus setelah pengujian; image lokal tetap tersedia untuk mengulang demo.

## File bukti

- `api_test_results.json`: query, expected result, HTTP, respons aktual, retrieval dan timing ASGI.
- `http-test-results.json`: respons aktual dari HTTP Uvicorn lokal (mode replay).
- `unit-test-results.txt`: log 13 regression test.
- `local-server-log.txt`: log proses Uvicorn lokal untuk smoke test.
- `llm_responses.json`: rekaman respons Gemini nyata, tidak berisi API key.
- `../artifacts/embedding_metadata.json`: provenance 31 document embedding asli.
- `../artifacts/index_manifest.json`: hash dan jumlah vektor FAISS.

## Pengujian Docker aktual

Lihat [docker-report.md](docker-report.md) untuk hasil sembilan skenario, identitas lingkungan, serta tautan log build/runtime dan rekaman respons Gemini dari dalam container.
