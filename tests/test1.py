import cv2
import os
import sys

# Add the parent directory to sys.path to import core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.detection import get_bounded_boxes, YOLODetector
from core.analysis import CoordinateProcessor
from core.analysis.hungarian_procrustes import dict_to_point_list, match_defenses, compute_procrustes_similarity

# Initialize YOLO detector
try:
    detector = YOLODetector("models/yolo/best.pt")
except Exception as e:
    print(f"Failed to initialize YOLO detector: {e}")

# Initialize coordinate processor
try:
    processor = CoordinateProcessor("data/analysis/coordinate_analysis.json")
except Exception as e:
    print(f"Failed to initialize coordinate processor: {e}")

# 2. Process input image
image_path = "tests/data/sample.jpg"
print(f"\nProcessing image: {image_path}")

if not os.path.exists(image_path):
    print(f"Image file not found: {image_path}")

# Load image
image = cv2.imread(image_path)
if image is None:
    print(f"Failed to load image: {image_path}")

image_name = os.path.basename(image_path)

# 3. Run detection and extract coordinates
print("\nRunning YOLO detection...")
results, error = detector.detect_from_array(image)

#=====================================================

image_path2 = "tests/data/sample_2.jpg"
print(f"\nProcessing image: {image_path2}")

if not os.path.exists(image_path2):
    print(f"Image file not found: {image_path2}")

# Load image
image2 = cv2.imread(image_path2)
if image2 is None:
    print(f"Failed to load image: {image_path2}")

image_name2 = os.path.basename(image_path2)

# 3. Run detection and extract coordinates
print("\nRunning YOLO detection...")
results2, error = detector.detect_from_array(image2)


coords_match_img1, _, _ = get_bounded_boxes(results, image_name, image)
coords_match_img2, _, _ = get_bounded_boxes(results2, image_name2, image2)

# ==============================
# Step 1: Convert to point lists
# ==============================
pts1 = dict_to_point_list(coords_match_img1)
pts2 = dict_to_point_list(coords_match_img2)
print("Points list (Base 1):", pts1)
print("Points list (Base 2):", pts2)

# =============================
# Step 2: Hungarian Matching
# =============================
matched1, matched2 = match_defenses(pts1, pts2)

# =============================
# Step 3: Procrustes
# =============================
disparity, similarity = compute_procrustes_similarity(matched1, matched2)
print(f"\nFinal Procrustes disparity: {disparity}")
print(f"Final similarity score: {similarity}")