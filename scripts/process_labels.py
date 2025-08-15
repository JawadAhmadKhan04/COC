"""
Script for processing label files and generating coordinate analysis.

This script processes all label files in the training data and generates
a coordinate analysis JSON file for matching.
"""

import os
import json
import sys
from collections import defaultdict

# Add the apis directory to the path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'apis'))
from google_sheets import GoogleSheets

# Add the parent directory to sys.path to import core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
google_sheets = GoogleSheets()

def calculate_coordinates(ref_x, ref_y, obj_x, obj_y):
    """Calculate relative x,y coordinates from reference to object (normalized)."""
    return {"x": float(ref_x - obj_x), "y": float(ref_y - obj_y)}


def process_label_file(file_path):
    """Process a single label file and return object data."""
    objects = []
    
    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split()
                    if len(parts) >= 4:
                        obj_id = int(parts[0])
                        x_center = float(parts[1])
                        y_center = float(parts[2])
                        # Ignore the last two values as requested
                        objects.append({
                            'id': obj_id,
                            'x': x_center,
                            'y': y_center
                        })
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")
        return []
    
    return objects


def process_all_labels(labels_dir):
    """Process all label files and generate coordinate analysis."""
    coordinate_analysis = {}
    
    if not os.path.exists(labels_dir):
        print(f"Labels directory not found: {labels_dir}")
        return {}
    
    label_files = [f for f in os.listdir(labels_dir) if f.endswith('.txt')]
    print(f"Processing {len(label_files)} label files...")
    
    for filename in label_files:
        file_path = os.path.join(labels_dir, filename)
        objects = process_label_file(file_path)
        
        if not objects:
            continue
        
        # Find reference objects (class 11 - Town Hall)
        reference_objects = [obj for obj in objects if obj['id'] == 11]
        
        if not reference_objects:
            print(f"No reference object (class 11) found in {filename}")
            continue
        
        # Use first reference object
        ref_obj = reference_objects[0]
        ref_x, ref_y = ref_obj['x'], ref_obj['y']
        
        # Calculate relative coordinates for all other objects
        coordinates = defaultdict(list)
        
        for obj in objects:
            if obj['id'] != 11:  # Skip reference object
                rel_coords = calculate_coordinates(ref_x, ref_y, obj['x'], obj['y'])
                coordinates[f"id_{obj['id']}"].append(rel_coords)
        
        # Get YouTube link for this file
        youtube_link = None
        try:
            youtube_link = google_sheets.get_youtube_link(filename)
            if not youtube_link:
                print(f"No YouTube link found for {filename}")
                youtube_link = "-"
        except Exception as e:
            print(f"Error getting YouTube link for {filename}: {e}")
        
        # Store in analysis structure
        coordinate_analysis[filename] = {
            "coordinates": dict(coordinates),
            "reference_object": {
                "id": 11,
                "x": ref_x,
                "y": ref_y
            },
            "total_objects": len(objects),
            "youtube_link": youtube_link
        }
    
    return coordinate_analysis


def main():
    """Main function for processing labels."""
    print("=== Processing Label Files ===")
    
    # Get the project root directory (parent of scripts directory)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    labels_dir = os.path.join(project_root, "data", "train", "labels")
    output_file = os.path.join(project_root, "data", "analysis", "coordinate_analysis.json")
    
    print(f"Project root: {project_root}")
    print(f"Labels directory: {labels_dir}")
    print(f"Output file: {output_file}")
    
    # Process all label files
    coordinate_analysis = process_all_labels(labels_dir)
    
    if not coordinate_analysis:
        print("No valid label files processed")
        return
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Save to JSON file
    try:
        with open(output_file, 'w') as f:
            json.dump(coordinate_analysis, f, indent=2)
        print(f"\nSuccessfully saved coordinate analysis to: {output_file}")
        print(f"Processed {len(coordinate_analysis)} files")
    except Exception as e:
        print(f"Error saving coordinate analysis: {e}")


if __name__ == "__main__":
    main()
