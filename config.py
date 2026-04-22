import os

BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR     = os.path.join(BASE_DIR, "dataset")
EMBEDDINGS_DIR  = os.path.join(BASE_DIR, "embeddings")
DB_PATH         = os.path.join(BASE_DIR, "attendance.db")

EMBEDDINGS_FILE = os.path.join(EMBEDDINGS_DIR, "embeddings.npy")
NAMES_FILE      = os.path.join(EMBEDDINGS_DIR, "names.npy")

SIMILARITY_THRESHOLD    = 0.70
RECOGNITION_INTERVAL    = 5
FRAME_RESIZE_SCALE      = 0.5
COOLDOWN_SECONDS        = 30

LIVENESS_ENABLED        = False
MOTION_THRESHOLD        = 300
LIVENESS_FRAMES_NEEDED  = 3