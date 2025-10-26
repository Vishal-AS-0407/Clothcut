# Installation Guide

## Quick Start (Windows)

1. **Install Python** (if not already installed)
   - Download Python 3.8+ from https://www.python.org/downloads/
   - During installation, check "Add Python to PATH"

2. **Open Command Prompt** in this folder
   - Press `Shift + Right Click` in this folder
   - Select "Open PowerShell window here" or "Open Command window here"

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Application**

   **Option A: Double-click `run_app.bat`**

   **Option B: Run manually**
   ```bash
   streamlit run app.py
   ```

5. **Access the App**
   - The app will automatically open in your browser
   - If not, navigate to: http://localhost:8501

## Troubleshooting Installation

### Issue: "pip not recognized"
**Solution**:
```bash
python -m pip install -r requirements.txt
```

### Issue: Permission denied
**Solution**: Run Command Prompt as Administrator

### Issue: Dependencies fail to install
**Solution**: Install individually:
```bash
pip install streamlit
pip install plotly
pip install shapely
pip install numpy
pip install pandas
pip install kaleido
```

### Issue: Shapely installation fails on Windows
**Solution**: Install pre-built wheel:
```bash
pip install --upgrade pip
pip install shapely --use-pep517
```

Or download from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#shapely

## Verifying Installation

Run this command to verify all packages are installed:
```bash
python -c "import streamlit, plotly, shapely, numpy, pandas; print('All packages installed successfully!')"
```

## First Run Checklist

✓ Python 3.8+ installed
✓ All dependencies installed via pip
✓ No error messages when running app
✓ Browser opens to localhost:8501
✓ App interface loads correctly

## Getting Help

If you encounter issues:
1. Check the error message in the terminal
2. Verify Python version: `python --version`
3. Verify pip version: `pip --version`
4. Try upgrading pip: `python -m pip install --upgrade pip`
5. Create a fresh virtual environment (see below)

## Using Virtual Environment (Recommended)

For a clean installation:

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

## System Requirements

- **OS**: Windows 10+, macOS 10.14+, or Linux
- **Python**: 3.8 or higher
- **RAM**: 2GB minimum, 4GB recommended
- **Disk**: 500MB for dependencies
- **Browser**: Chrome, Firefox, Safari, or Edge (latest versions)

## Performance Notes

- First run may be slower as Streamlit builds cache
- Optimization time depends on:
  - Number of patterns (more = slower)
  - Beam width (higher = slower but better results)
  - Rotation step (smaller = slower but more precise)

## Updating the Application

To update dependencies:
```bash
pip install --upgrade -r requirements.txt
```

---

**You're ready to go! Run the app and start optimizing!** ✂️
