"""
AdvanceCut Engine: Core optimization algorithm adapted for web application
Based on the original advancecut.py with simplified interface
"""

import math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass, field
import time
import copy


@dataclass
class ClothSheet:
    """Cloth sheet definition"""
    width: float
    height: float
    color: str
    quantity: int = 1
    id: str = field(default="")
    area: float = field(init=False)

    def __post_init__(self):
        self.area = self.width * self.height
        if not self.id:
            self.id = f"{self.color}_{self.width}x{self.height}"


@dataclass
class Pattern:
    """Pattern piece definition"""
    vertices: List[Tuple[float, float]]
    color: str
    quantity: int
    name: str = field(default="")
    area: float = field(init=False)
    convexity: float = field(init=False)
    aspect_ratio: float = field(init=False)
    complexity: int = field(init=False)

    def __post_init__(self):
        poly = Polygon(self.vertices)
        self.area = poly.area

        # Calculate shape metrics
        bbox = poly.bounds
        self.aspect_ratio = (bbox[2] - bbox[0]) / (bbox[3] - bbox[1]) if bbox[3] != bbox[1] else 1.0
        self.convexity = poly.area / poly.convex_hull.area if poly.convex_hull.area > 0 else 1.0
        self.complexity = len(self.vertices)

        if not self.name:
            self.name = f"Pattern_{self.area:.0f}"


@dataclass
class PlacedPattern:
    """Successfully placed pattern with position and metrics"""
    pattern: Pattern
    polygon: Polygon
    x: float
    y: float
    rotation: float
    sheet_id: str
    placement_quality: float = 0.0
    touching_edges: int = 0
    corner_contact: bool = False


@dataclass
class OptimizationResult:
    """Complete optimization result"""
    placed_patterns: List[PlacedPattern]
    utilization: float
    total_waste: float
    computation_time: float
    success_rate: float
    patterns_placed: int
    total_patterns: int
    score: float
    sheet_states: Dict[str, List[Polygon]]


class NoFitPolygonCalculator:
    """Calculate No-Fit Polygon for precise placement"""

    @staticmethod
    def calculate_nfp_approximation(moving_poly: Polygon, fixed_poly: Polygon) -> List[Tuple[float, float]]:
        """Calculate NFP approximation - candidate positions where pieces can touch"""
        candidates = []

        moving_coords = list(moving_poly.exterior.coords)[:-1]
        fixed_coords = list(fixed_poly.exterior.coords)[:-1]

        # Edge-based placements
        for i in range(len(fixed_coords)):
            edge_start = fixed_coords[i]
            edge_end = fixed_coords[(i + 1) % len(fixed_coords)]

            edge_vec = (edge_end[0] - edge_start[0], edge_end[1] - edge_start[1])
            edge_len = math.sqrt(edge_vec[0]**2 + edge_vec[1]**2)

            if edge_len == 0:
                continue

            normal = (-edge_vec[1] / edge_len, edge_vec[0] / edge_len)

            for mv_vertex in moving_coords:
                for t in np.linspace(0, 1, 3):
                    edge_point = (
                        edge_start[0] + t * edge_vec[0],
                        edge_start[1] + t * edge_vec[1]
                    )

                    dx = edge_point[0] - mv_vertex[0]
                    dy = edge_point[1] - mv_vertex[1]
                    dx += normal[0] * 0.1
                    dy += normal[1] * 0.1

                    candidates.append((dx, dy))

        # Corner placements
        for fixed_vertex in fixed_coords:
            for mv_vertex in moving_coords:
                dx = fixed_vertex[0] - mv_vertex[0]
                dy = fixed_vertex[1] - mv_vertex[1]
                candidates.append((dx, dy))

        return candidates


class GravitySimulator:
    """Simulate gravity to settle pieces naturally"""

    @staticmethod
    def apply_gravity(polygon: Polygon, fixed_polygons: List[Polygon],
                     cloth_bounds: Polygon, step_size: float = 0.5) -> Polygon:
        """Apply downward gravity"""
        current_poly = polygon

        while True:
            test_poly = translate(current_poly, yoff=-step_size)
            if (cloth_bounds.contains(test_poly) and
                not any(test_poly.intersects(fp) for fp in fixed_polygons)):
                current_poly = test_poly
            else:
                break

        return current_poly

    @staticmethod
    def apply_left_gravity(polygon: Polygon, fixed_polygons: List[Polygon],
                          cloth_bounds: Polygon, step_size: float = 0.5) -> Polygon:
        """Apply leftward gravity"""
        current_poly = polygon

        while True:
            test_poly = translate(current_poly, xoff=-step_size)
            if (cloth_bounds.contains(test_poly) and
                not any(test_poly.intersects(fp) for fp in fixed_polygons)):
                current_poly = test_poly
            else:
                break

        return current_poly


