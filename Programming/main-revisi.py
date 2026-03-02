import cv2
import numpy as np
import serial
import time
import os
from ultralytics import YOLO

OFFSET_X = 60  # Jarak maksimal sumbu X (kiri)
OFFSET_Y = 45  # Jarak maksimal sumbu Y (bawah)

MAX_JANGKAUAN_X = 460 - (OFFSET_X * 2) # Hasil: 340 mm
MAX_JANGKAUAN_Y = 535 - (OFFSET_Y * 2) # Hasil: 445 mm

print("Memuat Model")
model = YOLO('best.pt') 

if not os.path.exists('kalibrasi.npy'):
    print("ERROR: File kalibrasi.npy tidak ditemukan!")
    print("Silakan jalankan 'cari_titik.py' terlebih dahulu di lokasi gantry.")
    exit()

print("Memuat Data Kalibrasi Kamera")
pts_pixel = np.load('kalibrasi.npy')

pts_mm = np.float32([
    [0, 0],         # 1. Kiri Bawah (Titik 0,0 Kamera)
    [460, 0],       # 2. Kanan Bawah
    [0, 535],       # 3. Kiri Atas
    [460, 535]      # 4. Kanan Atas
])

matrix_M = cv2.getPerspectiveTransform(pts_pixel, pts_mm)

# Buka Koneksi ke Arduino
try:
    print("Membuka koneksi ke Arduino...")
    arduino = serial.Serial('COM5', 115200, timeout=1)
    time.sleep(2) 
    print("Arduino Terhubung!")
except Exception as e:
    print(f"Peringatan: Arduino tidak terdeteksi ({e})")

def convert_pixel_to_mm(px_x, px_y):
    pt_array = np.float32([[[px_x, px_y]]])
    pt_converted = cv2.perspectiveTransform(pt_array, matrix_M)
    mm_x = int(pt_converted[0][0][0])
    mm_y = int(pt_converted[0][0][1])
    return mm_x, mm_y

def send_to_arduino(command, x, y):
    pesan = f"{command},{x},{y}\n"
    print(f"Mengirim Perintah: {pesan.strip()}")
    
    arduino.write(pesan.encode('utf-8'))
    print("Menunggu gripper selesai...")
    while True:
        if arduino.in_waiting > 0:
            balasan = arduino.readline().decode('utf-8').strip()
            if "DONE" in balasan:
                print("Gerakan Selesai!\n")
                break

cap = cv2.VideoCapture(0) 

print("\nSISTEM READY BOS! Tekan 'q' pada jendela webcam untuk keluar.\n")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame, conf=0.70)

    for result in results:
        boxes = result.boxes
        for box in boxes:
            # Titik Pixel Centroid
            x_center, y_center, w, h = box.xywh[0]
            x_center, y_center = int(x_center), int(y_center)
            
            # Nama Kelas
            class_id = int(box.cls[0])
            class_name = model.names[class_id]
            
            mm_x, mm_y = convert_pixel_to_mm(x_center, y_center)
            
            target_ard_x = mm_x - OFFSET_X
            target_ard_y = mm_y - OFFSET_Y
            
            if (0 <= target_ard_x <= MAX_JANGKAUAN_X) and (0 <= target_ard_y <= MAX_JANGKAUAN_Y):
                cv2.circle(frame, (x_center, y_center), 5, (0, 255, 0), -1)
                cv2.putText(frame, f"{class_name} ({target_ard_x},{target_ard_y})", 
                            (x_center + 10, y_center), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Kode untuk Override Boundaries
            # target_ard_x = max(0, min(target_ard_x, MAX_JANGKAUAN_X))
            # target_ard_y = max(0, min(target_ard_y, MAX_JANGKAUAN_Y))
            
            # cv2.circle(frame, (x_center, y_center), 5, (0, 255, 0), -1)
            # cv2.putText(frame, f"{class_name} ({target_ard_x},{target_ard_y})", 
            #             (x_center + 10, y_center), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                if class_name == "payload":
                    send_to_arduino("PICK", target_ard_x, target_ard_y)
                elif class_name == "dropzone":
                    send_to_arduino("DROP", target_ard_x, target_ard_y)
                
            else:
                cv2.circle(frame, (x_center, y_center), 5, (0, 0, 255), -1)
                cv2.putText(frame, "OUT OF REACH!", (x_center + 10, y_center), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    cv2.imshow("Gantry Vision System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()