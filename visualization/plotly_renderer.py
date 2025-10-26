"""
Plotly Renderer: Interactive visualization of cloth cutting layouts
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from typing import List, Dict, Any
import numpy as np
from shapely.geometry import Polygon


class PlotlyRenderer:
    """Render cloth cutting layouts using Plotly"""

    # Color palette for patterns
    COLORS = [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
        '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B195', '#C06C84',
        '#6C5B7B', '#355C7D', '#F67280', '#C06C84', '#99B898'
    ]

    @staticmethod
    def create_layout_visualization(result, cloth_sheets: List[Any],
                                   show_grid: bool = True,
                                   show_labels: bool = True) -> go.Figure:
        """
        Create interactive layout visualization

        Args:
            result: OptimizationResult object
            cloth_sheets: List of ClothSheet objects
            show_grid: Whether to show grid overlay
            show_labels: Whether to show pattern labels

        Returns:
            Plotly Figure object
        """
        fig = go.Figure()

        # Group placements by sheet
        sheet_placements = {}
        for placement in result.placed_patterns:
            if placement.sheet_id not in sheet_placements:
                sheet_placements[placement.sheet_id] = []
            sheet_placements[placement.sheet_id].append(placement)

        # Calculate layout - sheets side by side
        current_x_offset = 0
        sheet_spacing = 20

        # Create color mapping for pattern names
        unique_pattern_names = list(set(pp.pattern.name for pp in result.placed_patterns))
        pattern_color_map = {name: PlotlyRenderer.COLORS[i % len(PlotlyRenderer.COLORS)]
                           for i, name in enumerate(unique_pattern_names)}

        for sheet in cloth_sheets:
            # Draw cloth sheet boundary
            fig.add_trace(go.Scatter(
                x=[current_x_offset, current_x_offset + sheet.width,
                   current_x_offset + sheet.width, current_x_offset, current_x_offset],
                y=[0, 0, sheet.height, sheet.height, 0],
                mode='lines',
                line=dict(color='black', width=3),
                name=f'Sheet: {sheet.id}',
                hoverinfo='text',
                hovertext=f'{sheet.id}<br>Size: {sheet.width}×{sheet.height}<br>Color: {sheet.color}',
                showlegend=True
            ))

            # Add sheet background
            fig.add_trace(go.Scatter(
                x=[current_x_offset, current_x_offset + sheet.width,
                   current_x_offset + sheet.width, current_x_offset],
                y=[0, 0, sheet.height, sheet.height],
                fill='toself',
                fillcolor='rgba(200, 200, 200, 0.1)',
                line=dict(width=0),
                showlegend=False,
                hoverinfo='skip'
            ))

            # Draw placed patterns on this sheet
            if sheet.id in sheet_placements:
                for placement in sheet_placements[sheet.id]:
                    coords = list(placement.polygon.exterior.coords)

                    # Adjust x coordinates for side-by-side layout
                    adjusted_x = [x + current_x_offset for x, y in coords]
                    adjusted_y = [y for x, y in coords]

                    # Get color for this pattern
                    color = pattern_color_map.get(placement.pattern.name, '#888888')

                    # Draw pattern shape
                    fig.add_trace(go.Scatter(
                        x=adjusted_x,
                        y=adjusted_y,
                        mode='lines',
                        fill='toself',
                        fillcolor=color,
                        line=dict(color='darkblue', width=2),
                        name=placement.pattern.name,
                        opacity=0.8,
                        hoverinfo='text',
                        hovertext=f'<b>{placement.pattern.name}</b><br>' +
                                f'Area: {placement.pattern.area:.1f}<br>' +
                                f'Rotation: {placement.rotation:.0f}°<br>' +
                                f'Quality: {placement.placement_quality:.1f}<br>' +
                                f'Position: ({placement.x:.1f}, {placement.y:.1f})',
                        showlegend=False
                    ))

                    # Add pattern label if enabled
                    if show_labels:
                        centroid = placement.polygon.centroid
                        fig.add_annotation(
                            x=centroid.x + current_x_offset,
                            y=centroid.y,
                            text=placement.pattern.name,
                            showarrow=False,
                            font=dict(size=9, color='white'),
                            bgcolor='rgba(0, 0, 0, 0.6)',
                            borderpad=2
                        )

                # Add sheet utilization info
                sheet_area = sheet.area
                used_area = sum(pp.polygon.area for pp in sheet_placements[sheet.id])
                sheet_util = (used_area / sheet_area) * 100

                fig.add_annotation(
                    x=current_x_offset + 5,
                    y=sheet.height - 10,
                    text=f'Util: {sheet_util:.1f}%<br>Patterns: {len(sheet_placements[sheet.id])}',
                    showarrow=False,
                    font=dict(size=11, color='black'),
                    bgcolor='rgba(255, 255, 0, 0.7)',
                    bordercolor='black',
                    borderwidth=1,
                    borderpad=4,
                    align='left'
                )

            # Add sheet label
            fig.add_annotation(
                x=current_x_offset + sheet.width / 2,
                y=sheet.height + 10,
                text=f'<b>{sheet.id}</b><br>{sheet.width}×{sheet.height}',
                showarrow=False,
                font=dict(size=12, color='black'),
                bgcolor='rgba(255, 255, 255, 0.9)',
                bordercolor='black',
                borderwidth=1,
                borderpad=4
            )

            current_x_offset += sheet.width + sheet_spacing

        # Update layout
        total_width = current_x_offset - sheet_spacing
        max_height = max(sheet.height for sheet in cloth_sheets)

        fig.update_layout(
            title=dict(
                text=f'<b>Cloth Cutting Layout</b><br>' +
                     f'<sub>Utilization: {result.utilization:.2f}% | ' +
                     f'Patterns: {result.patterns_placed}/{result.total_patterns} | ' +
                     f'Time: {result.computation_time:.2f}s</sub>',
                x=0.5,
                xanchor='center'
            ),
            xaxis=dict(
                range=[-10, total_width + 10],
                showgrid=show_grid,
                zeroline=False,
                title='Width'
            ),
            yaxis=dict(
                range=[-15, max_height + 30],
                showgrid=show_grid,
                zeroline=False,
                scaleanchor='x',
                scaleratio=1,
                title='Height'
            ),
            plot_bgcolor='white',
            hovermode='closest',
            height=600,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01,
                bgcolor='rgba(255, 255, 255, 0.8)'
            )
        )

        return fig

    @staticmethod
    def create_metrics_dashboard(result) -> go.Figure:
        """Create metrics dashboard with charts"""

        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Utilization', 'Success Rate',
                          'Pattern Distribution', 'Quality Metrics'),
            specs=[[{'type': 'indicator'}, {'type': 'indicator'}],
                   [{'type': 'pie'}, {'type': 'bar'}]]
        )

        # Utilization gauge
        fig.add_trace(
            go.Indicator(
                mode='gauge+number+delta',
                value=result.utilization,
                title={'text': 'Fabric Utilization (%)'},
                delta={'reference': 80},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': 'darkblue'},
                    'steps': [
                        {'range': [0, 50], 'color': 'lightgray'},
                        {'range': [50, 75], 'color': 'lightblue'},
                        {'range': [75, 100], 'color': 'lightgreen'}
                    ],
                    'threshold': {
                        'line': {'color': 'red', 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ),
            row=1, col=1
        )

        # Success rate gauge
        fig.add_trace(
            go.Indicator(
                mode='gauge+number',
                value=result.success_rate,
                title={'text': 'Success Rate (%)'},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': 'green'},
                    'steps': [
                        {'range': [0, 70], 'color': 'rgba(255, 0, 0, 0.3)'},
                        {'range': [70, 90], 'color': 'rgba(255, 255, 0, 0.3)'},
                        {'range': [90, 100], 'color': 'rgba(0, 255, 0, 0.3)'}
                    ]
                }
            ),
            row=1, col=2
        )

        # Pattern distribution pie chart
        pattern_counts = {}
        for pp in result.placed_patterns:
            name = pp.pattern.name
            pattern_counts[name] = pattern_counts.get(name, 0) + 1

        fig.add_trace(
            go.Pie(
                labels=list(pattern_counts.keys()),
                values=list(pattern_counts.values()),
                hole=0.3
            ),
            row=2, col=1
        )

        # Quality metrics bar chart
        if result.placed_patterns:
            avg_quality = np.mean([pp.placement_quality for pp in result.placed_patterns])
            avg_touching = np.mean([pp.touching_edges for pp in result.placed_patterns])
            corner_percentage = (sum(1 for pp in result.placed_patterns if pp.corner_contact) /
                               len(result.placed_patterns)) * 100
        else:
            avg_quality = 0
            avg_touching = 0
            corner_percentage = 0

        fig.add_trace(
            go.Bar(
                x=['Avg Quality', 'Avg Touching', 'Corner %'],
                y=[avg_quality, avg_touching, corner_percentage],
                marker_color=['blue', 'green', 'orange']
            ),
            row=2, col=2
        )

        fig.update_layout(
            height=700,
            showlegend=True,
            title_text='<b>Optimization Metrics Dashboard</b>'
        )

        return fig

    @staticmethod
    def create_comparison_chart(results_dict: Dict[str, Any]) -> go.Figure:
        """Create comparison chart for multiple algorithm results"""

        algorithms = list(results_dict.keys())
        utilizations = [results_dict[alg].utilization for alg in algorithms]
        success_rates = [results_dict[alg].success_rate for alg in algorithms]
        times = [results_dict[alg].computation_time for alg in algorithms]

        fig = make_subplots(
            rows=1, cols=3,
            subplot_titles=('Utilization', 'Success Rate', 'Computation Time')
        )

        # Utilization bars
        fig.add_trace(
            go.Bar(x=algorithms, y=utilizations, name='Utilization (%)',
                  marker_color='lightblue'),
            row=1, col=1
        )

        # Success rate bars
        fig.add_trace(
            go.Bar(x=algorithms, y=success_rates, name='Success Rate (%)',
                  marker_color='lightgreen'),
            row=1, col=2
        )

        # Time bars
        fig.add_trace(
            go.Bar(x=algorithms, y=times, name='Time (s)',
                  marker_color='salmon'),
            row=1, col=3
        )

        fig.update_layout(
            height=400,
            showlegend=False,
            title_text='<b>Algorithm Comparison</b>'
        )

        return fig
