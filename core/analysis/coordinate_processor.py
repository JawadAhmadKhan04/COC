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
        # Convert relative path to absolute path based on the project root
        if not os.path.isabs(coordinate_analysis_path):
            # Get the project root directory (assuming this file is in core/analysis/)
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            self.coordinate_analysis_path = os.path.join(project_root, coordinate_analysis_path)
        else:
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
    
    def find_closest_match(self, coords_match_img: Dict[str, List[Dict[str, float]]], k: int = 1) -> List[Tuple[float, str, Optional[str]]]:
        """
        Find the top K closest matching coordinates from the analysis data.
        
        Args:
            coords_match_img: Coordinate dictionary to match against
            k: Number of top matches to return (default: 1)
            
        Returns:
            List of tuples: [(disparity, filename, youtube_link), ...] sorted by disparity (best first)
        """
        coords_match_img_base = dict_to_point_list(coords_match_img)
        
        # Store all matches with their disparities
        all_matches = []
        
        for filename, file_data in self.coordinate_analysis.items():
            print(f"\nProcessing file: {filename}")
            
            # Get the coordinates dictionary
            coords = file_data['coordinates']
            coords_matcher = dict_to_point_list(coords)
            
            matched1, matched2 = match_defenses(coords_match_img_base, coords_matcher)
            
            # Procrustes similarity
            disparity, _ = compute_procrustes_similarity(matched1, matched2)
            print(f"Procrustes disparity: {disparity}")
            
            if disparity is not None:
                youtube_link = file_data.get('youtube_link')
                all_matches.append((disparity, filename, youtube_link))
        
        # Sort by disparity (ascending - lower is better) and return top K
        all_matches.sort(key=lambda x: x[0])
        return all_matches[:k]
    
    def copy_closest_match_images(self, matches: List[Tuple[float, str, Optional[str]]], output_dir: str = "data/output") -> bool:
        """
        Copy the closest matching images to the output directory.
        
        Args:
            matches: List of (disparity, filename, youtube_link) tuples
            output_dir: Output directory path
            
        Returns:
            True if at least one file was successfully copied, False otherwise
        """
        if not matches:
            return False
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Get project root for absolute paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        
        if not os.path.isabs(output_dir):
            output_dir = os.path.join(project_root, output_dir)
        
        # Common image extensions to try
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        
        success_count = 0
        
        for i, (disparity, filename, youtube_link) in enumerate(matches, 1):
            print(f"\nCopying match #{i} (disparity: {disparity:.6f}): {filename}")
            
            # Get the base name without extension (.txt)
            base_name = os.path.splitext(filename)[0]
            
            # Try to find and copy the image file
            image_copied = False
            for ext in image_extensions:
                image_filename = base_name + ext
                source_image = os.path.join(project_root, "data/train/images", image_filename)
                
                if os.path.exists(source_image):
                    # Destination image file path in output folder
                    dest_image = os.path.join(output_dir, f"match_{i}_{image_filename}")
                    
                    try:
                        shutil.copy2(source_image, dest_image)
                        print(f"  ✅ Copied image to: {dest_image}")
                        image_copied = True
                        
                        # Also copy the label file
                        source_label = os.path.join(project_root, "data/train/labels", filename)
                        dest_label = os.path.join(output_dir, f"match_{i}_{filename}")
                        if os.path.exists(source_label):
                            shutil.copy2(source_label, dest_label)
                            print(f"  ✅ Copied label to: {dest_label}")
                        
                        success_count += 1
                        break
                        
                    except Exception as e:
                        print(f"  ❌ Error copying files: {e}")
            
            if not image_copied:
                print(f"  ⚠️  Warning: No image file found for '{base_name}' in data/train/images/")
        
        print(f"\n📊 Successfully copied {success_count}/{len(matches)} matches")
        return success_count > 0
