import cv2
import json
from ultralytics import YOLO
import os

def calculate_coordinates(ref_x, ref_y, obj_x, obj_y):
    """Calculate relative x,y coordinates from reference to object (normalized)."""
    return {"x": float(ref_x - obj_x), "y": float(ref_y - obj_y)}

def get_bounded_boxes(results, image_name, image):
    for r in results:
        # Get boxes in normalized xywh format
        boxes = r.boxes.xywhn.cpu().numpy()
        classes = r.boxes.cls.cpu().numpy().astype(int)
        confidences = r.boxes.conf.cpu().numpy()
        error = ""
        detections = []
        less_conf = []
        for cls_id, (x_c, y_c, w, h), conf in zip(classes, boxes, confidences):
            # Only include detections with confidence > 0.5
            if conf > 0.5:
                detections.append((cls_id, x_c, y_c, w, h, conf))
            else:
                less_conf.append((cls_id, x_c, y_c, w, h, conf))

        # Sort by class ID
        detections.sort(key=lambda x: x[0])

        # Print detection results with confidence values (only confidence > 0.5)
        print("High Confidence Detections")
        for cls_id, x_c, y_c, w, h, conf in detections:
            class_name = r.names[cls_id] if hasattr(r, 'names') else f"class_{cls_id}"
            print(f"{class_name} (ID: {cls_id}): confidence = {conf:.4f}, coords = ({x_c:.4f}, {y_c:.4f}), width = {w:.4f}, height = {h:.4f}")
            
        print("--------------------------------")
        print("Low Confidence Detections")
        for cls_id, x_c, y_c, w, h, conf in less_conf:
            class_name = r.names[cls_id] if hasattr(r, 'names') else f"class_{cls_id}"
            print(f"{class_name} (ID: {cls_id}): confidence = {conf:.4f}, coords = ({x_c:.4f}, {y_c:.4f}), width = {w:.4f}, height = {h:.4f}")
        print("--------------------------------")
        
        print(f"Total high-confidence detections: {len(detections)}")
        print(f"Total low-confidence detections: {len(less_conf)}")
        
        # Check for error conditions
        if len(detections) < 30:
            error = "Retake the screenshot"
            return {}, False, error
        
        # Find objects with cls_id 11
        cls_11_objects = [(x_c, y_c) for cls_id, x_c, y_c, w, h, conf in detections if cls_id == 11]
        
        if not cls_11_objects:
            error = "Town Hall not present"
            return {}, False, error
        # Calculate relative coordinates from cls_id 11
        coordinate_results = {}

        if cls_11_objects:
            for ref_x, ref_y in cls_11_objects:
                for cls_id, x_c, y_c, w, h, conf in detections:
                    if cls_id != 11:  # skip ID 11 itself
                        rel_coords = calculate_coordinates(ref_x, ref_y, x_c, y_c)
                        
                        cls_key = f"id_{cls_id}"
                        if cls_key not in coordinate_results:
                            coordinate_results[cls_key] = []
                        
                        coordinate_results[cls_key].append(rel_coords)

        
        # Create JSON output structure
        json_output = {
            image_name: {
                "coordinates": coordinate_results
            }
        }
        
        # Print JSON output
        # print(json.dumps(json_output, indent=2))
        
        # Optionally save to file - use absolute path
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        output_dir = os.path.join(project_root, "data/output")
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        output_file = os.path.join(output_dir, "output_analysis.json")
        with open(output_file, "w") as f:
            json.dump(json_output, f, indent=2)

        for cls_id, x_c, y_c, w, h, conf in detections:
            # Convert normalized to pixel coordinates
            H, W = image.shape[:2]
            x_c_pix, y_c_pix, w_pix, h_pix = x_c * W, y_c * H, w * W, h * H
            x1, y1 = int(x_c_pix - w_pix / 2), int(y_c_pix - h_pix / 2)
            x2, y2 = int(x_c_pix + w_pix / 2), int(y_c_pix + h_pix / 2)

            # Draw rectangle (highlight cls_id 11 in red)
            color = (0, 0, 255) if cls_id == 11 else (0, 255, 0)
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)

            # Print in YOLO format (class_id x_center y_center width height confidence)
            # print(f"{cls_id} {x_c:.7f} {y_c:.7f} {w:.7f} {h:.7f} {conf:.7f}")


    # Save image - use absolute path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(current_dir))
    output_dir = os.path.join(project_root, "data/output")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    output_image = os.path.join(output_dir, "output_boxes_only.jpg")
    cv2.imwrite(output_image, image)
    # print("Saved: output/output_boxes_only.jpg")
    # print("Saved: output/output_analysis.json")
    return coordinate_results, True, error

# if __name__ == "__main__":
#     model = YOLO("model/best.pt")  

#     # Load image
#     image_path = "input/sample.jpg"
#     image = cv2.imread(image_path)
#     image_name = os.path.basename(image_path).replace('.jpg', '.png')

#     # Run detection
#     results = model(image)
#     coords_match_img, success, error = get_bounded_boxes(results, image_name, image)    
#     if not success:
#         print(error)