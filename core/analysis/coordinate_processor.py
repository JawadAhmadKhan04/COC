"""Coordinate processing utilities for analysis."""

import json
import os
import shutil
from typing import Dict, List, Tuple, Any, Optional
from .hungarian_procrustes import dict_to_point_list, match_defenses, compute_procrustes_similarity


class CoordinateProcessor:
    """Handles coordinate processing and analysis operations."""
    
    def __init__(self, coordinate_analysis_path: str = "data/analysis/coordinate_analysis.json"):
        """Initialize with path to coordinate analysis file."""
        self.coordinate_analysis_path = coordinate_analysis_path
        self.coordinate_analysis = None
        self._load_coordinate_analysis()
    
    def _load_coordinate_analysis(self) -> None:
        """Load coordinate analysis data from file."""
        if not os.path.exists(self.coordinate_analysis_path):
            raise FileNotFoundError(f"Coordinate analysis file not found: {self.coordinate_analysis_path}")
        
        try:
            with open(self.coordinate_analysis_path, "r") as f:
                self.coordinate_analysis = json.load(f)
            print(f"Loaded coordinate analysis from {self.coordinate_analysis_path}")
        except Exception as e:
            raise RuntimeError(f"Failed to load coordinate analysis: {e}")
    
    def find_closest_match(self, coords_match_img: Dict[str, List[Dict[str, float]]]) -> Tuple[float, Optional[str]]:
        """
        Find the closest matching coordinates from the analysis data.
        
        Args:
            coords_match_img: Coordinate dictionary to match against
            
        Returns:
            Tuple of (disparity, closest_filename)
        """
        coords_match_img_base = dict_to_point_list(coords_match_img)
        
        closest_file_match = 1.0
        closest_file_match_name = None
        
        for filename, file_data in self.coordinate_analysis.items():
            print(f"\nProcessing file: {filename}")
            
            # Get the coordinates dictionary
            coords = file_data['coordinates']
            coords_matcher = dict_to_point_list(coords)
            
            matched1, matched2 = match_defenses(coords_match_img_base, coords_matcher)
            
            # Procrustes similarity
            disparity, _ = compute_procrustes_similarity(matched1, matched2)
            print(f"Procrustes disparity: {disparity}")
            
            if disparity is not None and disparity < closest_file_match:
                closest_file_match = disparity
                closest_file_match_name = filename
        
        return closest_file_match, closest_file_match_name
    
    def copy_closest_match_image(self, closest_file_match_name: str, output_dir: str = "data/output") -> bool:
        """
        Copy the closest matching image to the output directory.
        
        Args:
            closest_file_match_name: Name of the closest matching file
            output_dir: Output directory path
            
        Returns:
            True if successful, False otherwise
        """
        if not closest_file_match_name:
            return False
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Get the base name without extension (.txt)
        base_name = os.path.splitext(closest_file_match_name)[0]
        
        # Common image extensions to try
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        
        for ext in image_extensions:
            # Source image file path
            image_filename = base_name + ext
            source_image = os.path.join("data/train/images", image_filename)
            
            if os.path.exists(source_image):
                # Destination image file path in output folder
                dest_image = os.path.join(output_dir, f"closest_match_{image_filename}")
                
                try:
                    shutil.copy2(source_image, dest_image)
                    print(f"Copied closest match image to: {dest_image}")
                    
                    # Also copy the label file
                    source_label = os.path.join("data/train/labels", closest_file_match_name)
                    dest_label = os.path.join(output_dir, f"closest_match_{closest_file_match_name}")
                    if os.path.exists(source_label):
                        shutil.copy2(source_label, dest_label)
                        print(f"Copied closest match label to: {dest_label}")
                    
                    return True
                except Exception as e:
                    print(f"Error copying files: {e}")
                    return False
        
        print(f"Warning: No image file found for base name '{base_name}' in data/train/images/")
        print(f"Tried extensions: {image_extensions}")
        return False
