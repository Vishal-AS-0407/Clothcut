"""
AdvanceCut: Cloth Cutting Optimization Application
===================================================

Interactive web application for cloth cutting optimization using the AdvanceCut algorithm.

Author: Vishal
"""

import streamlit as st
import sys
from pathlib import Path

# Add modules to path
sys.path.append(str(Path(__file__).parent))

from core import AdvanceCutEngine, ClothSheet, Pattern, HybridOptimizer
from shapes import ShapeLibrary, ShapeType, DemoScenarios
from visualization import PlotlyRenderer, ExportUtils
import json


# Page configuration
st.set_page_config(
    page_title="AdvanceCut - Cloth Cutting Optimizer",
    page_icon="✂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #145a8c;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'optimization_result' not in st.session_state:
        st.session_state.optimization_result = None
    if 'cloth_sheets' not in st.session_state:
        st.session_state.cloth_sheets = []
    if 'patterns' not in st.session_state:
        st.session_state.patterns = []
    if 'current_mode' not in st.session_state:
        st.session_state.current_mode = 'demo'


def render_header():
    """Render application header"""
    st.markdown('<h1 class="main-header">✂️ AdvanceCut: Intelligent Cloth Cutting Optimizer</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Advanced 2D nesting algorithm for optimal fabric utilization</p>', unsafe_allow_html=True)


def render_mode_selector():
    """Render mode selection tabs"""
    return st.sidebar.radio(
        "Select Mode",
        ["🎯 Quick Demo", "✏️ Custom Input", "📁 Load Configuration"],
        key="mode_selector"
    )


def render_demo_mode():
    """Render Quick Demo mode"""
    st.sidebar.markdown("### Quick Demo Scenarios")
    st.sidebar.markdown("Select a predefined scenario for instant results")

    scenarios = DemoScenarios.get_all_scenarios()
    scenario_options = [s['name'] for s in scenarios]

    selected_scenario = st.sidebar.selectbox(
        "Choose Scenario",
        scenario_options,
        help="Select a predefined test case"
    )

    # Show scenario description
    current_scenario = next(s for s in scenarios if s['name'] == selected_scenario)
    st.sidebar.info(f"**{current_scenario['difficulty']}**\n\n{current_scenario['description']}")

    # Algorithm mode for demo
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Algorithm Mode")
    demo_algorithm_mode = st.sidebar.radio(
        "Demo Strategy",
        ["Quality", "Guaranteed"],
        index=1,  # Default to Guaranteed for demos
        key="demo_mode",
        help="Quality: Standard AdvanceCut\nGuaranteed: 100% success with BLF fallback"
    )

    if st.sidebar.button("🚀 Run Demo", type="primary"):
        run_optimization_from_scenario(current_scenario, demo_algorithm_mode)


def render_custom_input_mode():
    """Render Custom Input mode"""
    st.sidebar.markdown("### Custom Configuration")

    # Algorithm mode selection
    st.sidebar.markdown("#### Algorithm Mode")
    algorithm_mode = st.sidebar.radio(
        "Optimization Strategy",
        ["Quality", "Guaranteed", "Aggressive"],
        help="Quality: Best placement quality\nGuaranteed: 100% success with fallback\nAggressive: Force placement"
    )

    # Show mode description
    if algorithm_mode == "Quality":
        st.sidebar.info("🎯 **Quality Mode**\nOptimal placements using AdvanceCut algorithm. May not place all patterns.")
    elif algorithm_mode == "Guaranteed":
        st.sidebar.success("✅ **Guaranteed Mode**\nUses AdvanceCut first, then BLF fallback for 100% success rate.")
    else:
        st.sidebar.warning("⚡ **Aggressive Mode**\nRelaxed constraints for higher success rate.")

    # Optimization parameters
    st.sidebar.markdown("#### Algorithm Parameters")
    rotation_step = st.sidebar.slider(
        "Rotation Step (degrees)",
        15, 90, 30,
        help="Angular increment for rotation attempts"
    )
    beam_width = st.sidebar.slider(
        "Beam Width",
        1, 5, 2,
        help="Number of best solutions to keep (higher = better but slower)"
    )
    pattern_spacing = st.sidebar.slider(
        "Pattern Spacing",
        0.0, 10.0, 0.0, 0.5,
        help="Distance between patterns (0 = touching, higher = more gap)"
    )

    # Show spacing explanation
    if pattern_spacing > 0:
        st.sidebar.info(f"📏 Spacing: {pattern_spacing} units gap between patterns for cutting blade clearance")

    # Tabs for cloth sheets and patterns
    tab1, tab2 = st.tabs(["📐 Cloth Sheets", "🔲 Patterns"])

    with tab1:
        render_cloth_sheet_input()

    with tab2:
        render_pattern_input()

    # Run optimization button
    st.sidebar.markdown("---")
    if st.sidebar.button("🎯 Optimize Cutting", type="primary"):
        if validate_inputs():
            run_optimization_custom(rotation_step, beam_width, pattern_spacing, algorithm_mode)
        else:
            st.error("Please add at least one cloth sheet and one pattern!")


def render_cloth_sheet_input():
    """Render cloth sheet input form"""
    st.markdown("### Define Cloth Sheets")

    col1, col2, col3 = st.columns(3)

    with col1:
        sheet_width = st.number_input("Width", min_value=10.0, max_value=500.0, value=120.0, step=10.0)
    with col2:
        sheet_height = st.number_input("Height", min_value=10.0, max_value=500.0, value=100.0, step=10.0)
    with col3:
        sheet_color = st.selectbox("Color", ["red", "blue", "green", "yellow", "orange", "purple"])

    if st.button("➕ Add Cloth Sheet"):
        sheet = ClothSheet(
            width=sheet_width,
            height=sheet_height,
            color=sheet_color,
            quantity=1
        )
        st.session_state.cloth_sheets.append(sheet)
        st.success(f"Added {sheet_color} cloth sheet ({sheet_width}×{sheet_height})")

    # Display current sheets
    if st.session_state.cloth_sheets:
        st.markdown("#### Current Cloth Sheets")
        for i, sheet in enumerate(st.session_state.cloth_sheets):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{i+1}. {sheet.color} - {sheet.width}×{sheet.height} ({sheet.area:.0f} sq units)")
            with col2:
                if st.button("🗑️", key=f"delete_sheet_{i}"):
                    st.session_state.cloth_sheets.pop(i)
                    st.rerun()


def render_pattern_input():
    """Render pattern input form"""
    st.markdown("### Define Patterns")

    # Shape type selection
    shape_type = st.selectbox(
        "Shape Type",
        [s.value for s in ShapeType],
        help="Select the type of shape for this pattern"
    )

    # Dynamic parameters based on shape type
    shape_enum = next(s for s in ShapeType if s.value == shape_type)
    params = {}

    if shape_enum == ShapeType.RECTANGLE:
        col1, col2 = st.columns(2)
        with col1:
            params['width'] = st.number_input("Width", min_value=5.0, value=30.0, step=5.0)
        with col2:
            params['height'] = st.number_input("Height", min_value=5.0, value=20.0, step=5.0)

    elif shape_enum == ShapeType.SQUARE:
        params['size'] = st.number_input("Size", min_value=5.0, value=25.0, step=5.0)

    elif shape_enum == ShapeType.L_SHAPE:
        col1, col2, col3 = st.columns(3)
        with col1:
            params['width'] = st.number_input("Width", min_value=10.0, value=30.0, step=5.0, key="l_width")
        with col2:
            params['height'] = st.number_input("Height", min_value=10.0, value=40.0, step=5.0, key="l_height")
        with col3:
            params['thickness'] = st.number_input("Thickness", min_value=5.0, value=10.0, step=5.0)

    elif shape_enum == ShapeType.T_SHAPE:
        col1, col2 = st.columns(2)
        with col1:
            params['width'] = st.number_input("Width", min_value=10.0, value=30.0, step=5.0, key="t_width")
            params['stem_width'] = st.number_input("Stem Width", min_value=5.0, value=10.0, step=5.0)
        with col2:
            params['height'] = st.number_input("Height", min_value=10.0, value=30.0, step=5.0, key="t_height")
            params['top_height'] = st.number_input("Top Height", min_value=5.0, value=10.0, step=5.0)

    elif shape_enum in [ShapeType.STAR_5, ShapeType.STAR_6]:
        col1, col2 = st.columns(2)
        with col1:
            params['size'] = st.number_input("Size", min_value=5.0, value=15.0, step=2.0, key="star_size")
        with col2:
            params['inner_radius_ratio'] = st.slider("Inner Radius Ratio", 0.2, 0.8, 0.4, 0.1)

    elif shape_enum == ShapeType.HEXAGON:
        col1, col2 = st.columns(2)
        with col1:
            params['size'] = st.number_input("Size", min_value=5.0, value=15.0, step=2.0, key="hex_size")
        with col2:
            params['regular'] = st.checkbox("Regular Hexagon", value=False)

    elif shape_enum == ShapeType.TRIANGLE:
        col1, col2 = st.columns(2)
        with col1:
            params['width'] = st.number_input("Base Width", min_value=5.0, value=20.0, step=5.0, key="tri_width")
            params['height'] = st.number_input("Height", min_value=5.0, value=25.0, step=5.0, key="tri_height")
        with col2:
            params['triangle_type'] = st.selectbox("Type", ["isosceles", "right", "equilateral"])

    # Common pattern properties
    col1, col2, col3 = st.columns(3)
    with col1:
        pattern_name = st.text_input("Pattern Name", value=f"{shape_type}_1")
    with col2:
        pattern_color = st.selectbox("Color", ["red", "blue", "green", "yellow", "orange", "purple"], key="pattern_color")
    with col3:
        pattern_quantity = st.number_input("Quantity", min_value=1, max_value=50, value=3)

    if st.button("➕ Add Pattern"):
        vertices = ShapeLibrary.get_shape_preview(shape_enum, **params)
        pattern = Pattern(
            vertices=vertices,
            color=pattern_color,
            quantity=pattern_quantity,
            name=pattern_name
        )
        st.session_state.patterns.append(pattern)
        st.success(f"Added {pattern_quantity}× {pattern_name}")

    # Display current patterns
    if st.session_state.patterns:
        st.markdown("#### Current Patterns")
        for i, pattern in enumerate(st.session_state.patterns):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{i+1}. {pattern.name} ({pattern.color}) - {pattern.quantity}× pieces, Area: {pattern.area:.1f}")
            with col2:
                if st.button("🗑️", key=f"delete_pattern_{i}"):
                    st.session_state.patterns.pop(i)
                    st.rerun()


def validate_inputs():
    """Validate that we have sheets and patterns"""
    return len(st.session_state.cloth_sheets) > 0 and len(st.session_state.patterns) > 0


def run_optimization_from_scenario(scenario_data, algorithm_mode="Guaranteed", pattern_spacing=0.0):
    """Run optimization from a demo scenario"""
    with st.spinner("Running optimization..."):
        # Convert scenario data to objects
        cloth_sheets = [
            ClothSheet(
                width=s['width'],
                height=s['height'],
                color=s['color'],
                quantity=1
            )
            for s in scenario_data['cloth_sheets']
        ]

        patterns = [
            Pattern(
                vertices=p['vertices'],
                color=p['color'],
                quantity=p['quantity'],
                name=p['name']
            )
            for p in scenario_data['patterns']
        ]

        # Run optimization
        engine = AdvanceCutEngine(
            rotation_step=30.0,
            beam_width=2,
            pattern_spacing=pattern_spacing
        )

        if algorithm_mode == "Guaranteed":
            hybrid = HybridOptimizer(engine, grid_resolution=1.0)
            result = hybrid.optimize_guaranteed(cloth_sheets, patterns)
        else:
            result = engine.optimize(cloth_sheets, patterns)

        # Store in session state
        st.session_state.optimization_result = result
        st.session_state.cloth_sheets = cloth_sheets
        st.session_state.current_scenario_name = f"{scenario_data['name']} ({algorithm_mode})"

        if result.success_rate >= 100.0:
            st.success(f"✅ Perfect! Placed all {result.patterns_placed} patterns (100% success)")
        else:
            st.success(f"✅ Optimization complete! Placed {result.patterns_placed}/{result.total_patterns} patterns ({result.success_rate:.1f}%)")


def run_optimization_custom(rotation_step, beam_width, pattern_spacing, algorithm_mode):
    """Run optimization with custom inputs"""
    with st.spinner("Running optimization..."):
        engine = AdvanceCutEngine(
            rotation_step=rotation_step,
            beam_width=beam_width,
            pattern_spacing=pattern_spacing
        )

        if algorithm_mode == "Quality":
            # Standard AdvanceCut
            result = engine.optimize(st.session_state.cloth_sheets, st.session_state.patterns)

        elif algorithm_mode == "Guaranteed":
            # Hybrid mode with BLF fallback
            hybrid = HybridOptimizer(engine, grid_resolution=1.0)
            result = hybrid.optimize_guaranteed(st.session_state.cloth_sheets, st.session_state.patterns)

        else:  # Aggressive mode
            # Create aggressive engine with relaxed parameters
            aggressive_engine = AdvanceCutEngine(
                rotation_step=max(15, rotation_step / 2),  # More rotations
                beam_width=min(5, beam_width + 2),  # More exploration
                pattern_spacing=pattern_spacing  # Same spacing
            )
            result = aggressive_engine.optimize(st.session_state.cloth_sheets, st.session_state.patterns)

        st.session_state.optimization_result = result
        st.session_state.current_scenario_name = f"Custom Configuration ({algorithm_mode} Mode)"

        if result.success_rate >= 100.0:
            st.success(f"✅ Perfect! Placed all {result.patterns_placed} patterns (100% success)")
        elif result.success_rate >= 90.0:
            st.success(f"✅ Optimization complete! Placed {result.patterns_placed}/{result.total_patterns} patterns ({result.success_rate:.1f}%)")
        else:
            st.warning(f"⚠️ Placed {result.patterns_placed}/{result.total_patterns} patterns ({result.success_rate:.1f}%). Try 'Guaranteed Mode' for 100% success.")


def render_results():
    """Render optimization results"""
    if st.session_state.optimization_result is None:
        st.info("👈 Configure and run optimization to see results")
        return

    result = st.session_state.optimization_result

    # Metrics row
    st.markdown("### 📊 Optimization Metrics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Utilization", f"{result.utilization:.2f}%")
    with col2:
        st.metric("Success Rate", f"{result.success_rate:.1f}%")
    with col3:
        st.metric("Patterns Placed", f"{result.patterns_placed}/{result.total_patterns}")
    with col4:
        st.metric("Computation Time", f"{result.computation_time:.2f}s")

    # Visualization tabs
    tab1, tab2, tab3 = st.tabs(["🎨 Layout Visualization", "📈 Metrics Dashboard", "💾 Export"])

    with tab1:
        st.markdown("### Cutting Layout")
        show_grid = st.checkbox("Show Grid", value=True)
        show_labels = st.checkbox("Show Pattern Labels", value=True)

        fig = PlotlyRenderer.create_layout_visualization(
            result,
            st.session_state.cloth_sheets,
            show_grid=show_grid,
            show_labels=show_labels
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.markdown("### Metrics Dashboard")
        metrics_fig = PlotlyRenderer.create_metrics_dashboard(result)
        st.plotly_chart(metrics_fig, use_container_width=True)

    with tab3:
        render_export_section(result)


def render_export_section(result):
    """Render export options"""
    st.markdown("### Export Options")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📄 Data Export")

        # CSV Export
        csv_data = ExportUtils.export_to_csv(result)
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name="cutting_layout.csv",
            mime="text/csv"
        )

        # JSON Export
        json_data = ExportUtils.export_to_json(result, st.session_state.cloth_sheets)
        st.download_button(
            label="📥 Download JSON",
            data=json_data,
            file_name="cutting_layout.json",
            mime="application/json"
        )

    with col2:
        st.markdown("#### 📊 Report Export")

        # Text Report
        text_report = ExportUtils.create_summary_report(result, st.session_state.cloth_sheets)
        st.download_button(
            label="📥 Download Report",
            data=text_report,
            file_name="optimization_report.txt",
            mime="text/plain"
        )

        # Coordinates Export
        coordinates = ExportUtils.export_coordinates(result)
        st.download_button(
            label="📥 Download Coordinates",
            data=coordinates,
            file_name="pattern_coordinates.txt",
            mime="text/plain"
        )


def main():
    """Main application"""
    initialize_session_state()
    render_header()

    # Mode selection
    mode = render_mode_selector()

    # Render appropriate mode
    if mode == "🎯 Quick Demo":
        st.session_state.current_mode = 'demo'
        render_demo_mode()
    elif mode == "✏️ Custom Input":
        st.session_state.current_mode = 'custom'
        render_custom_input_mode()
    else:  # Load Configuration
        st.sidebar.markdown("### Load Configuration")
        st.sidebar.info("Upload a JSON configuration file")
        uploaded_file = st.sidebar.file_uploader("Choose JSON file", type=['json'])
        if uploaded_file is not None:
            # TODO: Implement JSON loading
            st.sidebar.warning("Feature coming soon!")

    # Render results
    render_results()

    # Footer
    st.markdown("---")
    st.markdown(
        '<p style="text-align: center; color: #666;">Made with ❤️ using AdvanceCut Algorithm | '
        '© 2025 Vishal</p>',
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
