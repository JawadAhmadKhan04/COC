"""YOLO detector wrapper for object detection."""

import cv2
import os
from ultralytics import YOLO
from typing import Optional, Tuple, Any


class YOLODetector:
    """Wrapper class for YOLO object detection."""
    
    def __init__(self, model_path: str = "models/yolo/best.pt"):
        """Initialize YOLO detector with model path."""
        # Convert relative path to absolute path based on the project root
        if not os.path.isabs(model_path):
            # Get the project root directory (assuming this file is in core/detection/)
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            self.model_path = os.path.join(project_root, model_path)
        else:
            self.model_path = model_path
        self.model = None
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the YOLO model."""        
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        
        try:
            self.model = YOLO(self.model_path)
            print(f"Successfully loaded YOLO model from {self.model_path}")
        except Exception as e:
            raise RuntimeError(f"Failed to load YOLO model: {e}")
    
    def detect(self, image_path: str) -> Tuple[Any, Optional[str]]:
        """
        Run detection on an image.
        
        Args:
            image_path: Path to the input image
            
        Returns:
            Tuple of (results, error_message)
        """
        if not os.path.exists(image_path):
            return None, f"Image file not found: {image_path}"
        
        try:
            image = cv2.imread(image_path)
            if image is None:
                return None, f"Failed to load image: {image_path}"
            
            results = self.model(image)
            return results, None
            
        except Exception as e:
            return None, f"Detection failed: {e}"
    
    def detect_from_array(self, image: Any) -> Tuple[Any, Optional[str]]:
        """
        Run detection on an image array.
        
        Args:
            image: OpenCV image array
            
        Returns:
            Tuple of (results, error_message)
        """
        if image is None:
            return None, "Image array is None"
        
        try:
            results = self.model(image)
            return results, None
            
        except Exception as e:
            return None, f"Detection failed: {e}"
