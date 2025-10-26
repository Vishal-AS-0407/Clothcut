"""
Demo Scenarios: Predefined test cases for quick demonstrations
"""

from typing import List, Dict, Any
from .shape_library import ShapeLibrary


class DemoScenarios:
    """Collection of predefined demo scenarios"""

    @staticmethod
    def simple_rectangles() -> Dict[str, Any]:
        """Simple scenario with only rectangular pieces"""
        return {
            'name': 'Simple Rectangles',
            'description': 'Basic demo with rectangular patterns only - quick and easy to visualize',
            'difficulty': 'Easy',
            'cloth_sheets': [
                {'width': 150, 'height': 100, 'color': 'red'},
                {'width': 120, 'height': 120, 'color': 'blue'},
            ],
            'patterns': [
                {
                    'name': 'Small Rectangle',
                    'vertices': ShapeLibrary.rectangle(20, 15),
                    'color': 'red',
                    'quantity': 4
                },
                {
                    'name': 'Medium Rectangle',
                    'vertices': ShapeLibrary.rectangle(25, 20),
                    'color': 'red',
                    'quantity': 3
                },
                {
                    'name': 'Blue Rectangle',
                    'vertices': ShapeLibrary.rectangle(30, 12),
                    'color': 'blue',
                    'quantity': 4
                },
                {
                    'name': 'Tall Blue',
                    'vertices': ShapeLibrary.rectangle(15, 25),
                    'color': 'blue',
                    'quantity': 3
                },
            ]
        }

    @staticmethod
    def complex_shapes() -> Dict[str, Any]:
        """Complex scenario with T-shapes, L-shapes, and stars"""
        return {
            'name': 'Complex Shapes Showcase',
            'description': 'Advanced demo featuring T-shapes, L-shapes, hexagons, and star patterns',
            'difficulty': 'Hard',
            'cloth_sheets': [
                {'width': 120, 'height': 80, 'color': 'red'},
                {'width': 100, 'height': 100, 'color': 'blue'},
                {'width': 80, 'height': 120, 'color': 'green'},
            ],
            'patterns': [
                {
                    'name': 'T-Shape',
                    'vertices': ShapeLibrary.t_shape(30, 30, 10, 10),
                    'color': 'red',
                    'quantity': 3
                },
                {
                    'name': 'L-Shape',
                    'vertices': ShapeLibrary.l_shape(25, 40, 10),
                    'color': 'red',
                    'quantity': 2
                },
                {
                    'name': 'Hexagon',
                    'vertices': ShapeLibrary.hexagon(10, regular=False),
                    'color': 'blue',
                    'quantity': 4
                },
                {
                    'name': 'Rectangle',
                    'vertices': ShapeLibrary.rectangle(35, 15),
                    'color': 'blue',
                    'quantity': 3
                },
                {
                    'name': 'Star',
                    'vertices': ShapeLibrary.star_5(15, 0.4),
                    'color': 'green',
                    'quantity': 2
                },
                {
                    'name': 'Triangle',
                    'vertices': ShapeLibrary.triangle(20, 25, 'isosceles'),
                    'color': 'green',
                    'quantity': 5
                },
                {
                    'name': 'Small Square (Red)',
                    'vertices': ShapeLibrary.square(8),
                    'color': 'red',
                    'quantity': 4
                },
                {
                    'name': 'Small Square (Blue)',
                    'vertices': ShapeLibrary.square(8),
                    'color': 'blue',
                    'quantity': 3
                },
                {
                    'name': 'Small Square (Green)',
                    'vertices': ShapeLibrary.square(8),
                    'color': 'green',
                    'quantity': 4
                },
            ]
        }

    @staticmethod
    def high_density_challenge() -> Dict[str, Any]:
        """High density scenario with many small pieces"""
        return {
            'name': 'High Density Challenge',
            'description': 'Stress test with many small pieces - tests algorithm efficiency',
            'difficulty': 'Stress Test',
            'cloth_sheets': [
                {'width': 120, 'height': 100, 'color': 'red'},
                {'width': 100, 'height': 120, 'color': 'blue'},
            ],
            'patterns': [
                {
                    'name': 'Tiny Red Square',
                    'vertices': ShapeLibrary.square(8),
                    'color': 'red',
                    'quantity': 15
                },
                {
                    'name': 'Tiny Blue Rectangle',
                    'vertices': ShapeLibrary.rectangle(6, 10),
                    'color': 'blue',
                    'quantity': 20
                },
                {
                    'name': 'Small Red Rectangle',
                    'vertices': ShapeLibrary.rectangle(12, 6),
                    'color': 'red',
                    'quantity': 10
                },
                {
                    'name': 'Small Blue Rectangle',
                    'vertices': ShapeLibrary.rectangle(10, 8),
                    'color': 'blue',
                    'quantity': 12
                },
            ]
        }

    @staticmethod
    def multi_color_real_world() -> Dict[str, Any]:
        """Real-world scenario with multiple colors and mixed shapes"""
        return {
            'name': 'Multi-Color Real World',
            'description': 'Realistic fabric cutting scenario with multiple colors and diverse shapes',
            'difficulty': 'Medium',
            'cloth_sheets': [
                {'width': 120, 'height': 80, 'color': 'red'},
                {'width': 100, 'height': 100, 'color': 'blue'},
                {'width': 90, 'height': 110, 'color': 'green'},
            ],
            'patterns': [
                # Red patterns
                {
                    'name': 'Red Rectangle',
                    'vertices': ShapeLibrary.rectangle(25, 20),
                    'color': 'red',
                    'quantity': 2
                },
                {
                    'name': 'Red L-Shape',
                    'vertices': ShapeLibrary.l_shape(30, 35, 10),
                    'color': 'red',
                    'quantity': 1
                },
                {
                    'name': 'Small Red',
                    'vertices': ShapeLibrary.rectangle(12, 8),
                    'color': 'red',
                    'quantity': 3
                },
                # Blue patterns
                {
                    'name': 'Blue Rectangle',
                    'vertices': ShapeLibrary.rectangle(20, 25),
                    'color': 'blue',
                    'quantity': 2
                },
                {
                    'name': 'Blue L-Shape',
                    'vertices': ShapeLibrary.l_shape(25, 30, 8),
                    'color': 'blue',
                    'quantity': 1
                },
                {
                    'name': 'Small Blue',
                    'vertices': ShapeLibrary.rectangle(10, 12),
                    'color': 'blue',
                    'quantity': 3
                },
                # Green patterns
                {
                    'name': 'Green Square',
                    'vertices': ShapeLibrary.square(15),
                    'color': 'green',
                    'quantity': 3
                },
                {
                    'name': 'Green Triangle',
                    'vertices': ShapeLibrary.triangle(18, 22, 'isosceles'),
                    'color': 'green',
                    'quantity': 2
                },
            ]
        }

    @staticmethod
    def geometric_showcase() -> Dict[str, Any]:
        """Showcase various geometric shapes"""
        return {
            'name': 'Geometric Shapes Showcase',
            'description': 'Display various geometric patterns: stars, hexagons, trapezoids',
            'difficulty': 'Medium',
            'cloth_sheets': [
                {'width': 140, 'height': 100, 'color': 'red'},
                {'width': 120, 'height': 120, 'color': 'blue'},
            ],
            'patterns': [
                {
                    'name': '5-Point Star',
                    'vertices': ShapeLibrary.star_5(12, 0.4),
                    'color': 'red',
                    'quantity': 3
                },
                {
                    'name': '6-Point Star',
                    'vertices': ShapeLibrary.star_6(12, 0.5),
                    'color': 'blue',
                    'quantity': 3
                },
                {
                    'name': 'Hexagon',
                    'vertices': ShapeLibrary.hexagon(12, regular=False),
                    'color': 'red',
                    'quantity': 4
                },
                {
                    'name': 'Trapezoid',
                    'vertices': ShapeLibrary.trapezoid(25, 15, 18),
                    'color': 'blue',
                    'quantity': 3
                },
                {
                    'name': 'Triangle',
                    'vertices': ShapeLibrary.triangle(18, 20, 'isosceles'),
                    'color': 'red',
                    'quantity': 3
                },
                {
                    'name': 'Small Filler',
                    'vertices': ShapeLibrary.square(10),
                    'color': 'blue',
                    'quantity': 5
                },
            ]
        }

    @staticmethod
    def get_all_scenarios() -> List[Dict[str, Any]]:
        """Get all available demo scenarios"""
        return [
            DemoScenarios.simple_rectangles(),
            DemoScenarios.complex_shapes(),
            DemoScenarios.high_density_challenge(),
            DemoScenarios.multi_color_real_world(),
            DemoScenarios.geometric_showcase(),
        ]

    @staticmethod
    def get_scenario_names() -> List[str]:
        """Get names of all available scenarios"""
        return [scenario['name'] for scenario in DemoScenarios.get_all_scenarios()]

    @staticmethod
    def get_scenario_by_name(name: str) -> Dict[str, Any]:
        """Get a specific scenario by name"""
        scenarios = DemoScenarios.get_all_scenarios()
        for scenario in scenarios:
            if scenario['name'] == name:
                return scenario
        return scenarios[0]  # Return first scenario as default
