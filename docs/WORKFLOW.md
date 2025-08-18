# COC Detection and Analysis Workflow

## Overview

This document describes the complete workflow for the COC (Clash of Clans) detection and analysis system in the monorepo structure. The system supports both web API and command-line interfaces for maximum flexibility.

## Workflow Steps

### 1. Preprocessing (One-time setup)
**Script**: `scripts/process_labels.py`

- Processes all training label files in `data/train/labels/`
- Extracts coordinate information relative to Town Hall (class ID 11)
- Generates `data/analysis/coordinate_analysis.json` for matching

### 2A. Web API Workflow (Recommended)
**Flask App**: `app.py`

#### Step 2A.1: Start Flask Server
```bash
python app.py
```
Server starts at `http://localhost:5000` with CORS enabled for frontend integration.

#### Step 2A.2: Web Interface Access
- **GET** `http://localhost:5000/match_base` - Serves HTML upload interface
- **POST** `http://localhost:5000/match_base` - Processes image uploads

#### Step 2A.3: Image Upload Processing
1. **File Validation**: Checks file format (jpg, png, bmp, tiff, webp, gif)
2. **Size Validation**: Ensures file size ≤ 16MB
3. **Format Conversion**: Converts Flask file object to OpenCV image array
   ```python
   file_data = file.read()
   nparr = np.frombuffer(file_data, np.uint8)
   image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
   ```
4. **Processing**: Calls `main(image)` function with OpenCV array

#### Step 2A.4: API Response Format
```json
{
  "message": "Image processed successfully",
  "status": "success",
  "file_info": {
    "original_filename": "base.jpg",
    "upload_time": "2024-01-18T22:33:28"
  },
  "results": [
    [0.123456, "match1.jpg", "https://youtube.com/watch?v=xyz"],
    [0.234567, "match2.jpg", "https://youtube.com/watch?v=abc"],
    [0.345678, "match3.jpg", null]
  ],
  "next_steps": "COC base analysis completed"
}
```

#### Step 2A.5: Frontend Display
- **Match Cards**: Each result displayed in styled cards
- **Ranking**: Numbered badges (1, 2, 3, etc.)
- **Disparity Scores**: Visual similarity metrics
- **YouTube Links**: Clickable buttons opening in new tabs
- **Error Handling**: User-friendly error messages

### 2B. Command Line Workflow
**Script**: `scripts/main.py`

#### Step 2B.1: Initialize Components
- **YOLODetector**: Loads the trained model from `models/yolo/best.pt`
- **CoordinateProcessor**: Loads analysis data from `data/analysis/coordinate_analysis.json`

#### Step 2B.2: Image Processing
- Loads input image from `data/input/test.jpg`
- Runs YOLO detection using `YOLODetector.detect_from_array()`

#### Step 2B.3: Coordinate Extraction
- Uses `core.detection.get_bounded_boxes()` to:
  - Extract bounding boxes and class IDs
  - Calculate relative coordinates from Town Hall (class 11)
  - Generate annotated output image
  - Save detection results to JSON

#### Step 2B.4: Top-K Similarity Matching
- Uses `CoordinateProcessor.find_closest_match(coords, k=K)` to:
  - Convert coordinates to point lists
  - Apply Hungarian algorithm for optimal matching
  - Compute Procrustes similarity analysis
  - Find the top K closest matching training examples
  - Return sorted list of matches with YouTube links

#### Step 2B.5: Result Generation
- Copies top K matching image and label files to `data/output/`
- Files are named `match_1_*`, `match_2_*`, etc. (ranked by similarity)
- Saves analysis results and annotated images
- Displays YouTube tutorial links for all matched base layouts

## Function Call Chain

### Web API Call Chain
```
app.py::match_base() [POST]
├── Flask file validation and conversion
├── cv2.imdecode() [convert to OpenCV array]
├── scripts.main::main(image)
│   ├── core.detection.YOLODetector.__init__()
│   ├── core.analysis.CoordinateProcessor.__init__()
│   ├── apis.google_sheets.GoogleSheets.__init__()
│   ├── YOLODetector.detect_from_array()
│   ├── core.detection.get_bounded_boxes()
│   ├── CoordinateProcessor.find_closest_match(coords, k=K)
│   │   ├── core.analysis.dict_to_point_list()
│   │   ├── core.analysis.match_defenses()
│   │   └── core.analysis.compute_procrustes_similarity()
│   └── CoordinateProcessor.copy_closest_match_images(matches)
└── Flask JSON response with results
```

### Command Line Call Chain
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

### Web Application
- **`app.py`**: Flask web server and API endpoints
- **`test_upload.html`**: Web interface for image uploads

### Data Organization
- **`data/input/`**: Input images for analysis (command line)
- **`data/test_upload/`**: Uploaded images from web API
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

### Web API Data Flow
```
Web Upload → Flask Validation → OpenCV Conversion → YOLO Detection → 
Coordinate Extraction → Similarity Analysis → Closest Match → 
YouTube Link Retrieval → JSON Response → Frontend Display
```

### Command Line Data Flow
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

## Quick Start Guide

### For Web Interface Users
1. **Start server**: `python app.py`
2. **Open browser**: Go to `http://localhost:5000/match_base`
3. **Upload image**: Drag and drop or select COC base screenshot
4. **View results**: See matches with YouTube links

### For Developers
1. **API endpoint**: `POST /match_base` with `multipart/form-data`
2. **Response format**: JSON with results array
3. **Integration**: Use fetch API or curl for testing
4. **CORS**: Enabled for cross-origin requests

## Output Files

### Web API Output
- **JSON Response**: Real-time results with YouTube links
- **Frontend Display**: Interactive cards with clickable links
- **No File Storage**: Results returned directly to client

### Command Line Output
- `data/output/output_analysis.json`: Detection results and coordinates
- `data/output/output_boxes_only.jpg`: Annotated input image
- `data/output/closest_match_*.jpg`: Best matching training image
- `data/output/closest_match_*.txt`: Best matching training labels
- **YouTube Tutorial Link**: Retrieved via Google Sheets API for matched base

## Web API Configuration

### Flask Settings
```python
app.config['DEBUG'] = True
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['UPLOAD_FOLDER'] = 'data/test_upload'
```

### Supported Image Formats
- **JPG/JPEG** ✓
- **PNG** ✓
- **BMP** ✓
- **TIFF** ✓
- **WEBP** ✓
- **GIF** ✓

### CORS Configuration
Enabled for all origins to support frontend integration:
```python
from flask_cors import CORS
CORS(app)
```

### Error Handling
- **File validation errors**: 400 Bad Request
- **Processing errors**: 500 Internal Server Error
- **Missing files**: 404 Not Found
- **User-friendly messages**: Detailed error descriptions
