# COC Detection and Analysis Workflow

## Overview

This document describes the complete workflow for the COC (Clash of Clans) detection and analysis system in the monorepo structure.

## Workflow Steps

### 1. Preprocessing (One-time setup)
**Script**: `scripts/process_labels.py`

- Processes all training label files in `data/train/labels/`
- Extracts coordinate information relative to Town Hall (class ID 11)
- Generates `data/analysis/coordinate_analysis.json` for matching

### 2. Main Detection and Analysis
**Script**: `scripts/main.py`

#### Step 2.1: Initialize Components
- **YOLODetector**: Loads the trained model from `models/yolo/best.pt`
- **CoordinateProcessor**: Loads analysis data from `data/analysis/coordinate_analysis.json`

#### Step 2.2: Image Processing
- Loads input image from `data/input/test.jpg`
- Runs YOLO detection using `YOLODetector.detect_from_array()`

#### Step 2.3: Coordinate Extraction
- Uses `core.detection.get_bounded_boxes()` to:
  - Extract bounding boxes and class IDs
  - Calculate relative coordinates from Town Hall (class 11)
  - Generate annotated output image
  - Save detection results to JSON

#### Step 2.4: Similarity Matching
- Uses `CoordinateProcessor.find_closest_match()` to:
  - Convert coordinates to point lists
  - Apply Hungarian algorithm for optimal matching
  - Compute Procrustes similarity analysis
  - Find the closest matching training example

#### Step 2.5: Result Generation
- Copies closest matching image and label files to `data/output/`
- Saves analysis results and annotated images

## Function Call Chain

```
scripts/main.py::main()
├── core.detection.YOLODetector.__init__()
├── core.analysis.CoordinateProcessor.__init__()
├── YOLODetector.detect_from_array()
├── core.detection.get_bounded_boxes()
├── CoordinateProcessor.find_closest_match()
│   ├── core.analysis.dict_to_point_list()
│   ├── core.analysis.match_defenses()
│   └── core.analysis.compute_procrustes_similarity()
└── CoordinateProcessor.copy_closest_match_image()
```

## File Structure and Responsibilities

### Core Modules

#### `core/detection/`
- **`bounded_boxes.py`**: Core detection logic, coordinate extraction
- **`yolo_detector.py`**: YOLO model wrapper and interface

#### `core/analysis/`
- **`hungarian_procrustes.py`**: Mathematical algorithms for matching
- **`coordinate_processor.py`**: High-level coordinate processing logic

### Scripts
- **`scripts/main.py`**: Main workflow orchestrator
- **`scripts/process_labels.py`**: Training data preprocessor

### Data Organization
- **`data/input/`**: Input images for analysis
- **`data/output/`**: Analysis results and annotated images
- **`data/train/`**: Training images and labels
- **`data/analysis/`**: Processed analysis data

### Models
- **`models/yolo/`**: YOLO model files and configurations

## Key Functions and Their Roles

### Detection Phase
1. **`YOLODetector.detect_from_array()`**: Runs YOLO inference
2. **`get_bounded_boxes()`**: Processes YOLO results, extracts coordinates
3. **`calculate_coordinates()`**: Computes relative positions

### Analysis Phase
1. **`dict_to_point_list()`**: Converts coordinate dictionaries to point arrays
2. **`match_defenses()`**: Hungarian algorithm for optimal point matching
3. **`compute_procrustes_similarity()`**: Procrustes analysis for shape similarity

### Workflow Orchestration
1. **`CoordinateProcessor.find_closest_match()`**: Manages the matching process
2. **`CoordinateProcessor.copy_closest_match_image()`**: Handles result copying

## Data Flow

```
Input Image → YOLO Detection → Coordinate Extraction → 
Similarity Analysis → Closest Match → Result Generation
```

## Output Files

- `data/output/output_analysis.json`: Detection results and coordinates
- `data/output/output_boxes_only.jpg`: Annotated input image
- `data/output/closest_match_*.jpg`: Best matching training image
- `data/output/closest_match_*.txt`: Best matching training labels
