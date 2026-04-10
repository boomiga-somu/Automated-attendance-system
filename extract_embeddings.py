import face_recognition
import numpy as np

# 🔁 CHANGE NAME HERE
person_name = "subiksha"   # or "boomiga"

# Load image
image = face_recognition.load_image_file(f"images/{person_name}.jpg")

# Extract embedding
encodings = face_recognition.face_encodings(image)

if len(encodings) > 0:
    embedding = encodings[0]

    print(f"✅ {person_name.upper()} embedding extracted!")

    np.save(f"{person_name}_embedding.npy", embedding)
    print(f"💾 Saved as {person_name}_embedding.npy")

else:
    print("❌ No face found in image")