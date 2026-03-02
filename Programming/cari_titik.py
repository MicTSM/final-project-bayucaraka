import cv2
import numpy as np

titik_pixel = []

def click_mouse(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(titik_pixel) < 4:
            titik_pixel.append([x, y])
            print(f"Titik {len(titik_pixel)} tersimpan: [{x}, {y}]")

cap = cv2.VideoCapture(0)

cv2.namedWindow("Kalibrasi Gantry")
cv2.setMouseCallback("Kalibrasi Gantry", click_mouse)

print("="*85)
print("INSTRUKSI KALIBRASI KAMERA:")
print("Klik 4 sudut bagian dalam siku-siku putih di layar.")
print("WAJIB URUT: 1. Kiri Bawah (0,0) -> 2. Kanan Bawah -> 3. Kiri Atas -> 4. Kanan Atas")
print("="*85)

while True:
    ret, frame = cap.read()
    if not ret:
        print("Gagal membuka kamera!")
        break

    # Gambar lingkaran merah di titik yang sudah diklik
    for i, titik in enumerate(titik_pixel):
        cv2.circle(frame, (titik[0], titik[1]), 5, (0, 0, 255), -1)
        cv2.putText(frame, str(i+1), (titik[0] + 10, titik[1] - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow("Kalibrasi Gantry", frame)

    # Kalau sudah 4 titik, otomatis SIMPAN dan BERHENTI
    if len(titik_pixel) == 4:
        np.save('kalibrasi.npy', np.float32(titik_pixel))
        print("\n4 Titik Pixel berhasil disimpan ke file 'kalibrasi.npy'!")
        cv2.waitKey(1000) 
        break

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("\nKalibrasi dibatalkan oleh admin.")
        break

cap.release()
cv2.destroyAllWindows()