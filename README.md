# COC Detection and Analysis System

A monorepo-structured system for Clash of Clans object detection and similarity analysis using YOLO and Procrustes analysis.

## 🎯 Overview

This system uses computer vision and machine learning to analyze Clash of Clans screenshots, detect objects, and find similar base layouts from a training dataset. It combines YOLO object detection with Hungarian algorithm matching and Procrustes analysis for shape similarity.

## 🏗️ Project Structure

```
COC/
├── apis/                   # External API integrations
│   ├── google_sheets.py    # Google Sheets API integration
│   └── sheet_mapper.py     # YouTuber name to sheet mapping
├── core/                   # Core business logic and algorithms
│   ├── detection/          # YOLO detection and coordinate extraction
│   │   ├── bounded_boxes.py    # Coordinate extraction logic
│   │   └── yolo_detector.py    # YOLO model wrapper
│   ├── analysis/           # Coordinate analysis and matching
│   │   ├── hungarian_procrustes.py  # Mathematical algorithms
│   │   └── coordinate_processor.py  # High-level processing logic
│   └── utils/              # Utility functions
├── data/                   # All data-related files
│   ├── input/              # Input images for analysis
│   ├── output/             # Analysis results and outputs
│   ├── test_upload/        # Web API uploaded images
│   ├── train/              # Training data (images and labels)
│   │   ├── images/         # Training images
│   │   └── labels/         # YOLO format label files
│   └── analysis/           # Processed analysis data
├── models/                 # ML models and configurations
│   └── yolo/               # YOLO model files
│       ├── best.pt         # Trained YOLO model
│       └── config.txt      # Model configuration
├── scripts/                # Executable scripts and entry points
│   ├── main.py             # Main analysis workflow
│   └── process_labels.py   # Label preprocessing
├── docs/                   # Documentation
│   └── WORKFLOW.md         # Detailed workflow documentation
├── app.py                  # Flask web API server
├── test_upload.html        # Web interface for image uploads
└── tests/                  # Test files (future)
```

## ✨ Features

- **🎯 YOLO Object Detection**: Detect and classify objects in Clash of Clans screenshots
- **📐 Coordinate Analysis**: Extract relative positions based on Town Hall location (class 11)
- **🔍 Similarity Matching**: Find closest matching layouts using Hungarian algorithm and Procrustes analysis
- **🌐 Flask Web API**: RESTful API for image upload and analysis with web interface
- **🖼️ Web Interface**: Beautiful HTML interface for drag-and-drop image uploads
- **🔗 Google Sheets Integration**: Fetch YouTube links for matched base layouts from organized spreadsheets
- **🧩 Modular Architecture**: Clean separation of concerns with reusable components
- **📊 Comprehensive Output**: Annotated images, coordinate data, and matching results

## 🚀 Installation

### Prerequisites
- Python >= 3.12
- pip or uv package manager

### Setup
1. Clone the repository:
```bash
git clone <repository-url>
cd COC
```

2. Install dependencies:
```bash
pip install -e .
# or using uv
uv pip install -e .
```

3. Install additional Flask dependencies:
```bash
# Using uv (recommended)
uv add flask flask-cors

# Or using pip
pip install flask flask-cors
```

3. Set up environment variables for Google Sheets API:
```bash
# Create a .env file in the project root
echo "SHEETS_API_KEY=your_google_sheets_api_key_here" > .env
```

**Note**: To get a Google Sheets API key:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Sheets API
4. Create credentials (API Key)
5. Add the API key to your `.env` file

## 📖 Usage

### 1. Preprocess Training Data (One-time setup)
```bash
python scripts/process_labels.py
```
This processes all training label files and generates the coordinate analysis database at `data/analysis/coordinate_analysis.json`.

### 2. Web API (Recommended)

#### Start the Flask Server
```bash
python app.py
```

The server will start at `http://localhost:5000`

#### Use the Web Interface
1. **Open your browser** and go to `http://localhost:5000/match_base`
2. **Upload an image** using the drag-and-drop interface
3. **View results** with YouTube links displayed directly in the browser

#### API Endpoints
- **GET** `/` - API information and available endpoints
- **GET** `/match_base` - Web upload interface
- **POST** `/match_base` - Upload image for analysis

#### Example API Usage
```bash
# Upload image via curl
curl -X POST -F "image=@your_coc_base.jpg" http://localhost:5000/match_base
```

#### JavaScript Frontend Integration
```javascript
const formData = new FormData();
formData.append('image', fileInput.files[0]);

fetch('/match_base', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log('Results:', data.results);
    // data.results contains array of [disparity, filename, youtube_link]
});
```

### 3. Command Line Analysis
```bash
python scripts/main.py
```

This runs the complete workflow:
1. Loads YOLO model from `models/yolo/best.pt`
2. Processes input image from `data/input/`
3. Extracts coordinates relative to Town Hall
4. Finds closest match from training data
5. Generates results in `data/output/`

