# Quick Reference Guide

## Running the App

```bash
streamlit run app.py
```

Or double-click `run_app.bat` (Windows)

---

## Demo Scenarios Overview

| Scenario | Difficulty | Patterns | Best For |
|----------|-----------|----------|----------|
| **Simple Rectangles** | Easy | 14 rectangles | Quick demos, learning interface |
| **Complex Shapes** | Hard | 20+ mixed shapes | Showcasing algorithm capability |
| **High Density** | Stress | 57 small pieces | Performance testing |
| **Multi-Color Real World** | Medium | 15 mixed patterns | Realistic scenarios |
| **Geometric Showcase** | Medium | Stars, hexagons | Shape variety demo |

---

## Shape Types Available

### Basic Shapes
- **Rectangle**: Width × Height
- **Square**: Size
- **Triangle**: Base, Height, Type (isosceles/right/equilateral)
- **Trapezoid**: Bottom width, Top width, Height

### Complex Shapes
- **L-Shape**: Width, Height, Thickness
- **T-Shape**: Width, Height, Stem width, Top height
- **Hexagon**: Size, Regular (true/false)
- **5-Point Star**: Size, Inner radius ratio
- **6-Point Star**: Size, Inner radius ratio

### Custom Shapes
- Define your own by providing vertex coordinates

---

## Parameter Tuning Guide

### Rotation Step
- **90°**: Very fast, limited rotations (0°, 90°, 180°, 270°)
- **45°**: Fast, good coverage (8 rotations)
- **30°**: Balanced (12 rotations) - **RECOMMENDED**
- **15°**: Slower, best precision (24 rotations)

### Beam Width
- **1**: Fastest, greedy approach
- **2**: Balanced speed/quality - **RECOMMENDED**
- **3**: Better quality, moderate speed
- **4-5**: Best quality, slower

### Recommended Combinations

**Quick Demo** (fast results):
- Rotation: 45-90°
- Beam Width: 1-2

**Production Use** (balanced):
- Rotation: 30°
- Beam Width: 2-3

**Research/Optimization** (best results):
- Rotation: 15-30°
- Beam Width: 3-5

---

## Color Matching Rules

⚠️ **Important**: Patterns can only be placed on cloth sheets of the same color!

**Available Colors**:
- Red
- Blue
- Green
- Yellow
- Orange
- Purple

**Example**:
- Red patterns → Red cloth only
- Blue patterns → Blue cloth only
- etc.

---

## Interpreting Results

### Utilization Percentage
- **< 50%**: Low utilization, lots of waste
- **50-70%**: Moderate utilization
- **70-85%**: Good utilization
- **85-95%**: Excellent utilization
- **> 95%**: Outstanding (rare, depends on pattern fit)

### Success Rate
- **100%**: All patterns placed successfully ✅
- **90-99%**: Most patterns placed, check constraints
- **< 90%**: Issues - patterns too large or wrong colors

### Quality Score
Higher is better. Considers:
- Edge and corner placements
- Touching adjacent patterns
- Bottom-left positioning
- Minimal waste

---

## Export Format Guide

### CSV Format
- **Best for**: Excel, data analysis
- **Contains**: Position, rotation, area, quality metrics
- **Use case**: Statistical analysis, reporting

### JSON Format
- **Best for**: Reloading configurations, API integration
- **Contains**: Complete configuration + results
- **Use case**: Saving/loading scenarios, automation

### Text Report
- **Best for**: Human reading, presentations
- **Contains**: Summary statistics, pattern breakdown
- **Use case**: Documentation, sharing results

### Coordinates
- **Best for**: CNC machines, precise manufacturing
- **Contains**: Exact vertex positions for each pattern
- **Use case**: Manufacturing, laser cutting

---

## Common Patterns

### Clothing Patterns
```
T-Shape: Shirt body
L-Shape: Sleeve pieces
Rectangle: Pockets, collars
Triangle: Gussets
```

### Furniture/Upholstery
```
Rectangle: Cushions
Trapezoid: Seat backs
Complex shapes: Armrests
```

### Industrial Cutting
```
Multiple rectangles: Panels
Mixed shapes: Custom parts
High density: Small components
```

---

## Keyboard Shortcuts (Streamlit)

- `Ctrl + R`: Refresh app
- `C`: Clear cache
- `?`: Show keyboard shortcuts

---

## Performance Tips

**For Large Jobs**:
1. Start with quick settings to verify configuration
2. Then increase precision (lower rotation step, higher beam width)
3. Consider splitting very large jobs into batches

**For Best Quality**:
1. Use rotation step = 15-30°
2. Use beam width = 3-5
3. Add small "filler" patterns to fill gaps

**For Fastest Results**:
1. Use rotation step = 45-90°
2. Use beam width = 1-2
3. Limit pattern variety

---

## Troubleshooting Quick Fixes

### Patterns Not Placing
- ✓ Check color matching
- ✓ Verify patterns fit within cloth dimensions
- ✓ Try reducing pattern sizes
- ✓ Add more cloth sheets

### App Running Slow
- ✓ Reduce beam width to 1-2
- ✓ Increase rotation step to 45-90°
- ✓ Reduce number of patterns
- ✓ Close other browser tabs

### Visualization Not Showing
- ✓ Refresh page (Ctrl + R)
- ✓ Clear Streamlit cache
- ✓ Check browser console for errors

### Low Utilization
- ✓ Add more patterns to fill space
- ✓ Try different pattern sizes
- ✓ Use smaller rotation step
- ✓ Increase beam width

---

## Contact & Support

For detailed help, see:
- `README.md` - Full documentation
- `INSTALL.md` - Installation guide
- Streamlit logs in terminal - Error messages

---

**Happy Optimizing!** ✂️
