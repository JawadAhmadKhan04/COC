# COC Detection and Analysis System

A monorepo-structured system for Clash of Clans object detection and similarity analysis using YOLO and Procrustes analysis.

## 🎯 Overview

This system uses computer vision and machine learning to analyze Clash of Clans screenshots, detect objects, and find similar base layouts from a training dataset. It combines YOLO object detection with Hungarian algorithm matching and Procrustes analysis for shape similarity.

## 🏗️ Project Structure

```
COC/
├── core/                    # Core business logic and algorithms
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
└── tests/                  # Test files (future)
```

## ✨ Features

- **🎯 YOLO Object Detection**: Detect and classify objects in Clash of Clans screenshots
- **📐 Coordinate Analysis**: Extract relative positions based on Town Hall location (class 11)
- **🔍 Similarity Matching**: Find closest matching layouts using Hungarian algorithm and Procrustes analysis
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

## 📖 Usage

### 1. Preprocess Training Data (One-time setup)
```bash
python scripts/process_labels.py
```
This processes all training label files and generates the coordinate analysis database at `data/analysis/coordinate_analysis.json`.

### 2. Run Main Analysis
```bash
python scripts/main.py
```

This runs the complete workflow:
1. Loads YOLO model from `models/yolo/best.pt`
2. Processes input image from `data/input/`
3. Extracts coordinates relative to Town Hall
4. Finds closest match from training data
5. Generates results in `data/output/`

### 3. Using as a Package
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
        disparity, filename = processor.find_closest_match(coords)
```

## 🔄 Workflow Overview

1. **Input**: Screenshot image placed in `data/input/`
2. **Detection**: YOLO model detects objects (buildings, defenses, etc.)
3. **Coordinate Extraction**: Calculate relative positions from Town Hall
4. **Similarity Analysis**: Compare against training database using:
   - Hungarian algorithm for optimal point matching
   - Procrustes analysis for shape similarity
5. **Output**: Results saved to `data/output/`:
   - `output_analysis.json`: Detection results and coordinates
   - `output_boxes_only.jpg`: Annotated image with bounding boxes
   - `closest_match_*.jpg`: Best matching training image
   - `closest_match_*.txt`: Best matching training labels

## 🧠 Key Algorithms

### Detection Phase
- **YOLO v8**: Object detection and classification
- **Coordinate Extraction**: Relative positioning from Town Hall reference

### Analysis Phase
- **Hungarian Algorithm**: Optimal bipartite matching between point sets
- **Procrustes Analysis**: Shape similarity comparison after optimal alignment
- **Similarity Scoring**: Exponential decay function for disparity-to-similarity conversion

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
