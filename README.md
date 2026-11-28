# IT Helpdesk Assistant — Naufal Ahmad-C24

Backend helpdesk yang menjawab informasi internal melalui Retrieval-Augmented Generation (RAG) dan mengecek status tiket melalui lookup CSV. Router keyword memilih jalur; model Gemini menyusun jawaban FAQ dari konteks FAISS.

**Status verifikasi:** 10/10 skenario endpoint lulus, 13/13 regression test lulus, 9/9 skenario HTTP Uvicorn lulus, dan **9/9 skenario HTTP dari luar container Docker lulus dalam mode live**. Image berhasil dibangun dan dijalankan dengan API key dari environment. Tiga jawaban FAQ di dalam container memakai panggilan Gemini baru, bukan replay. Lihat [bukti pengujian Docker](documentation/docker-report.md).

## 1. Tujuan dan data

- Assignment 4: End-to-End RAG & AI Agent Development.
- Peserta: **Naufal Ahmad-C24**.
- Repository: `assignment-helpdesk-agent-naufal-ahmad-c24` (public agar mentor dapat mengakses).
- Knowledge base: 31 FAQ, 6 kategori; kolom `faq_id, category, question, answer`.
- Data tool: 15 tiket mock; kolom `ticket_id, employee_name, category, subject, status, last_update`.
- Kedua CSV disalin tanpa mengubah isinya. Kebijakan dalam jawaban mengikuti dataset studi kasus.

## 2. Desain workflow dan kriteria intent

![Diagram alur helpdesk](documentation/workflow.png)

```mermaid
flowchart TD
    A[POST /ask: query] --> B{Validasi input}
    B -->|Tidak valid| C[HTTP 422: error]
    B -->|Valid| D{Router keyword}
    D -->|ID tiket atau permintaan cek status tiket| E[Ekstraksi tepat satu TICKET-XXXX]
    E -->|ID kurang atau lebih dari satu| F[clarification_needed]
    E -->|ID valid| G[Exact lookup CSV tiket]
    G --> H[success atau not_found]
    D -->|Kata domain FAQ| I[Gemini query embedding]
    I --> J[FAISS cosine top-3 FAQ]
    J --> K[Prompt Persona Task Context Format]
    K --> L[Gemini dan validasi referensi FAQ]
    L --> M[success atau HTTP 503 error]
    D -->|Tidak dikenal| N[unknown: minta klarifikasi]
```

Prioritas router:

1. Adanya ID `TICKET-` diikuti tepat 4 digit, atau kata `tiket` bersama kata `status/cek/lacak/progres/progress` → `ticket_status`.
2. Kata domain seperti `cuti`, `VPN`, `password`, `akses`, `laptop`, `gaji`, atau `onboarding` → `faq`.
3. Selain itu → `unknown`, meminta penjelasan tanpa mengarang jawaban.

Router menggunakan baseline keyword yang diizinkan brief. Contoh: pertanyaan prosedur pengajuan akses tetap ke FAQ; `Cek status TICKET-0002` ke tool. Tepat satu ID diperlukan. Lookup tiket tidak melewati LLM dan tidak mengubah tiket.

## 3. Implementasi RAG dan tool

- Embedding: `gemini-embedding-2`, dimensi 768, melalui API nyata. Satu dokumen berisi pertanyaan dan jawaban FAQ.
- Prefix dokumen: `title: {question} | text: {content}`; query: `task: question answering | query: {query}`.
- Vektor float32 dinormalisasi L2; FAISS `IndexFlatIP` mengembalikan cosine similarity, `top_k=3`.
- Metadata menjaga pemetaan posisi vektor ke `faq_id`; SHA-256 memeriksa kecocokan CSV, vektor, index, dan mapping.
- Index dimuat sekali saat startup dengan FastAPI lifespan. Artefak yang disertakan berasal dari 31 embedding Gemini asli.
- Generasi: `gemini-3.5-flash-lite`, temperature 0.2, output JSON terstruktur. Prompt memuat **Persona / Task / Context / Format**, meminta konteks saja dan mengakui informasi yang tidak tersedia. Contoh lengkap: [prompt-example.txt](documentation/prompt-example.txt).
- Respons internal divalidasi: format JSON, status, jawaban tidak kosong, ID sumber harus berasal dari hasil retrieval. Ini memeriksa struktur dan referensi, bukan menjamin seluruh isi bebas kesalahan.
- Tool mengambil `subject`, `status`, dan `last_update` dari ID tiket exact dan case-insensitive. Nama karyawan tidak dimasukkan ke respons API.
- Mode default `live`: embedding query dan jawaban LLM dipanggil lagi untuk setiap pertanyaan FAQ. Rekaman API disimpan untuk audit/pengujian.
- Mode `replay`: hanya memakai query/jawaban API yang sudah direkam dengan identitas prompt/model sama. Tidak memanggil provider; query FAQ baru yang belum ada dalam cache menghasilkan HTTP 503. Mode ini untuk demo offline/regression, bukan generasi baru.