### 4. Using as a Package
```python
from core.detection import YOLODetector
from core.analysis import CoordinateProcessor

# Initialize components
detector = YOLODetector("models/yolo/best.pt")
processor = CoordinateProcessor("data/analysis/coordinate_analysis.json")

# Run detection
results, error = detector.detect("data/input/test.jpg")
if not error:
    coords, success, error = get_bounded_boxes(results, "test.png", image)
    if success:
        # Get top 3 closest matches
        top_matches = processor.find_closest_match(coords, k=3)
        
        for i, (disparity, filename, youtube_link) in enumerate(top_matches, 1):
            print(f"Match #{i}: {filename}")
            print(f"  Disparity: {disparity:.6f}")
            print(f"  YouTube: {youtube_link if youtube_link else 'Not available'}")
```

## 🔄 Workflow Overview

### Web API Workflow
1. **Upload**: Image uploaded via web interface or API call
2. **Processing**: Flask server receives and validates image
3. **Detection**: YOLO model detects objects (buildings, defenses, etc.)
4. **Coordinate Extraction**: Calculate relative positions from Town Hall
5. **Similarity Analysis**: Compare against training database using:
   - Hungarian algorithm for optimal point matching
   - Procrustes analysis for shape similarity
6. **Top-K Matching**: Return the K most similar base layouts (configurable)
7. **Response**: JSON response with results and YouTube links
8. **Display**: Web interface shows results with clickable YouTube links

### Command Line Workflow
1. **Input**: Screenshot image placed in `data/input/`
2. **Detection**: YOLO model detects objects (buildings, defenses, etc.)
3. **Coordinate Extraction**: Calculate relative positions from Town Hall
4. **Similarity Analysis**: Compare against training database using:
   - Hungarian algorithm for optimal point matching
   - Procrustes analysis for shape similarity
5. **Top-K Matching**: Return the K most similar base layouts (configurable)
6. **Output**: Results saved to `data/output/`:
   - `output_analysis.json`: Detection results and coordinates
   - `output_boxes_only.jpg`: Annotated image with bounding boxes
   - `match_1_*.jpg`, `match_2_*.jpg`, etc.: Top K matching training images
   - `match_1_*.txt`, `match_2_*.txt`, etc.: Top K matching training labels
   - **YouTube Tutorial Links**: Displayed in console for each match

## 🧠 Key Algorithms

### Detection Phase
- **YOLO v8**: Object detection and classification
- **Coordinate Extraction**: Relative positioning from Town Hall reference

### Analysis Phase
- **Hungarian Algorithm**: Optimal bipartite matching between point sets
- **Procrustes Analysis**: Shape similarity comparison after optimal alignment
- **Similarity Scoring**: Exponential decay function for disparity-to-similarity conversion

### API Integration
- **Google Sheets API**: Retrieve YouTube tutorial links for matched base layouts
- **Filename Parsing**: Extract YouTuber names and base IDs from training filenames
- **Sheet Mapping**: Map YouTuber names to corresponding Google Sheets tabs

## 📊 Output Format

### Detection Results (`output_analysis.json`)
```json
{
  "test2.png": {
    "coordinates": {
      "id_1": [{"x": 0.053, "y": 0.134}, ...],
      "id_3": [{"x": -0.245, "y": 0.055}, ...]
    }
  }
}
```

### Class IDs
- **Class 11**: Town Hall (reference point)
- **Classes 1-10, 12-14**: Various buildings and defenses
- All coordinates are normalized and relative to Town Hall position

## 🛠️ Development

### Adding New Features
1. **Core algorithms**: Add to `core/`
2. **New scripts**: Add to `scripts/`
3. **Documentation**: Add to `docs/`
4. **Tests**: Add to `tests/`

### Code Organization Benefits
- **Modularity**: Clear separation between detection, analysis, and utilities
- **Reusability**: Core components can be imported independently
- **Maintainability**: Related functionality grouped together
- **Scalability**: Easy to extend with new algorithms or features

## 📋 Requirements

- **Python**: >= 3.12
- **OpenCV**: Image processing and visualization
- **Ultralytics**: YOLO model inference
- **NumPy**: Numerical computations
- **SciPy**: Scientific computing (Hungarian algorithm, Procrustes analysis)
- **Pandas**: Data manipulation
- **OpenPyXL**: Excel file support
- **Requests**: HTTP client for API calls
- **Python-dotenv**: Environment variable management
- **Flask**: Web framework for API server
- **Flask-CORS**: Cross-Origin Resource Sharing support

## 📚 Documentation

- **[WORKFLOW.md](docs/WORKFLOW.md)**: Detailed technical workflow documentation
- **Function documentation**: Inline docstrings in all modules
- **Type hints**: Full type annotation support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](#license) file for details.

### Apache License 2.0

```
Copyright 2024 COC Detection and Analysis System

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

## 🏆 Acknowledgments

- **Ultralytics**: For the excellent YOLO implementation
- **OpenCV**: For computer vision capabilities
- **SciPy**: For scientific computing algorithms
- **Clash of Clans**: For providing an interesting computer vision challenge

## 📞 Support

If you encounter any issues or have questions:

1. Check the [documentation](docs/WORKFLOW.md)
2. Search existing [issues](../../issues)
3. Create a [new issue](../../issues/new) if needed

---

**Made with ❤️ for the Clash of Clans community**
