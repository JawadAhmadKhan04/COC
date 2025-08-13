"""
Main script for COC detection and analysis workflow.

This script demonstrates the complete workflow:
1. Load YOLO model
2. Process input image
3. Extract coordinates
4. Find closest match from training data
5. Copy results to output
"""

import cv2
import os
import sys
import json

# Add the parent directory to sys.path to import core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.detection import get_bounded_boxes, YOLODetector
from core.analysis import CoordinateProcessor


def main():
    """Main workflow function."""
    
    # 1. Initialize components
    print("=== COC Detection and Analysis Workflow ===")
    
    # Initialize YOLO detector
    try:
        detector = YOLODetector("models/yolo/best.pt")
    except Exception as e:
        print(f"Failed to initialize YOLO detector: {e}")
        return
    
    # Initialize coordinate processor
    try:
        processor = CoordinateProcessor("data/analysis/coordinate_analysis.json")
    except Exception as e:
        print(f"Failed to initialize coordinate processor: {e}")
        return
    
    # 2. Process input image
    image_path = "data/input/sample.jpg"
    print(f"\nProcessing image: {image_path}")
    
    if not os.path.exists(image_path):
        print(f"Image file not found: {image_path}")
        return
    
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        print(f"Failed to load image: {image_path}")
        return
    
    image_name = os.path.basename(image_path).replace('.jpg', '.png')
    
    # 3. Run detection and extract coordinates
    print("\nRunning YOLO detection...")
    results, error = detector.detect_from_array(image)
    
    if error:
        print(f"Detection failed: {error}")
        return
    
    # Extract coordinates using the bounded_boxes function
    coords_match_img, success, error = get_bounded_boxes(results, image_name, image)
    
    if not success:
        print(f"Coordinate extraction failed: {error}")
        return
    
    print(f"Successfully extracted coordinates for {len(coords_match_img)} object types")
    
    # 4. Find closest match
    print("\nFinding closest match from training data...")
    closest_disparity, closest_filename = processor.find_closest_match(coords_match_img)
    
    print("=" * 50)
    print(f"Closest match disparity: {closest_disparity}")
    print(f"Closest match filename: {closest_filename}")
    
    # 5. Copy results
    if closest_filename:
        print("\nCopying closest match files to output...")
        success = processor.copy_closest_match_image(closest_filename, "data/output")
        if success:
            print("Successfully copied closest match files!")
        else:
            print("Failed to copy closest match files")
    else:
        print("No closest match found to copy")
    
    print("\n=== Workflow Complete ===")


if __name__ == "__main__":
    main()