## 4. Struktur repository

```text
app/                    # main.py, router.py, rag.py, tools.py
data/                   # CSV asli FAQ dan tiket mock
artifacts/              # vektor Gemini, FAISS index, mapping, metadata
documentation/          # diagram, prompt, respons API asli, laporan pengujian
scripts/                # evaluasi endpoint, HTTP verification, Docker test
tests/                  # regression test offline
.env.example            # template key kosong
.gitignore
.dockerignore
Dockerfile
requirements.txt
README.md
PANDUAN_PEMULA.md
```

## 5. Menjalankan lokal — Windows PowerShell

Gunakan Python **3.13**. Di folder repository:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Isi key milik sendiri di `.env`:

```dotenv
GEMINI_API_KEY=isi_key_anda_di_sini
RAG_MODE=live
```

Jangan upload `.env` atau API key. Key dibaca dari environment variables; `python-dotenv` membantu memuat `.env` untuk lokal. Jika key sudah ada pada environment, nilainya diprioritaskan.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Buka [Swagger UI](http://127.0.0.1:8000/docs), pilih `POST /ask` → **Try it out**, lalu kirim:

```json
{"query":"Bagaimana cara reset password VPN perusahaan?"}
```

Atau dari PowerShell lain:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/ask -Method Post -ContentType 'application/json' -Body '{"query":"Cek status TICKET-0002"}'
```

Contoh output:

```json
{
  "status": "success",
  "intent": "ticket_status",
  "data": "TICKET-0002: Permintaan akses Google Analytics. Status: Diproses. Pembaruan terakhir: 2026-08-25."
}
```

`GET /health` mengembalikan status dan jumlah 31 vektor. `query` wajib string tidak kosong, maksimum 2000 karakter. Respons `/ask` selalu memuat `status`, `intent`, `data`. HTTP 200 untuk hasil bisnis, termasuk `not_found` dan `clarification_needed`; HTTP 422 untuk input tidak valid; HTTP 503 untuk kegagalan dependency/LLM atau cache replay tidak tersedia. Kegagalan inisialisasi index menghentikan startup, bukan memberikan health palsu.

Demo tanpa key (hanya pertanyaan yang tercatat dalam pengujian):

```powershell
$env:RAG_MODE='replay'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## 6. Menjalankan dan menguji Docker — WAJIB sebelum submission

**Sudah diverifikasi pada PC pengerjaan:** Docker Desktop dengan Linux containers (WSL2), build image berhasil, container berjalan, dan 9/9 skenario HTTP host ke container lulus. Bukti aktual ada di [laporan Docker](documentation/docker-report.md). Untuk mengulang pada komputer lain, pasang Docker Desktop dan pastikan `docker info` berhasil. Gunakan `.env` seperti bagian lokal atau environment `GEMINI_API_KEY`. Tidak perlu cloud deployment atau Docker Compose.

```powershell
docker build -t helpdesk-assignment:local .
docker run --rm --name helpdesk-demo -p 127.0.0.1:8000:8000 --env-file .env -e RAG_MODE=live helpdesk-assignment:local
```

Buka `http://127.0.0.1:8000/docs` dari browser host. Untuk menjalankan seluruh 9 skenario HTTP dari luar container secara otomatis, hentikan demo tadi, lalu jalankan dari root repository:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/test_docker.ps1 -Mode live
```

Skrip membangun image, menjalankan container dengan key dari `.env` atau environment host, memeriksa health dari host melalui port 18004, menguji `/ask`, menyimpan hasil HTTP, log build/runtime, metadata image/container, dan rekaman respons Gemini baru di `documentation/docker-live-*`. Container sementara milik skrip dihapus setelah tes. Skrip tidak mencetak key dan tidak menghapus image atau container lain.

Tambahan uji cache tanpa key:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/test_docker.ps1 -Mode replay
```

Mode replay berguna untuk uji kemasan, tetapi selesaikan mode live juga agar integrasi key dan panggilan Gemini di dalam container teruji. Sesudah berhasil, commit bukti JSON/log tersebut dan perbarui status verifikasi README/checklist. **Jangan mengganti status Docker menjadi lulus sebelum perintah benar-benar berhasil.** Image menjalankan Uvicorn pada `0.0.0.0:8000` sebagai UID non-root; `.env` tidak disalin ke image.

## 7. Hasil pengujian dan cara mengulang

Lihat [laporan pengujian](documentation/testing-report.md), [hasil endpoint lengkap](documentation/api_test_results.json), [bukti HTTP lokal](documentation/http-test-results.json), dan [hasil regression test](documentation/unit-test-results.txt).

```powershell
# Offline: 13 test menggunakan hasil Gemini yang telah direkam
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Live: 10 skenario ASGI, mencakup 3 panggilan Gemini dan 1 fault injection
# Butuh GEMINI_API_KEY atau .env; mengubah bukti tes/rekaman API
.\.venv\Scripts\python.exe scripts/evaluate_api.py

# Dengan server lokal sudah menyala: 9 skenario HTTP nyata
.\.venv\Scripts\python.exe scripts/verify_http.py --base-url http://127.0.0.1:8000
```

`scripts/evaluate_api.py` memakai TestClient, bukan container. Kasus S10 sengaja memicu error dengan mock untuk menguji penanganan kegagalan; bukan bukti provider mengalami gangguan. Hasil pengujian adalah contoh terbatas, bukan akurasi pada semua kemungkinan pertanyaan.

## 8. Keterbatasan

- Baseline keyword dapat melewatkan sinonim/bahasa lain. Query multi-intent dengan ID tiket diprioritaskan ke tool.
- Data tiket statis dan mock, bukan integrasi ticketing produksi. Endpoint belum memiliki autentikasi pengguna.
- FAQ yang tidak mendukung jawaban harus diakui oleh model. Belum ada ambang similarity yang dikalibrasi; top-3 dan instruksi prompt tidak menjamin seluruh respons benar.
- Gemini memerlukan koneksi, key yang valid, model tersedia, serta kuota; pemakaian live mengikuti kuota/biaya akun. Tidak ada jawaban sintetis pengganti saat provider gagal.
- Cache JSON dan lock dirancang untuk **satu worker**. Untuk multi-worker/multi-instance diperlukan penyimpanan cache yang terkoordinasi.
- Jika CSV/model/dimensi diubah, index dan cache terkait perlu dibangun ulang, bukan menonaktifkan validasi hash.
- Hasil Docker diverifikasi pada Linux containers/amd64 dengan WSL2. Lingkungan/arsitektur lain tetap perlu mengulang tes; lihat bagian 6 dan [checklist rubrik](documentation/rubric-checklist.md).

## 9. Pengumpulan

Ikuti [PANDUAN_PEMULA.md](PANDUAN_PEMULA.md). Unggah **isi folder proyek**, termasuk folder data/artifacts/documentation dan file konfigurasi, ke repo public `assignment-helpdesk-agent-naufal-ahmad-c24`. Jangan unggah `.venv`, `.env`, `__pycache__`, atau folder proyek sebagai lapisan tambahan. Bukti Docker sudah disertakan. Kumpulkan satu URL repository pada portal submission tugas 4.

## Referensi implementasi

- [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/)
- [Google Gemini embedding models](https://ai.google.dev/gemini-api/docs/embeddings)
- [Docker build best practices](https://docs.docker.com/build/building/best-practices/)
- [Instalasi Docker Desktop di Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
