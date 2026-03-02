# Autonomous 3-Axis Gantry Robot with Computer Vision

Proyek ini adalah sistem *gantry robot* otonom yang dirancang untuk tugas *pick-and-place* (mengambil dan memindah barang). Sistem ini digerakkan oleh perpaduan Kecerdasan Buatan (AI) untuk deteksi objek dan pemetaan koordinat spasial menggunakan kamera *webcam*.

Pengembangan proyek ini dikerjakan secara tim dan dibagi menjadi tiga divisi utama: **Mekanik**, **Elektrikal**, dan **Pemrograman**.

---

## 1. Divisi Mekanik
### Fokus utama divisi mekanik ada pada perancangan struktur sumbu Z (*Z-axis*) dan mekanisme capit (*gripper*). Komponen utamanya terdiri dari:
* **Mounting Bracket:** Penghubung utama antara *frame* gantry yang bergerak dengan keseluruhan unit *gripper*.
* **Upper Arm:** Tiang aluminium *hollow* yang kokoh. Berfungsi sebagai penyangga statis sekaligus dudukan untuk Motor DC dan katrol pemutar tali.
* **Lower Arm:** Lengan bagian bawah (sistem teleskopik) yang bergerak mulus naik-turun di dalam rongga *Upper Arm*, ditarik dan diulur oleh tali dari Motor DC.
* **Gripper Bracket:** Rumah di ujung lengan bawah yang menopang capit mekanis dan Motor Servo sebagai penggerak utama capit.

---

## 2. Divisi Elektrikal
### Divisi ini mengatur sistem kelistrikan, pengkabelan, dan distribusi sinyal agar seluruh aktuator dapat bergerak dengan aman dan sinkron.
* **Power Supply:** Menggunakan *Barrel Jack Switch* sebagai input daya utama 12V DC.
* **Sistem Proteksi:** Menggunakan kapasitor **1000µF 25V** untuk menstabilkan arus dan mencegah lonjakan tegangan (*voltage spike*) yang bisa merusak *driver* motor.
* **Stepper Driver (A4988):** Pengendali motor *stepper* presisi. Pin `RST` dan `SLP` sengaja dihubungkan (*shorted*) agar modul *driver* terus dalam keadaan aktif.
* **Mikrokontroler:** Arduino Uno bertugas sebagai otak *hardware*. Arduino menerima perintah dari laptop, lalu mendistribusikan sinyal ke motor *stepper*, Motor DC (via L298N), dan Motor Servo.

---

## 3. Divisi Pemrograman (AI & Vision)
### Divisi ini membangun "Mata" dan "Otak" sistem menggunakan Python, OpenCV, dan YOLO agar robot bisa melihat dan mengambil keputusan sendiri.
* **Dataset & Pelatihan AI (YOLO):** Model AI dilatih dari nol menggunakan dataset kustom. Kami mengumpulkan **300 foto awal** dari lingkungan kerja robot, lalu melakukan augmentasi data (variasi *brightness*, penambahan *noise*, dll) sehingga menghasilkan **720 foto siap latih** agar AI lebih tangguh mengenali barang.
  [Link Masterclass](https://github.com/MicTSM/final-project-bayucaraka)
* **`cari_titik.py` (Kalibrasi Workspace):** Skrip GUI untuk memetakan ruang kerja robot. Pengguna mengklik 4 titik sudut batas *workspace* di layar kamera. Titik ini lalu digunakan oleh algoritma OpenCV (*Perspective Transform*) untuk mengubah koordinat piksel layar menjadi ukuran milimeter nyata.
* **`main.py` (Sistem Master):** Skrip utama yang berjalan secara *real-time*. AI melacak letak *Payload* dan *Dropzone*, menghitung jaraknya dalam milimeter, lalu secara otomatis mengurangi nilai *offset* (batas aman rangka) agar mesin tidak menabrak limit fisik. Hasil perhitungan ini dikirim sebagai perintah gerak (contoh: `PICK,150,200`) ke Arduino via kabel USB.

---
