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

#### Step 2.4: Top-K Similarity Matching
- Uses `CoordinateProcessor.find_closest_match(coords, k=K)` to:
  - Convert coordinates to point lists
  - Apply Hungarian algorithm for optimal matching
  - Compute Procrustes similarity analysis
  - Find the top K closest matching training examples
  - Return sorted list of matches with YouTube links

#### Step 2.5: Result Generation
- Copies top K matching image and label files to `data/output/`
- Files are named `match_1_*`, `match_2_*`, etc. (ranked by similarity)
- Saves analysis results and annotated images
- Displays YouTube tutorial links for all matched base layouts

## Function Call Chain

```
scripts/main.py::main()
├── core.detection.YOLODetector.__init__()
├── core.analysis.CoordinateProcessor.__init__()
├── apis.google_sheets.GoogleSheets.__init__()
├── YOLODetector.detect_from_array()
├── core.detection.get_bounded_boxes()
├── CoordinateProcessor.find_closest_match(coords, k=K) [returns top K matches]
│   ├── core.analysis.dict_to_point_list()
│   ├── core.analysis.match_defenses()
│   └── core.analysis.compute_procrustes_similarity()
└── CoordinateProcessor.copy_closest_match_images(matches)
```

## File Structure and Responsibilities

### API Modules

#### `apis/`
- **`google_sheets.py`**: Google Sheets API integration and YouTube link retrieval
- **`sheet_mapper.py`**: YouTuber name to Google Sheets tab mapping configuration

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

### API Integration Phase
1. **`GoogleSheets.get_youtube_link()`**: Main API interface for YouTube link retrieval
2. **`GoogleSheets.process_file_name()`**: Parses filenames to extract YouTuber names and base IDs
3. **`GoogleSheets.get_range()`**: Maps YouTuber names to Google Sheets tab names
4. **`GoogleSheets.youtuber_helper()`**: Searches sheet data for matching base IDs

### Workflow Orchestration
1. **`CoordinateProcessor.find_closest_match()`**: Manages the matching process
2. **`CoordinateProcessor.copy_closest_match_image()`**: Handles result copying

## Data Flow

```
Input Image → YOLO Detection → Coordinate Extraction → 
Similarity Analysis → Closest Match → YouTube Link Retrieval → Result Generation
```

## Google Sheets Integration Details

### Filename Format
Training data filenames follow the pattern: `{YOUTUBER}-{SEASON}-{EPISODE}_{HASH}.{EXT}`

**Examples:**
- `C-SILU-12-11_adasdas.png` → YouTuber: "C-SILU", Base ID: "C-SILU-12-11"
- `AV-15-3_xyz123.jpg` → YouTuber: "AV", Base ID: "AV-15-3"

### YouTuber Mapping
The `sheet_mapper.py` file contains mappings from short names to full sheet names:
```python
mapper = {
    "C-SILU": "Clash SILU",
    "Michael329": "Michael329", 
    "AV": "Aco Vio",
    "HTC": "Hooked To Clash"
}
```

### API Workflow
1. **Parse Filename**: Extract YouTuber name and base ID
2. **Map to Sheet**: Use mapper to get Google Sheets tab name
3. **API Call**: Fetch data from specific sheet range (columns A:D)
4. **Search**: Find row where column A matches the base ID
5. **Return**: YouTube link from column D

### Environment Setup
Requires `SHEETS_API_KEY` environment variable with Google Sheets API key.

## Output Files

- `data/output/output_analysis.json`: Detection results and coordinates
- `data/output/output_boxes_only.jpg`: Annotated input image
- `data/output/closest_match_*.jpg`: Best matching training image
- `data/output/closest_match_*.txt`: Best matching training labels
- **YouTube Tutorial Link**: Retrieved via Google Sheets API for matched base
