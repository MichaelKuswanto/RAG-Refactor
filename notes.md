## Catatan Desain — Ringkasan Refactor

Saya memecah demo yang awalnya hanya satu file menjadi tiga modul:
- **EmbeddingService** (`embedding.py`)
- **DocumentStore** (`store.py`)
- **RagWorkflow** (`workflow.py`)

Refactor ini dilakukan supaya tiap bagian punya tanggung jawab yang jelas. Proses pembuatan embedding, penyimpanan dan pencarian dokumen, serta alur RAG dipisahkan ke modul masing-masing. Dengan begitu, `main.py` sekarang hanya menghubungkan komponen-komponen tersebut dan mendefinisikan endpoint FastAPI, tanpa membawa logika inti aplikasi.

---

## Trade-off yang Diambil

Saya tetap mempertahankan perilaku demo sebelumnya yaitu menggunakan Qdrant jika tersedia, dan fallback ke penyimpanan in-memory jika tidak. Saya tidak menambahkan layer konfigurasi tambahan atau pola factory supaya perubahan tetap ringan dan fokus ke perapihan struktur kode.Dampaknya, beberapa detail seperti URL Qdrant masih ditulis langsung di kode. Untuk penggunaan nyata di production, hal ini tentu sebaiknya dipindahkan ke environment variable atau sistem konfigurasi, tapi untuk konteks exercise ini saya memilih tidak menambah kompleksitas yang belum diperlukan.

---

## Dampak ke Maintainability

Dengan struktur seperti ini, tiap bagian jadi lebih mudah dites dan dikembangkan:
- `EmbeddingService.embed` bisa di-test sendiri tanpa bergantung ke komponen lain
- `DocumentStore` bisa diuji lewat jalur in-memory atau dengan mock Qdrant
- `RagWorkflow` bisa diuji dengan mengganti service aslinya dengan implementasi dummy atau mock, sehingga alur RAG-nya bisa diuji tanpa ketergantungan eksternal

Pemisahan ini juga membuat perubahan ke depan lebih aman. Misalnya ingin mengganti model embedding, menambah backend penyimpanan lain, atau mengembangkan alur RAG lebih lanjut, perubahan bisa dilakukan tanpa perlu menyentuh kode FastAPI.
