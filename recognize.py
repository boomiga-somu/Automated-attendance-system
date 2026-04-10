import cv2
import face_recognition
import numpy as np
import os
from datetime import datetime
import csv
import time

TOTAL_WORKING_DAYS = 10

register_numbers = {
    "BOOMIGA": "312323243022",
    "SUBIKSHA": "312323243174"
}

csv_file = "attendance.csv"

# Create CSV
if not os.path.exists(csv_file):
    with open(csv_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "RegNo", "Date", "Time"])

# ✅ CORRECT UNKNOWN FOLDER
UNKNOWN_FOLDER = "unknown_faces"
if not os.path.exists(UNKNOWN_FOLDER):
    os.makedirs(UNKNOWN_FOLDER)

# LOAD IMAGES
path = "images"
images = []
names = []

for file in os.listdir(path):
    img = face_recognition.load_image_file(f"{path}/{file}")
    enc = face_recognition.face_encodings(img)

    if len(enc) > 0:
        images.append(img)
        names.append(os.path.splitext(file)[0].upper())

known_embeddings = [face_recognition.face_encodings(img)[0] for img in images]

cap = cv2.VideoCapture(0)

present_memory = set()

unknown_start_time = None
unknown_logged = False
UNKNOWN_DELAY = 2

printed_once = False

# ✅ FIXED UNKNOWN SAVE FUNCTION
def save_unknown(frame, faceLoc):

    top, right, bottom, left = faceLoc

    # scale back
    top *= 4
    right *= 4
    bottom *= 4
    left *= 4

    face = frame[top:bottom, left:right]

    if face is None or face.size == 0:
        print("❌ Face crop failed")
        return

    filename = datetime.now().strftime("unknown_%Y-%m-%d_%H-%M-%S.jpg")
    path = os.path.join(UNKNOWN_FOLDER, filename)

    success = cv2.imwrite(path, face)

    if success:
        print(f"📸 Saved successfully: {path}")
    else:
        print("❌ Failed to save image")

# MARK ATTENDANCE
def mark_attendance(name):
    today = datetime.now().strftime("%d-%m-%Y")

    with open(csv_file, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) > 0 and row[0] == name and row[2] == today:
                return

    with open(csv_file, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([name, register_numbers[name], today, datetime.now().strftime("%H:%M:%S")])

    print("✅ Marked:", name)

# PERCENTAGE
def calculate_percentage(name):
    count = 0

    with open(csv_file, 'r') as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if row[0] == name:
                count += 1

    return int((count / TOTAL_WORKING_DAYS) * 100)


while True:
    ret, frame = cap.read()

    small = cv2.resize(frame, (0,0), None, 0.25, 0.25)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, faces)

    current_names = []

    for encodeFace, faceLoc in zip(encodings, faces):

        distances = face_recognition.face_distance(known_embeddings, encodeFace)

        if len(distances) > 0:
            idx = np.argmin(distances)
            if distances[idx] < 0.5:
                name = names[idx]
            else:
                name = "UNKNOWN"
        else:
            name = "UNKNOWN"

        current_names.append(name)

        if name != "UNKNOWN":
            if name not in present_memory:
                present_memory.add(name)
                mark_attendance(name)

        else:
            current_time = time.time()

            if unknown_start_time is None:
                unknown_start_time = current_time

            elif current_time - unknown_start_time > UNKNOWN_DELAY:
                if not unknown_logged:
                    print("❌ UNKNOWN detected")
                    save_unknown(frame, faceLoc)   # 🔥 FIXED CALL
                    unknown_logged = True

    if "UNKNOWN" not in current_names:
        unknown_start_time = None
        unknown_logged = False

    # PRINT ONCE
    if not printed_once:
        print("\n------------------------------")
        now = datetime.now()

        print(f"📅 {now.strftime('%d-%m-%Y')} ⏰ {now.strftime('%H:%M:%S')}\n")

        for person in names:
            percent = calculate_percentage(person)
            status = "PRESENT" if person in present_memory else "ABSENT"
            print(f"{person} → {status} → {percent}%")

        print("------------------------------")

        printed_once = True

    # DRAW
    for (faceLoc, name) in zip(faces, current_names):

        y1, x2, y2, x1 = faceLoc
        y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4

        color = (0,255,0) if name != "UNKNOWN" else (0,0,255)

        cv2.rectangle(frame, (x1,y1), (x2,y2), color, 2)
        cv2.putText(frame, name, (x1,y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # HEADER
    cv2.rectangle(frame, (0,0), (640,80), (50,50,50), -1)

    now = datetime.now()

    cv2.putText(frame, "SMART ATTENDANCE SYSTEM", (120,30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

    cv2.putText(frame, f"Date: {now.strftime('%d-%m-%Y')}", (10,60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

    cv2.putText(frame, f"Time: {now.strftime('%H:%M:%S')}", (200,60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

    # STATUS
    y = 100
    for person in names:

        percent = calculate_percentage(person)

        if person in present_memory:
            text = f"{person} ({register_numbers[person]}) - PRESENT - {percent}%"
            color = (0,255,0)
        else:
            text = f"{person} ({register_numbers[person]}) - ABSENT - {percent}%"
            color = (0,0,255)

        cv2.putText(frame, text, (10,y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y += 30

    if "UNKNOWN" in current_names:
        cv2.putText(frame, "UNKNOWN DETECTED!", (10,y+10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

    cv2.imshow("Smart Attendance", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()