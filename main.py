from alerttime import alert_par
import cv2

def start_camera():
    print("Starting camera...")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Cannot open camera")
        return
    else:
        print("✅ Camera opened")

    while True:
        ret, frame = cap.read()

        if not ret:
            print("❌ Failed to grab frame")
            break

        cv2.imshow("Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Closing camera...")
            break

    cap.release()
    cv2.destroyAllWindows()


def get_alert_data():
    print("Fetching alert data from DB...")

    try:
        data = alert_par(6424)
        print("✅ Alert Data:", data)
    except Exception as e:
        print("❌ DB Error:", e)


if __name__ == "__main__":
    print("🚀 Project Started")

    # Step 1: Get DB data
    get_alert_data()

    # Step 2: Start camera
    start_camera()