# Panduan pengerjaan dan pengumpulan tugas 4

Folder kerja akhir: `D:\REWORK\Individual Assignment 4\it-helpdesk-assignment`.
Folder `app`, `data`, README, dan Dockerfile di luar folder proyek akhir adalah starter asli. Gunakan isi folder proyek akhir untuk upload.

## Tahapan dan hasil

1. **Memahami tugas dan data.** Baca use case helpdesk, pisahkan FAQ dengan tiket. Hasil: 31 FAQ dan 15 tiket, serta checklist rubrik di `documentation/rubric-checklist.md`.
2. **Merancang alur.** Query divalidasi, diarahkan oleh router ke RAG/tool, lalu dikembalikan sebagai JSON. Hasil: `documentation/workflow.png` dan diagram Mermaid README.
3. **Membangun RAG.** Embedding FAQ memakai Gemini, simpan FAISS, lakukan pencarian top-3, susun prompt Persona/Task/Context/Format, dan panggil Gemini untuk jawaban sesuai konteks. Hasil: `app/rag.py`, folder `artifacts`, serta rekaman API asli di `documentation/llm_responses.json`.
4. **Membangun tool dan router.** Ekstraksi satu ID tiket, lookup exact ke CSV, dan tangani tiket hilang/ID ambigu. Hasil: `app/tools.py`, `app/router.py`.
5. **Menyediakan API.** FastAPI `POST /ask`, validasi input, respons `status/intent/data`, startup index sekali, dan penanganan error. Hasil: `app/main.py`.
6. **Menguji.** 10 skenario endpoint, 13 regression test, serta 9 skenario HTTP lokal sudah lulus. Hasil lengkap di `documentation`. Tiga pertanyaan FAQ pada tes live memakai Gemini nyata.
7. **Menjalankan Docker.** Selesai: image berhasil di-build, container berjalan dengan API key dari environment, dan 9/9 skenario HTTP dari host ke container lulus. Tiga pertanyaan FAQ memakai panggilan Gemini baru. Bukti build, runtime, hasil HTTP, dan ID image/container berada di `documentation/docker-live-*`; penjelasan ada di `documentation/docker-report.md`.
8. **Mengumpulkan.** Unggah seluruh isi proyek ke repository baru setelah syarat Docker terpenuhi.

## Langkah menggunakan hasilnya

1. Buka folder akhir di File Explorer.
2. Baca README dari bagian 5 untuk menjalankan API. Virtual environment `.venv` sudah dibuat lokal; tidak perlu upload folder itu.
3. Untuk jawaban baru gunakan mode live dan API key sendiri pada `.env`. File template `.env.example` sengaja tidak berisi key.
4. Uji Swagger di `http://127.0.0.1:8000/docs`.
5. Pengujian Docker sudah lulus. Untuk mengulang, jalankan Docker Desktop lalu ikuti README bagian 6.
6. Baca `documentation/testing-report.md` untuk memahami hasil dan batas pengujiannya.

## Upload ke GitHub

1. Login GitHub → **New repository**.
2. Isi nama `assignment-helpdesk-agent-naufal-ahmad-c24`.
3. Description: `IT Helpdesk Assistant menggunakan Gemini RAG, FAISS, ticket lookup, FastAPI, dan Docker — Naufal Ahmad-C24`.
4. Pilih **Public**. Biarkan opsi menambahkan README/.gitignore otomatis tidak dicentang karena proyek sudah menyediakannya.
5. Pilih **Create repository** → **uploading an existing file**.
6. Dari folder akhir, pilih folder `app`, `data`, `artifacts`, `documentation`, `scripts`, `tests` dan file `Dockerfile`, `requirements.txt`, `README.md`, `PANDUAN_PEMULA.md`. Pertahankan struktur folder ketika drag-and-drop.
7. Unggah juga `.gitignore`, `.dockerignore`, `.env.example`. Jika browser menyebut file tersembunyi, gunakan **Add file → Create new file**, ketik nama persis, salin seluruh isi file lokal yang sesuai, lalu commit. `.env.example` boleh diunggah karena key kosong. `.env` asli tidak boleh.
8. Commit message: `Complete IT helpdesk RAG agent, API, tests, and Docker setup`.
9. Pada halaman utama repo pastikan README tampil, gambar workflow terlihat, folder `artifacts` ada, dan source bisa dibuka. Pastikan bukti `docker-live-test-results.json`, log, dan verification JSON telah ditambahkan setelah pengujian Docker berhasil.
10. Buka repository dari jendela browser tanpa login untuk memeriksa akses mentor. Salin URL repository utama, lalu tempel pada submission tugas 4 dan klik Submit/Turn in sesuai portal.

Jangan upload ZIP sebagai satu-satunya isi repo. Jika memakai ZIP paket, ekstrak dahulu kemudian unggah isi foldernya. Jangan upload `.venv`, `.env`, atau `__pycache__`. Jumlah file yang terunggah bisa lebih banyak dari jumlah folder yang dipilih, karena GitHub menghitung seluruh file di dalamnya.
