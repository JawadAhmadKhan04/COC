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


def main(image):
    """Main workflow function."""
    
    # Configuration
    K_TOP_MATCHES = 3  # Number of top matches to return
    
    # 1. Initialize components
    print("=== COC Detection and Analysis Workflow ===")
    print(f"Configured to return top {K_TOP_MATCHES} matches")
    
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
    # Convert to absolute path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    # image_path = os.path.join(project_root, "data/input/sample.jpg")
    
    # print(f"\nProcessing image: {image_path}")
    
    # if not os.path.exists(image_path):
    #     print(f"Image file not found: {image_path}")
    #     return
    
    # Load image
    # image = cv2.imread(image_path)
    # if image is None:
    #     print(f"Failed to load image: {image_path}")
    #     return
    
    # image_name = os.path.basename(image_path).replace('.jpg', '.png')
    
    # 3. Run detection and extract coordinates
    print("\nRunning YOLO detection...")
    results, error = detector.detect_from_array(image)
    
    if error:
        print(f"Detection failed: {error}")
        return
    
    # Extract coordinates using the bounded_boxes function
    coords_match_img, success, error = get_bounded_boxes(results, "sample", image)
    
    if not success:
        print(f"Coordinate extraction failed: {error}")
        return
    
    print(f"Successfully extracted coordinates for {len(coords_match_img)} object types")
    
    # 4. Find top K closest matches
    print(f"\nFinding top {K_TOP_MATCHES} closest matches from training data...")
    top_matches = processor.find_closest_match(coords_match_img, k=K_TOP_MATCHES)
    
    print("=" * 60)
    print(f"🏆 TOP {len(top_matches)} MATCHES:")
    print("=" * 60)
    
    for i, (disparity, filename, youtube_link) in enumerate(top_matches, 1):
        print(f"\n#{i}. Match:")
        print(f"   📁 Filename: {filename}")
        print(f"   📊 Disparity: {disparity:.6f}")
        print(f"   🎥 YouTube: {youtube_link if youtube_link else 'Not available'}")
    
    # 5. Copy results
    if top_matches:
        print(f"\nCopying top {len(top_matches)} match files to output...")
        success = processor.copy_closest_match_images(top_matches, "data/output")
        if success:
            return top_matches
            print("✅ Successfully copied match files!")
        else:
            print("❌ Failed to copy match files")
            return None
    else:
        print("No matches found to copy")
    
    print("\n=== Workflow Complete ===")


# if __name__ == "__main__":
#     main()
