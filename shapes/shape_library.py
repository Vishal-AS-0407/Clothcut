"""
Shape Library: Predefined geometric shapes for cloth cutting patterns
"""

from enum import Enum
from typing import List, Tuple
import math


class ShapeType(Enum):
    """Available predefined shape types"""
    RECTANGLE = "Rectangle"
    SQUARE = "Square"
    L_SHAPE = "L-Shape"
    T_SHAPE = "T-Shape"
    HEXAGON = "Hexagon"
    STAR_5 = "Star (5-point)"
    STAR_6 = "Star (6-point)"
    TRIANGLE = "Triangle"
    TRAPEZOID = "Trapezoid"
    CUSTOM = "Custom"


class ShapeLibrary:
    """Library of predefined shapes with configurable dimensions"""

    @staticmethod
    def rectangle(width: float, height: float) -> List[Tuple[float, float]]:
        """Create a rectangle shape"""
        return [
            (0, 0),
            (width, 0),
            (width, height),
            (0, height)
        ]

    @staticmethod
    def square(size: float) -> List[Tuple[float, float]]:
        """Create a square shape"""
        return ShapeLibrary.rectangle(size, size)

    @staticmethod
    def l_shape(width: float, height: float, thickness: float) -> List[Tuple[float, float]]:
        """
        Create an L-shape

        Args:
            width: Total width of the L
            height: Total height of the L
            thickness: Thickness of the L arms
        """
        return [
            (0, 0),
            (width, 0),
            (width, thickness),
            (thickness, thickness),
            (thickness, height),
            (0, height)
        ]

    @staticmethod
    def t_shape(width: float, height: float, stem_width: float, top_height: float) -> List[Tuple[float, float]]:
        """
        Create a T-shape

        Args:
            width: Total width of the T top
            height: Total height of the T
            stem_width: Width of the T stem
            top_height: Height of the T top bar
        """
        stem_offset = (width - stem_width) / 2
        return [
            (0, 0),
            (width, 0),
            (width, top_height),
            (stem_offset + stem_width, top_height),
            (stem_offset + stem_width, height),
            (stem_offset, height),
            (stem_offset, top_height),
            (0, top_height)
        ]

    @staticmethod
    def hexagon(size: float, regular: bool = True) -> List[Tuple[float, float]]:
        """
        Create a hexagon shape

        Args:
            size: Size of the hexagon
            regular: If True, creates regular hexagon; if False, creates elongated
        """
        if regular:
            # Regular hexagon
            points = []
            for i in range(6):
                angle = math.pi / 3 * i
                x = size * math.cos(angle) + size
                y = size * math.sin(angle) + size
                points.append((x, y))
            return points
        else:
            # Elongated hexagon (more practical for fabric)
            half_width = size
            quarter_width = size / 2
            half_height = size * 0.6
            return [
                (quarter_width, 0),
                (size + quarter_width, 0),
                (size * 2, half_height),
                (size + quarter_width, half_height * 2),
                (quarter_width, half_height * 2),
                (0, half_height)
            ]

    @staticmethod
    def star_5(size: float, inner_radius_ratio: float = 0.4) -> List[Tuple[float, float]]:
        """
        Create a 5-point star

        Args:
            size: Outer radius of the star
            inner_radius_ratio: Ratio of inner to outer radius (0-1)
        """
        points = []
        inner_radius = size * inner_radius_ratio
        center_x = size
        center_y = size

        for i in range(10):
            angle = (math.pi / 5) * i - (math.pi / 2)  # Start from top
            radius = size if i % 2 == 0 else inner_radius
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((x, y))

        return points

    @staticmethod
    def star_6(size: float, inner_radius_ratio: float = 0.5) -> List[Tuple[float, float]]:
        """
        Create a 6-point star

        Args:
            size: Outer radius of the star
            inner_radius_ratio: Ratio of inner to outer radius (0-1)
        """
        points = []
        inner_radius = size * inner_radius_ratio
        center_x = size
        center_y = size

        for i in range(12):
            angle = (math.pi / 6) * i - (math.pi / 2)  # Start from top
            radius = size if i % 2 == 0 else inner_radius
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((x, y))

        return points

    @staticmethod
    def triangle(width: float, height: float, triangle_type: str = "isosceles") -> List[Tuple[float, float]]:
        """
        Create a triangle shape

        Args:
            width: Base width of triangle
            height: Height of triangle
            triangle_type: "isosceles", "right", or "equilateral"
        """
        if triangle_type == "right":
            return [
                (0, 0),
                (width, 0),
                (0, height)
            ]
        elif triangle_type == "equilateral":
            # Equilateral triangle
            h = width * math.sqrt(3) / 2
            return [
                (0, 0),
                (width, 0),
                (width / 2, h)
            ]
        else:  # isosceles (default)
            return [
                (0, 0),
                (width, 0),
                (width / 2, height)
            ]

    @staticmethod
    def trapezoid(bottom_width: float, top_width: float, height: float) -> List[Tuple[float, float]]:
        """
        Create a trapezoid shape

        Args:
            bottom_width: Width of the bottom base
            top_width: Width of the top base
            height: Height of the trapezoid
        """
        offset = (bottom_width - top_width) / 2
        return [
            (0, 0),
            (bottom_width, 0),
            (bottom_width - offset, height),
            (offset, height)
        ]

    @staticmethod
    def get_shape_preview(shape_type: ShapeType, **params) -> List[Tuple[float, float]]:
        """
        Get a preview of a shape with default or custom parameters

        Args:
            shape_type: The type of shape to create
            **params: Custom parameters for the shape

        Returns:
            List of (x, y) coordinates defining the shape
        """
        if shape_type == ShapeType.RECTANGLE:
            width = params.get('width', 30)
            height = params.get('height', 20)
            return ShapeLibrary.rectangle(width, height)

        elif shape_type == ShapeType.SQUARE:
            size = params.get('size', 25)
            return ShapeLibrary.square(size)

        elif shape_type == ShapeType.L_SHAPE:
            width = params.get('width', 30)
            height = params.get('height', 40)
            thickness = params.get('thickness', 10)
            return ShapeLibrary.l_shape(width, height, thickness)

        elif shape_type == ShapeType.T_SHAPE:
            width = params.get('width', 30)
            height = params.get('height', 30)
            stem_width = params.get('stem_width', 10)
            top_height = params.get('top_height', 10)
            return ShapeLibrary.t_shape(width, height, stem_width, top_height)

        elif shape_type == ShapeType.HEXAGON:
            size = params.get('size', 15)
            regular = params.get('regular', False)
            return ShapeLibrary.hexagon(size, regular)

        elif shape_type == ShapeType.STAR_5:
            size = params.get('size', 15)
            inner_ratio = params.get('inner_radius_ratio', 0.4)
            return ShapeLibrary.star_5(size, inner_ratio)

        elif shape_type == ShapeType.STAR_6:
            size = params.get('size', 15)
            inner_ratio = params.get('inner_radius_ratio', 0.5)
            return ShapeLibrary.star_6(size, inner_ratio)

        elif shape_type == ShapeType.TRIANGLE:
            width = params.get('width', 20)
            height = params.get('height', 25)
            tri_type = params.get('triangle_type', 'isosceles')
            return ShapeLibrary.triangle(width, height, tri_type)

        elif shape_type == ShapeType.TRAPEZOID:
            bottom = params.get('bottom_width', 30)
            top = params.get('top_width', 20)
            height = params.get('height', 20)
            return ShapeLibrary.trapezoid(bottom, top, height)

        else:  # CUSTOM or unknown
            return [(0, 0), (20, 0), (20, 20), (0, 20)]  # Default rectangle

    @staticmethod
    def get_shape_parameters(shape_type: ShapeType) -> List[str]:
        """Get the list of required parameters for a shape type"""
        param_map = {
            ShapeType.RECTANGLE: ['width', 'height'],
            ShapeType.SQUARE: ['size'],
            ShapeType.L_SHAPE: ['width', 'height', 'thickness'],
            ShapeType.T_SHAPE: ['width', 'height', 'stem_width', 'top_height'],
            ShapeType.HEXAGON: ['size', 'regular'],
            ShapeType.STAR_5: ['size', 'inner_radius_ratio'],
            ShapeType.STAR_6: ['size', 'inner_radius_ratio'],
            ShapeType.TRIANGLE: ['width', 'height', 'triangle_type'],
            ShapeType.TRAPEZOID: ['bottom_width', 'top_width', 'height'],
            ShapeType.CUSTOM: []
        }
        return param_map.get(shape_type, [])
