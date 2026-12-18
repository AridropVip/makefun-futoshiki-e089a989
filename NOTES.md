# NOTES — u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

- Judul usulan: **Bitmask domains, queue propagation, hidden singles — fast Futoshiki in Python**
- Repo usulan: `AridropVip/makefun-futoshiki-e089a989`
- Deadline: 2026-12-21 08:00 WIB. Program tercepat: `main.py`
  (Python 3.13, stdlib saja), baca `/input/<id>.in`, tulis
  `/output/<id>.out`, cap 1,9 detik/test, T 1–32, N 4–8, solusi unik.
- File draft: `main.py`, `README.md`, `NOTES.md`.

## Algoritma

- Domain tiap sel = bitmask nilai 1..N. Propagasi antrian (work queue,
  flag in-queue): sel singleton menghapus nilainya dari baris/kolom;
  ketaksamaan `a < b` memangkas `a` ke bawah `max(b)` dan `b` ke atas
  `min(a)` — arc consistency penuh untuk ketaksamaan, sehingga batas
  merambat lewat sel yang masih kosong (ini yang membuat plain
  backtracking gagal di hidden test menurut RULES).
- Hidden singles: nilai yang hanya muat di satu sel baris/kolom
  langsung ditetapkan, lalu propagasi lagi, sampai titik tetap.
- Branching MRV (sel dengan nilai tersisa paling sedikit, >1), nilai
  menaik, domain disalin per cabang (maks 64 int). Semua singleton =
  solusi (duplikat/ketaksamaan yang dilanggar pasti mengosongkan
  domain saat propagasi).
- Parse sekali `map(int, data.split())`; peers/units di-cache per N.

## Validasi + benchmark (lokal, simulasi /input–/output)

- Contoh brief: output persis `1 2 3 4 / 3 4 1 2 / 4 3 2 1 / 2 1 4 3`.
- 40 puzzle acak N=4–8 (given 0–2N, ketaksamaan 0–90% pasangan
  tetangga): semua output grid valid (Latin, given utuh, ketaksamaan
  terpenuhi), satu batch 0,061 detik.
- 42 puzzle 4×4 unik dibandingkan dengan brute-force enumerasi:
  solusi identik persis.
- Benchmark keras buatan sendiri (puzzle diminimalkan klu-nya sambil
  tetap unik, dicek dengan penghitung solusi cap-2): batch 24 puzzle
  (16× 8×8 + 5–7) **min 0,067 / median 0,068 detik**; batch 32 puzzle
  (24× 8×8 + 5–7, termasuk tanpa ketaksamaan dan given sangat sedikit)
  **min 0,093 / median 0,103 detik**, termasuk start Python lokal
  3.12 — jauh di bawah cap 1,9 detik. Varian tanpa hidden singles
  pada batch pertama sebelum optimasi: 0,187 detik; dengan hidden
  singles selalu: 0,099 detik (pengukuran awal), jadi hidden singles
  selalu aktif.
- Deterministik, tanpa dependensi/jaringan/secret.

## Hambatan / catatan

- Python lokal 3.12, grader 3.13; kode hanya memakai fitur lama
  (`int.bit_count` ada sejak 3.10).
- Belum push/bundle/submit; menunggu koordinator.