class QualityScorer:
    """Score placement quality for optimization"""

    @staticmethod
    def calculate_placement_quality(placed_poly: Polygon, fixed_polygons: List[Polygon],
                                  cloth_bounds: Polygon) -> Tuple[float, int, bool]:
        """Calculate quality score for a placement"""
        quality = 0.0
        touching_edges = 0
        corner_contact = False

        # Check touching with other polygons
        for fixed_poly in fixed_polygons:
            if placed_poly.touches(fixed_poly):
                touching_edges += 1
                quality += 10.0

        # Check corner contact
        cloth_coords = list(cloth_bounds.exterior.coords)
        corners = [(0, 0), (cloth_bounds.bounds[2], 0),
                  (cloth_bounds.bounds[2], cloth_bounds.bounds[3]),
                  (0, cloth_bounds.bounds[3])]

        for corner in corners:
            corner_point = Point(corner)
            if placed_poly.distance(corner_point) < 1.0:
                corner_contact = True
                quality += 20.0
                break

        # Bottom-left preference
        centroid = placed_poly.centroid
        bottom_preference = (cloth_bounds.bounds[3] - centroid.y) / cloth_bounds.bounds[3]
        left_preference = (cloth_bounds.bounds[2] - centroid.x) / cloth_bounds.bounds[2]
        quality += (bottom_preference + left_preference) * 5.0

        # Edge distance penalty
        min_edge_distance = min(
            centroid.x,
            centroid.y,
            cloth_bounds.bounds[2] - centroid.x,
            cloth_bounds.bounds[3] - centroid.y
        )
        quality += max(0, 10 - min_edge_distance)

        return quality, touching_edges, corner_contact


def add_spacing_buffer(polygon: Polygon, spacing: float) -> Polygon:
    """
    Add a buffer zone around a polygon for spacing.

    Args:
        polygon: The polygon to add buffer to
        spacing: Buffer distance in units

    Returns:
        Buffered polygon
    """
    if spacing <= 0:
        return polygon
    return polygon.buffer(spacing, join_style=2)  # join_style=2 for mitered corners


