import cv2
import numpy as np
import threading
import time
import os
from sklearn.metrics.pairwise import cosine_similarity
from deepface import DeepFace
from database import init_database, log_attendance, get_todays_logged
from config import (
    EMBEDDINGS_FILE, NAMES_FILE,
    SIMILARITY_THRESHOLD, RECOGNITION_INTERVAL,
    FRAME_RESIZE_SCALE, COOLDOWN_SECONDS,
    LIVENESS_ENABLED, MOTION_THRESHOLD, LIVENESS_FRAMES_NEEDED
)

# ─────────────────────────────────────────────
# GLOBAL STATE (Multi-Face Tracking)
# ─────────────────────────────────────────────
is_recognizing = False
recognition_results = {}  # {face_index: (name, score)}
liveness_trackers = {}    # {face_index: LivenessDetector object}

# ─────────────────────────────────────────────
# LOAD EMBEDDINGS
# ─────────────────────────────────────────────
def load_embeddings():
    try:
        embeddings = np.load(EMBEDDINGS_FILE)
        names = np.load(NAMES_FILE)
        print(f"[EMB] ✅ Loaded {len(names)} embeddings")
        return embeddings, names
    except Exception as e:
        print(f"[EMB] ❌ Error: {e}")
        return None, None

# ─────────────────────────────────────────────
# GET FACE EMBEDDING (With Auto-Delete Temp)
# ─────────────────────────────────────────────
def get_embedding(face_img, idx):
    temp = f"_temp_face_{idx}.jpg"
    cv2.imwrite(temp, face_img)
    embedding = None
    try:
        result = DeepFace.represent(
            img_path = temp,
            model_name = "Facenet",
            detector_backend = "skip",
            enforce_detection = False,
        )
        if result:
            embedding = np.array(result[0]["embedding"])
    except:
        pass
    
    if os.path.exists(temp):
        os.remove(temp)
    return embedding

# ─────────────────────────────────────────────
# LIVENESS DETECTION CLASS
# ─────────────────────────────────────────────
class LivenessDetector:
    def __init__(self):
        self.prev_frame = None
        self.motion_count = 0

    def check(self, face_gray) -> bool:
        if not LIVENESS_ENABLED: return True
        face_gray = cv2.resize(face_gray, (100, 100))
        if self.prev_frame is None:
            self.prev_frame = face_gray
            return False
        diff = cv2.absdiff(self.prev_frame, face_gray)
        motion_px = np.sum(diff > 25)
        self.prev_frame = face_gray
        if motion_px > MOTION_THRESHOLD:
            self.motion_count += 1
        else:
            self.motion_count = max(0, self.motion_count - 1)
        return self.motion_count >= LIVENESS_FRAMES_NEEDED

# ─────────────────────────────────────────────
# BACKGROUND RECOGNITION THREAD
# ─────────────────────────────────────────────
def recognize_faces_thread(faces_list, db_embeddings, db_names):
    global is_recognizing, recognition_results
    new_results = {}
    
    for (idx, face_img) in faces_list:
        embedding = get_embedding(face_img, idx)
        if embedding is not None:
            emb_norm = embedding.reshape(1, -1)
            similarities = cosine_similarity(emb_norm, db_embeddings)[0]
            best_idx = np.argmax(similarities)
            best_score = similarities[best_idx]

            if best_score >= SIMILARITY_THRESHOLD:
                new_results[idx] = (db_names[best_idx], float(best_score))
            else:
                new_results[idx] = ("Unknown", float(best_score))
        else:
            # Agar purana result maujood hai to wahi rakhein, warna scanning
            new_results[idx] = recognition_results.get(idx, ("Scanning...", 0.0))
            
    recognition_results = new_results
    is_recognizing = False

# ─────────────────────────────────────────────
# DRAW HELPER
# ─────────────────────────────────────────────
def draw_box(frame, x, y, w, h, name, score, is_live):
    if name == "Unknown": color = (0, 0, 255)
    elif name == "Scanning...": color = (0, 255, 255)
    elif not is_live: color = (0, 165, 255)
    else: color = (0, 255, 0)

    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
    label = f"{name}" if name == "Scanning..." else f"{name} ({score:.2f})"
    if not is_live and name != "Scanning...": label = "Liveness Failed"
    
    cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

# ─────────────────────────────────────────────
# MAIN RUN
# ─────────────────────────────────────────────
def run():
    global is_recognizing, recognition_results
    init_database()
    db_embeddings, db_names = load_embeddings()
    if db_embeddings is None: return

    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(0)
    
    logged_today = get_todays_logged()
    cooldown_map = {}
    frame_count = 0

    print("[SYSTEM] ✅ Multi-Face System Ready!")

    while True:
        ret, frame = cap.read()
        if not ret: break
        frame_count += 1
        
        small = cv2.resize(frame, (0, 0), fx=FRAME_RESIZE_SCALE, fy=FRAME_RESIZE_SCALE)
        scale = 1 / FRAME_RESIZE_SCALE
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))

        faces_to_process = []
        
        for idx, (x, y, w, h) in enumerate(faces):
            ox, oy, ow, oh = int(x*scale), int(y*scale), int(w*scale), int(h*scale)
            
            # 1. Liveness Check
            if idx not in liveness_trackers:
                liveness_trackers[idx] = LivenessDetector()
            is_live = liveness_trackers[idx].check(gray[y:y+h, x:x+w])

            # 2. Get Info from Global Results
            name, score = recognition_results.get(idx, ("Scanning...", 0.0))
            
            # 3. Draw UI
            draw_box(frame, ox, oy, ow, oh, name, score, is_live)

            # 4. Prepare for Recognition Thread
            if frame_count % RECOGNITION_INTERVAL == 0:
                crop = frame[max(0, oy-20):oy+oh+20, max(0, ox-20):ox+ow+20]
                if crop.size > 0:
                    faces_to_process.append((idx, cv2.resize(crop, (160, 160))))

            # 5. Log Attendance
            now = time.time()
            if name not in ["Unknown", "Scanning..."] and is_live:
                if name not in logged_today and (name not in cooldown_map or now - cooldown_map[name] > COOLDOWN_SECONDS):
                    if log_attendance(name):
                        logged_today.add(name)
                        cooldown_map[name] = now

        # Start Threading for multiple faces
        if not is_recognizing and len(faces_to_process) > 0:
            is_recognizing = True
            threading.Thread(target=recognize_faces_thread, args=(faces_to_process, db_embeddings, db_names), daemon=True).start()

        cv2.imshow("Teacher Attendance System", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"): break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run()