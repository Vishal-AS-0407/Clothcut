"""
Bottom-Left Fill (BLF) Fallback Algorithm
Simple greedy algorithm for guaranteed placement of remaining patterns
"""

import numpy as np
from shapely.geometry import Polygon
from shapely.affinity import translate
from typing import List, Tuple
from .advancecut_engine import ClothSheet, Pattern, PlacedPattern, add_spacing_buffer


class BottomLeftFillFallback:
    """
    Simple Bottom-Left Fill algorithm for fallback placement.

    This algorithm uses a greedy approach:
    1. Try to place each pattern at the bottom-left-most valid position
    2. Try multiple rotations (0°, 90°, 180°, 270°)
    3. Scan from bottom to top, left to right
    4. Place as soon as a valid position is found
    """

    def __init__(self, grid_resolution: float = 1.0, pattern_spacing: float = 0.0):
        """
        Initialize BLF algorithm

        Args:
            grid_resolution: Grid spacing for position testing (smaller = more precise, slower)
            pattern_spacing: Spacing between patterns in units
        """
        self.grid_resolution = grid_resolution
        self.pattern_spacing = pattern_spacing

    def place_patterns(self,
                       patterns: List[Pattern],
                       cloth_sheets: List[ClothSheet],
                       existing_placements: List[PlacedPattern] = None) -> List[PlacedPattern]:
        """
        Place patterns using Bottom-Left Fill algorithm

        Args:
            patterns: List of patterns to place
            cloth_sheets: Available cloth sheets
            existing_placements: Existing placements to avoid (from AdvanceCut)

        Returns:
            List of successfully placed patterns
        """
        if existing_placements is None:
            existing_placements = []

        # Initialize sheet states with existing placements
        sheet_states = {sheet.id: [] for sheet in cloth_sheets}
        for placement in existing_placements:
            sheet_states[placement.sheet_id].append(placement.polygon)

        new_placements = []

        # Try to place each pattern
        for pattern in patterns:
            placed = False

            # Try each compatible sheet
            for sheet in cloth_sheets:
                if sheet.color != pattern.color:
                    continue

                # Try to place on this sheet
                placement = self._place_single_pattern(
                    pattern,
                    sheet,
                    sheet_states[sheet.id]
                )

                if placement is not None:
                    new_placements.append(placement)
                    sheet_states[sheet.id].append(placement.polygon)
                    placed = True
                    break

            if not placed:
                # Could not place this pattern on any sheet
                # This can happen if pattern is too large or no space available
                pass

        return new_placements

    def _place_single_pattern(self,
                             pattern: Pattern,
                             sheet: ClothSheet,
                             fixed_polygons: List[Polygon]) -> PlacedPattern:
        """
        Try to place a single pattern on a sheet using BLF

        Args:
            pattern: Pattern to place
            sheet: Cloth sheet
            fixed_polygons: Already placed polygons on this sheet

        Returns:
            PlacedPattern if successful, None otherwise
        """
        cloth_bounds = Polygon([
            (0, 0), (sheet.width, 0),
            (sheet.width, sheet.height), (0, sheet.height)
        ])

        # Create buffered versions for collision detection
        buffered_fixed_polygons = [add_spacing_buffer(fp, self.pattern_spacing) for fp in fixed_polygons]

        base_poly = Polygon(pattern.vertices)

        # Try rotations: 0°, 90°, 180°, 270°
        rotations = [0, 90, 180, 270]

        for rotation in rotations:
            # Rotate pattern
            if rotation == 0:
                test_poly = base_poly
            elif rotation == 90:
                test_poly = Polygon([(-y, x) for x, y in pattern.vertices])
            elif rotation == 180:
                test_poly = Polygon([(-x, -y) for x, y in pattern.vertices])
            else:  # 270
                test_poly = Polygon([(y, -x) for x, y in pattern.vertices])

            # Get bounding box
            bounds = test_poly.bounds
            poly_width = bounds[2] - bounds[0]
            poly_height = bounds[3] - bounds[1]

            # Normalize polygon to origin
            test_poly = translate(test_poly, xoff=-bounds[0], yoff=-bounds[1])

            # Bottom-left scan: start from (0,0) and scan upward, rightward
            # Use grid resolution for scanning
            max_x = sheet.width - poly_width
            max_y = sheet.height - poly_height

            if max_x < 0 or max_y < 0:
                # Pattern doesn't fit even without obstacles
                continue

            # Scan positions (bottom to top, left to right)
            y_positions = np.arange(0, max_y + self.grid_resolution, self.grid_resolution)
            x_positions = np.arange(0, max_x + self.grid_resolution, self.grid_resolution)

            for y in y_positions:
                for x in x_positions:
                    # Place pattern at this position
                    placed_poly = translate(test_poly, xoff=x, yoff=y)

                    # Check if valid
                    if not cloth_bounds.contains(placed_poly):
                        continue

                    # Check for overlaps with buffered polygons (maintains spacing)
                    if any(placed_poly.intersects(buffered_fp) for buffered_fp in buffered_fixed_polygons):
                        continue

                    # Valid placement found!
                    centroid = placed_poly.centroid
                    return PlacedPattern(
                        pattern=pattern,
                        polygon=placed_poly,
                        x=centroid.x,
                        y=centroid.y,
                        rotation=rotation,
                        sheet_id=sheet.id,
                        placement_quality=0.0,  # BLF doesn't calculate quality
                        touching_edges=0,
                        corner_contact=False
                    )

        # No valid placement found with any rotation
        return None