class AdvanceCutEngine:
    """Main AdvanceCut optimization engine"""

    def __init__(self, rotation_step: float = 30.0, beam_width: int = 2, pattern_spacing: float = 0.0):
        self.rotation_step = rotation_step
        self.beam_width = beam_width
        self.pattern_spacing = pattern_spacing  # Spacing between patterns
        self.nfp_calculator = NoFitPolygonCalculator()
        self.gravity_simulator = GravitySimulator()
        self.quality_scorer = QualityScorer()

    def optimize(self, cloth_sheets: List[ClothSheet], patterns: List[Pattern]) -> OptimizationResult:
        """Run optimization algorithm"""
        start_time = time.time()

        # Expand patterns by quantity
        all_patterns = []
        for pattern in patterns:
            for _ in range(pattern.quantity):
                all_patterns.append(pattern)

        # Sort patterns by area (largest first)
        all_patterns.sort(key=lambda p: p.area, reverse=True)

        # Initialize beam search
        initial_solution = {
            'placed_patterns': [],
            'sheet_states': {sheet.id: [] for sheet in cloth_sheets},
            'score': 0.0
        }

        beam = [initial_solution]
        best_solution = initial_solution

        # Process each pattern
        for pattern_idx, pattern in enumerate(all_patterns):
            new_beam = []

            for solution in beam:
                # Try placing on each compatible sheet
                for sheet in cloth_sheets:
                    if sheet.color != pattern.color:
                        continue

                    fixed_polygons = solution['sheet_states'][sheet.id]

                    # Find possible placements
                    possible_placements = self._find_placements(
                        pattern, sheet, fixed_polygons
                    )

                    # Create new solutions for viable placements
                    for placement in possible_placements[:3]:  # Top 3 per solution
                        new_solution = copy.deepcopy(solution)
                        new_solution['placed_patterns'].append(placement)
                        new_solution['sheet_states'][sheet.id].append(placement.polygon)

                        # Update score
                        new_solution['score'] = self._calculate_solution_score(
                            new_solution, cloth_sheets
                        )

                        new_beam.append(new_solution)

            # Keep best solutions in beam
            if new_beam:
                new_beam.sort(key=lambda s: s['score'], reverse=True)
                beam = new_beam[:self.beam_width]

                if beam[0]['score'] > best_solution['score']:
                    best_solution = beam[0]
            else:
                # No valid placements - continue with current beam
                beam = [best_solution]

        # Calculate final metrics
        end_time = time.time()
        total_cloth_area = sum(sheet.area for sheet in cloth_sheets)
        total_used_area = sum(pp.polygon.area for pp in best_solution['placed_patterns'])

        utilization = (total_used_area / total_cloth_area) * 100 if total_cloth_area > 0 else 0
        waste = total_cloth_area - total_used_area
        success_rate = (len(best_solution['placed_patterns']) / len(all_patterns)) * 100 if all_patterns else 100

        return OptimizationResult(
            placed_patterns=best_solution['placed_patterns'],
            utilization=utilization,
            total_waste=waste,
            computation_time=end_time - start_time,
            success_rate=success_rate,
            patterns_placed=len(best_solution['placed_patterns']),
            total_patterns=len(all_patterns),
            score=best_solution['score'],
            sheet_states=best_solution['sheet_states']
        )

    def _find_placements(self, pattern: Pattern, cloth_sheet: ClothSheet,
                        fixed_polygons: List[Polygon]) -> List[PlacedPattern]:
        """Find possible placements for a pattern on a cloth sheet"""
        placements = []
        cloth_bounds = Polygon([
            (0, 0), (cloth_sheet.width, 0),
            (cloth_sheet.width, cloth_sheet.height), (0, cloth_sheet.height)
        ])

        # Create buffered versions of fixed polygons for collision detection
        buffered_fixed_polygons = [add_spacing_buffer(fp, self.pattern_spacing) for fp in fixed_polygons]

        # Try different rotations
        rotations = list(np.arange(0, 360, self.rotation_step))[:4]  # Limit rotations

        for rotation in rotations:
            base_poly = Polygon(pattern.vertices)
            rotated_poly = rotate(base_poly, rotation, origin='centroid')

            # Get candidate positions
            candidate_positions = set()

            if not fixed_polygons:
                # First piece - try bottom-left corner
                candidate_positions.add((0, 0))
                candidate_positions.add((0, cloth_sheet.height * 0.1))
                candidate_positions.add((cloth_sheet.width * 0.1, 0))
            else:
                # Use NFP for subsequent pieces (using buffered polygons)
                for buffered_poly in buffered_fixed_polygons:
                    nfp_positions = self.nfp_calculator.calculate_nfp_approximation(
                        rotated_poly, buffered_poly
                    )
                    candidate_positions.update(nfp_positions)

                # Add edge samples
                for x in np.linspace(0, cloth_sheet.width * 0.8, 3):
                    candidate_positions.add((x, 0))
                for y in np.linspace(0, cloth_sheet.height * 0.8, 3):
                    candidate_positions.add((0, y))

            # Test each candidate position
            for x, y in candidate_positions:
                test_poly = translate(rotated_poly, xoff=x, yoff=y)

                # Check validity (use buffered polygons for collision detection)
                if not cloth_bounds.contains(test_poly):
                    continue
                # Check against buffered fixed polygons to ensure spacing
                if any(test_poly.intersects(buffered_fp) for buffered_fp in buffered_fixed_polygons):
                    continue

                # Apply gravity (use buffered polygons to maintain spacing)
                gravity_poly = self.gravity_simulator.apply_gravity(
                    test_poly, buffered_fixed_polygons, cloth_bounds
                )
                gravity_poly = self.gravity_simulator.apply_left_gravity(
                    gravity_poly, buffered_fixed_polygons, cloth_bounds
                )

                # Calculate quality
                quality, touching, corner = self.quality_scorer.calculate_placement_quality(
                    gravity_poly, fixed_polygons, cloth_bounds
                )

                # Create placement
                final_centroid = gravity_poly.centroid
                placement = PlacedPattern(
                    pattern=pattern,
                    polygon=gravity_poly,
                    x=final_centroid.x,
                    y=final_centroid.y,
                    rotation=rotation,
                    sheet_id=cloth_sheet.id,
                    placement_quality=quality,
                    touching_edges=touching,
                    corner_contact=corner
                )

                placements.append(placement)

        # Sort by quality
        placements.sort(key=lambda p: p.placement_quality, reverse=True)
        return placements[:10]  # Return top 10

    def _calculate_solution_score(self, solution: dict, cloth_sheets: List[ClothSheet]) -> float:
        """Calculate overall solution score"""
        total_cloth_area = sum(sheet.area for sheet in cloth_sheets)
        total_used_area = sum(pp.polygon.area for pp in solution['placed_patterns'])

        utilization = (total_used_area / total_cloth_area) * 100 if total_cloth_area > 0 else 0

        # Score based on utilization and placement quality
        quality_sum = sum(pp.placement_quality for pp in solution['placed_patterns'])
        touching_sum = sum(pp.touching_edges for pp in solution['placed_patterns'])
        corner_sum = sum(5.0 for pp in solution['placed_patterns'] if pp.corner_contact)

        score = utilization * 10 + quality_sum * 0.1 + touching_sum + corner_sum

        return score
