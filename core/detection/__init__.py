"""Detection module for object detection and bounding box operations."""

from .bounded_boxes import get_bounded_boxes, calculate_coordinates
from .yolo_detector import YOLODetector

__all__ = ["get_bounded_boxes", "calculate_coordinates", "YOLODetector"]