class HybridOptimizer:
    """
    Hybrid optimizer that combines AdvanceCut with BLF fallback
    """

    def __init__(self, advancecut_engine, grid_resolution: float = 1.0):
        """
        Initialize hybrid optimizer

        Args:
            advancecut_engine: Instance of AdvanceCutEngine
            grid_resolution: Grid resolution for BLF fallback
        """
        self.advancecut_engine = advancecut_engine
        # Use same spacing as the AdvanceCut engine
        self.bfl_fallback = BottomLeftFillFallback(
            grid_resolution,
            pattern_spacing=advancecut_engine.pattern_spacing
        )

    def optimize_guaranteed(self, cloth_sheets: List[ClothSheet], patterns: List[Pattern]):
        """
        Run AdvanceCut first, then use BLF for any remaining patterns

        Returns:
            OptimizationResult with 100% success rate (if theoretically possible)
        """
        # Step 1: Run AdvanceCut
        print("Running AdvanceCut algorithm...")
        result = self.advancecut_engine.optimize(cloth_sheets, patterns)

        # Check if we achieved 100% success
        if result.success_rate >= 100.0:
            print(f"✓ AdvanceCut achieved 100% success rate!")
            return result

        print(f"⚠ AdvanceCut placed {result.patterns_placed}/{result.total_patterns} patterns ({result.success_rate:.1f}%)")
        print(f"Running BLF fallback for remaining patterns...")

        # Step 2: Identify unplaced patterns
        placed_pattern_objects = set(id(pp.pattern) for pp in result.placed_patterns)

        # Expand patterns by quantity
        all_patterns = []
        for pattern in patterns:
            for _ in range(pattern.quantity):
                all_patterns.append(pattern)

        # Find which patterns were not placed
        placed_count = {}
        for pp in result.placed_patterns:
            name = pp.pattern.name
            placed_count[name] = placed_count.get(name, 0) + 1

        unplaced_patterns = []
        for pattern in patterns:
            placed = placed_count.get(pattern.name, 0)
            remaining = pattern.quantity - placed
            if remaining > 0:
                # Create pattern instances for the unplaced ones
                for _ in range(remaining):
                    unplaced_patterns.append(pattern)

        if not unplaced_patterns:
            # All placed somehow (shouldn't happen, but safety check)
            return result

        print(f"Attempting to place {len(unplaced_patterns)} remaining patterns with BLF...")

        # Step 3: Run BLF on remaining patterns
        bfl_placements = self.bfl_fallback.place_patterns(
            unplaced_patterns,
            cloth_sheets,
            existing_placements=result.placed_patterns
        )

        print(f"✓ BLF placed {len(bfl_placements)} additional patterns")

        # Step 4: Combine results
        combined_placements = result.placed_patterns + bfl_placements

        # Recalculate metrics
        total_cloth_area = sum(sheet.area for sheet in cloth_sheets)
        total_used_area = sum(pp.polygon.area for pp in combined_placements)

        result.placed_patterns = combined_placements
        result.patterns_placed = len(combined_placements)
        result.success_rate = (len(combined_placements) / result.total_patterns) * 100
        result.utilization = (total_used_area / total_cloth_area) * 100
        result.total_waste = total_cloth_area - total_used_area

        # Update sheet states
        result.sheet_states = {sheet.id: [] for sheet in cloth_sheets}
        for pp in combined_placements:
            result.sheet_states[pp.sheet_id].append(pp.polygon)

        print(f"✓ Final result: {result.patterns_placed}/{result.total_patterns} patterns placed ({result.success_rate:.1f}%)")

        return result
