import cv2

print("Starting camera...")

cap = cv2.VideoCapture(0)   # 👈 local webcam

if not cap.isOpened():
    print("❌ Cannot open camera")
    exit()
else:
    print("✅ Camera opened successfully")

while True:
    ret, frame = cap.read()

    if not ret:
        print("❌ Failed to grab frame")
        break

    cv2.imshow("Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Exiting...")
        break

cap.release()
cv2.destroyAllWindows()