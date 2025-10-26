"""
Export Utilities: Export results to various formats (PNG, CSV, JSON, PDF)
"""

import json
import csv
import io
from typing import List, Any
import plotly.graph_objects as go


class ExportUtils:
    """Utilities for exporting optimization results"""

    @staticmethod
    def export_to_csv(result, filename: str = "cutting_layout.csv") -> str:
        """
        Export placement data to CSV format

        Returns:
            CSV content as string
        """
        output = io.StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow([
            'Pattern_Name', 'Sheet_ID', 'X_Position', 'Y_Position',
            'Rotation', 'Area', 'Quality_Score', 'Touching_Edges', 'Corner_Contact'
        ])

        # Write pattern data
        for placement in result.placed_patterns:
            writer.writerow([
                placement.pattern.name,
                placement.sheet_id,
                f"{placement.x:.2f}",
                f"{placement.y:.2f}",
                f"{placement.rotation:.1f}",
                f"{placement.pattern.area:.2f}",
                f"{placement.placement_quality:.2f}",
                placement.touching_edges,
                placement.corner_contact
            ])

        # Add summary section
        writer.writerow([])
        writer.writerow(['SUMMARY STATISTICS'])
        writer.writerow(['Total Patterns', result.total_patterns])
        writer.writerow(['Patterns Placed', result.patterns_placed])
        writer.writerow(['Success Rate (%)', f"{result.success_rate:.2f}"])
        writer.writerow(['Utilization (%)', f"{result.utilization:.2f}"])
        writer.writerow(['Total Waste', f"{result.total_waste:.2f}"])
        writer.writerow(['Computation Time (s)', f"{result.computation_time:.3f}"])

        return output.getvalue()

    @staticmethod
    def export_to_json(result, cloth_sheets: List[Any]) -> str:
        """
        Export complete optimization data to JSON format

        Returns:
            JSON string
        """
        data = {
            'summary': {
                'total_patterns': int(result.total_patterns),
                'patterns_placed': int(result.patterns_placed),
                'success_rate': float(result.success_rate),
                'utilization': float(result.utilization),
                'total_waste': float(result.total_waste),
                'computation_time': float(result.computation_time),
                'score': float(result.score)
            },
            'cloth_sheets': [
                {
                    'id': str(sheet.id),
                    'width': float(sheet.width),
                    'height': float(sheet.height),
                    'color': str(sheet.color),
                    'area': float(sheet.area)
                }
                for sheet in cloth_sheets
            ],
            'placements': [
                {
                    'pattern_name': pp.pattern.name,
                    'sheet_id': pp.sheet_id,
                    'position': {
                        'x': float(pp.x),
                        'y': float(pp.y)
                    },
                    'rotation': float(pp.rotation),
                    'area': float(pp.pattern.area),
                    'vertices': [[float(x), float(y)] for x, y in pp.polygon.exterior.coords],
                    'metrics': {
                        'quality': float(pp.placement_quality),
                        'touching_edges': int(pp.touching_edges),
                        'corner_contact': bool(pp.corner_contact)
                    }
                }
                for pp in result.placed_patterns
            ]
        }

        return json.dumps(data, indent=2)

    @staticmethod
    def export_figure_to_image(fig: go.Figure, format: str = 'png',
                              width: int = 1920, height: int = 1080) -> bytes:
        """
        Export Plotly figure to image format

        Args:
            fig: Plotly figure
            format: 'png', 'jpeg', 'svg', or 'pdf'
            width: Image width in pixels
            height: Image height in pixels

        Returns:
            Image bytes
        """
        return fig.to_image(format=format, width=width, height=height)

    @staticmethod
    def create_summary_report(result, cloth_sheets: List[Any]) -> str:
        """
        Create a text summary report

        Returns:
            Formatted text report
        """
        report = []
        report.append("=" * 60)
        report.append("CLOTH CUTTING OPTIMIZATION REPORT")
        report.append("=" * 60)
        report.append("")

        report.append("OPTIMIZATION SUMMARY")
        report.append("-" * 60)
        report.append(f"Total Patterns to Place:    {result.total_patterns}")
        report.append(f"Patterns Successfully Placed: {result.patterns_placed}")
        report.append(f"Success Rate:               {result.success_rate:.2f}%")
        report.append(f"Fabric Utilization:         {result.utilization:.2f}%")
        report.append(f"Total Waste:                {result.total_waste:.2f} square units")
        report.append(f"Computation Time:           {result.computation_time:.3f} seconds")
        report.append(f"Optimization Score:         {result.score:.2f}")
        report.append("")

        report.append("CLOTH SHEETS")
        report.append("-" * 60)
        for sheet in cloth_sheets:
            sheet_placements = [pp for pp in result.placed_patterns if pp.sheet_id == sheet.id]
            if sheet_placements:
                used_area = sum(pp.polygon.area for pp in sheet_placements)
                sheet_util = (used_area / sheet.area) * 100
                report.append(f"Sheet: {sheet.id}")
                report.append(f"  Size: {sheet.width} × {sheet.height} ({sheet.area:.0f} sq units)")
                report.append(f"  Color: {sheet.color}")
                report.append(f"  Patterns Placed: {len(sheet_placements)}")
                report.append(f"  Utilization: {sheet_util:.2f}%")
                report.append("")

        report.append("PATTERN PLACEMENT DETAILS")
        report.append("-" * 60)

        # Group by pattern name
        pattern_groups = {}
        for pp in result.placed_patterns:
            if pp.pattern.name not in pattern_groups:
                pattern_groups[pp.pattern.name] = []
            pattern_groups[pp.pattern.name].append(pp)

        for pattern_name, placements in pattern_groups.items():
            report.append(f"{pattern_name}: {len(placements)} placed")
            avg_quality = sum(pp.placement_quality for pp in placements) / len(placements)
            report.append(f"  Average Quality Score: {avg_quality:.2f}")
            corner_count = sum(1 for pp in placements if pp.corner_contact)
            report.append(f"  Corner Placements: {corner_count}/{len(placements)}")
            report.append("")

        report.append("=" * 60)
        report.append("END OF REPORT")
        report.append("=" * 60)

        return "\n".join(report)

    @staticmethod
    def export_coordinates(result) -> str:
        """
        Export detailed coordinate information for each pattern

        Returns:
            Formatted coordinate data
        """
        output = []
        output.append("PATTERN COORDINATES")
        output.append("=" * 80)
        output.append("")

        for i, pp in enumerate(result.placed_patterns, 1):
            output.append(f"Pattern #{i}: {pp.pattern.name}")
            output.append(f"  Sheet: {pp.sheet_id}")
            output.append(f"  Centroid: ({pp.x:.2f}, {pp.y:.2f})")
            output.append(f"  Rotation: {pp.rotation:.1f}°")
            output.append(f"  Vertices:")

            coords = list(pp.polygon.exterior.coords)
            for j, (x, y) in enumerate(coords, 1):
                output.append(f"    Point {j}: ({x:.2f}, {y:.2f})")

            output.append("")

        return "\n".join(output)
