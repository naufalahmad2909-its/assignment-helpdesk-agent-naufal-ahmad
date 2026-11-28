# Pemetaan rubrik tugas 4

| Komponen | Bobot | Hasil dan bukti | Status verifikasi |
|---|---:|---|---|
| Desain workflow dan use case | 10% | README, workflow.png, kriteria intent dan prioritas | Tersedia |
| RAG system | 20% | rag.py, 31 embedding asli, FAISS, prompt PTCF, 3 contoh jawaban Gemini | Lulus contoh pengujian |
| Tool call dan router | 20% | tools.py, router.py; tiket valid/hilang, ambigu, intent FAQ | Lulus skenario uji |
| Backend API FastAPI | 20% | main.py, 10 skenario ASGI dan 9 HTTP lokal, 422/503 | Lulus pengujian lokal |
| Docker configuration | 15% | Dockerfile, .env.example, .dockerignore, test_docker.ps1 | **Lulus: build, run, dan 9/9 HTTP host ke container (live)** |
| Testing dan dokumentasi | 15% | 10 skenario beserta observasi, 13 regression test, README dan panduan | Tersedia beserta bukti Docker aktual |

Ini pemetaan bukti, bukan jaminan nilai. Container sudah berhasil dibangun, dijalankan, dan diakses dari luar container; lihat docker-report.md dan berkas docker-live-* untuk bukti aktual. Cloud deployment dan Docker Compose tidak diwajibkan oleh brief.
