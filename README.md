# AdvanceCut: Cloth Cutting Optimization Application

An interactive web application for optimizing cloth cutting layouts using advanced 2D nesting algorithms.

## Features

- **🎯 Quick Demo Mode**: Predefined scenarios for instant demonstrations
- **✏️ Custom Input Mode**: Create your own cloth sheets and pattern configurations
- **📊 Interactive Visualizations**: Beautiful Plotly-based layouts with zoom, pan, and hover details
- **💾 Multiple Export Formats**: CSV, JSON, text reports, and coordinates
- **🔲 Rich Shape Library**: Rectangles, L-shapes, T-shapes, hexagons, stars, triangles, and more
- **⚙️ Configurable Parameters**: Adjust rotation steps and beam width for optimization

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download this repository**

2. **Navigate to the application directory**
   ```bash
   cd cloth-cutting-app
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Start the Streamlit app:

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Usage Guide

### Quick Demo Mode

1. Select **"🎯 Quick Demo"** from the sidebar
2. Choose a predefined scenario from the dropdown:
   - **Simple Rectangles**: Basic rectangular patterns
   - **Complex Shapes Showcase**: T-shapes, L-shapes, hexagons, stars
   - **High Density Challenge**: Many small pieces (stress test)
   - **Multi-Color Real World**: Realistic multi-color scenario
   - **Geometric Shapes Showcase**: Various geometric patterns
3. Click **"🚀 Run Demo"**
4. View results in the main area

### Custom Input Mode

1. Select **"✏️ Custom Input"** from the sidebar

2. **Choose Algorithm Mode**:
   - **Quality Mode** 🎯: Best placement quality using pure AdvanceCut (may not place all patterns)
   - **Guaranteed Mode** ✅: **100% success rate** - Uses AdvanceCut first, then BLF fallback for remaining patterns
   - **Aggressive Mode** ⚡: Relaxed constraints for higher success rate (more rotations, wider beam search)

3. Configure algorithm parameters (optional):
   - **Rotation Step**: Angular increment for rotation attempts (15-90°)
   - **Beam Width**: Number of solutions to explore (1-5)
   - **Pattern Spacing**: Gap between patterns in units (0-10) ⭐ **NEW!**
     - `0` = Patterns touching (maximum utilization)
     - `1-3` = Small gap for cutting blade clearance
     - `5-10` = Large gap for safety margins or seam allowances

4. **Define Cloth Sheets**:
   - Enter width, height, and color
   - Click "➕ Add Cloth Sheet"
   - Add multiple sheets as needed

5. **Define Patterns**:
   - Select shape type (Rectangle, Square, L-Shape, T-Shape, etc.)
   - Configure shape-specific parameters
   - Set pattern name, color, and quantity
   - Click "➕ Add Pattern"
   - Add multiple pattern types as needed

6. Click **"🎯 Optimize Cutting"**

> **💡 Tip**: Use **Guaranteed Mode** if you absolutely need all patterns placed. It combines the quality of AdvanceCut with a simple fallback algorithm for 100% success.

### Viewing Results

Results are displayed in three tabs:

1. **🎨 Layout Visualization**
   - Interactive Plotly chart showing pattern placements
   - Hover over patterns to see details
   - Toggle grid and labels
   - Zoom and pan for detailed inspection

2. **📈 Metrics Dashboard**
   - Utilization and success rate gauges
   - Pattern distribution pie chart
   - Quality metrics bar chart

3. **💾 Export**
   - Download results in various formats:
     - CSV: Tabular placement data
     - JSON: Complete configuration and results
     - Text Report: Human-readable summary
     - Coordinates: Detailed vertex coordinates

## Understanding the Results

### Metrics Explained

- **Utilization**: Percentage of cloth area used (higher is better)
- **Success Rate**: Percentage of patterns successfully placed (aim for 100%)
- **Patterns Placed**: Number of patterns placed vs. total requested
- **Computation Time**: Time taken for optimization
- **Quality Score**: Overall placement quality (considers touching edges, corners, etc.)

### Visualization Features

- **Color Coding**: Each pattern type has a unique color
- **Interactive Hover**: Hover over patterns to see:
  - Pattern name and area
  - Rotation angle
  - Position coordinates
  - Quality score
- **Sheet Information**: Each sheet displays:
  - Utilization percentage
  - Number of patterns placed
  - Sheet dimensions

## Algorithm Overview

### Three Algorithm Modes

#### Quality Mode (Standard AdvanceCut)
Uses the full AdvanceCut algorithm with:
1. **No-Fit Polygon (NFP)**: Geometric method for precise placement
2. **Beam Search**: Explores multiple placement sequences
3. **Gravity Simulation**: Settles pieces naturally to bottom-left
4. **Quality Scoring**: Prioritizes corner and edge placements
5. **Color Matching**: Ensures patterns match cloth sheet colors

**Best for**: Maximum quality placements, research, demonstrations

#### Guaranteed Mode (Hybrid: AdvanceCut + BLF Fallback) ⭐ **RECOMMENDED**
Two-phase approach:
1. **Phase 1**: Run AdvanceCut algorithm for quality placements
2. **Phase 2**: If success < 100%, use Bottom-Left-Fill for remaining patterns
3. **Result**: Guaranteed 100% placement rate (if theoretically possible)

**Best for**: Production use, when all patterns must be placed

#### Aggressive Mode (Relaxed AdvanceCut)
Modified AdvanceCut with:
- More rotation angles (finer granularity)
- Larger beam width (more exploration)
- Relaxed quality constraints
- Better success rate than Quality mode

**Best for**: When you need high success without fallback

## Project Structure

```
cloth-cutting-app/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md              # This file
│
├── core/                  # Core algorithm
│   ├── advancecut_engine.py
│   └── geometry_utils.py
│
├── shapes/                # Shape library
│   ├── shape_library.py
│   └── demo_scenarios.py
│
├── visualization/         # Visualization
│   ├── plotly_renderer.py
│   └── export_utils.py
│
└── ui/                    # UI components
```

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version: `python --version` (should be 3.8+)

2. **Visualization Not Showing**
   - Clear Streamlit cache: Click "Clear cache" in the hamburger menu
   - Refresh the page

3. **Optimization Taking Too Long**
   - Reduce beam width to 1 or 2
   - Increase rotation step to 45° or 90°
   - Reduce number of patterns

4. **Patterns Not Placing**
   - Check color matching (patterns must match cloth sheet colors)
   - Ensure patterns fit within cloth dimensions
   - Try reducing pattern sizes or quantities

## Advanced Tips

### Optimizing Performance

- **Fast Results**: Use beam width = 1, rotation step = 90°
- **Better Quality**: Use beam width = 3-5, rotation step = 15-30°
- **Balanced**: Use beam width = 2, rotation step = 30° (default)

### Creating Custom Shapes

For custom shapes not in the library, you can modify `shapes/shape_library.py` to add new shape types.

### Exporting for Manufacturing

The coordinate export provides exact vertex positions for CNC cutting machines or manual layout.

## License

This project is created by Vishal for educational and research purposes.

## Support

For issues, questions, or suggestions, please contact the developer.

## Acknowledgments

- Built with Streamlit for the web interface
- Plotly for interactive visualizations
- Shapely for geometric operations
- Based on advanced 2D nesting research

---

**Made with ❤️ using AdvanceCut Algorithm**
