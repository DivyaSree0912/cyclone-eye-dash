"""INSAT-3D Mercator projection utilities.

Converts between INSAT-3D HDF5 projected coordinates (X, Y in metres,
Mercator projection) and geographic coordinates (latitude, longitude in
degrees).

The projection parameters were read directly from the real
``Projection_Information`` HDF5 dataset:

    grid_mapping_name : mercator
    longitude_of_projection_origin : 75.0
    standard_parallel : 17.75
    semi_major_axis : 6378137.0  (WGS-84)
    semi_minor_axis : 6356752.3142
    lower_left_lat_lon  : [-10.0, 44.5]
    upper_right_lat_lon : [45.5, 105.5]
    Nx : 1618
    Ny : 1616

Reference
---------
OGC / PROJ Mercator equations:
    x = a * (lon - lon_0)
    y = a * ln(tan(pi/4 + lat/2))           [spherical approximation]

For the accurate ellipsoidal Mercator used here see below.
"""

from __future__ import annotations

import math
from typing import Tuple

import numpy as np

# ─── Projection parameters (from real HDF5 Projection_Information attrs) ─────
_LON_0_DEG: float = 75.0          # longitude_of_projection_origin (degrees)
_STD_PAR_DEG: float = 17.75       # standard_parallel (degrees)
_A: float = 6_378_137.0           # semi_major_axis (metres, WGS-84)
_B: float = 6_356_752.3142        # semi_minor_axis (metres, WGS-84)

# Derived constants
_LON_0_RAD: float = math.radians(_LON_0_DEG)
_STD_PAR_RAD: float = math.radians(_STD_PAR_DEG)
_E2: float = 1.0 - (_B / _A) ** 2          # eccentricity squared
_E: float = math.sqrt(_E2)                  # eccentricity

# Scale factor at standard parallel (k_0)
# For Mercator: k_0 = cos(phi_1) / sqrt(1 - e^2 * sin^2(phi_1))
_SINPHI1 = math.sin(_STD_PAR_RAD)
_COSPHI1 = math.cos(_STD_PAR_RAD)
_K0: float = _COSPHI1 / math.sqrt(1.0 - _E2 * _SINPHI1 ** 2)

# INSAT-3D image extent from real inspection
INSAT3D_LON_MIN: float = 44.5
INSAT3D_LON_MAX: float = 105.5
INSAT3D_LAT_MIN: float = -10.0
INSAT3D_LAT_MAX: float = 45.5
INSAT3D_NX: int = 1618
INSAT3D_NY: int = 1616

# Default patch half-size: ±64 pixels → 129×129 px @ ~4 km = ~516 km radius
DEFAULT_PATCH_HALF_SIZE: int = 64

# X/Y range from real inspection (metres)
INSAT3D_X_MIN: float = -3_234_623.003937
INSAT3D_X_MAX: float = 3_234_623.003937
INSAT3D_Y_MIN: float = -1_058_893.687497
INSAT3D_Y_MAX: float = 5_401_854.420193


def lonlat_to_xy(lon_deg: float, lat_deg: float) -> Tuple[float, float]:
    """Convert geographic coordinates to Mercator projected (x, y) in metres.

    Parameters
    ----------
    lon_deg : float
        Longitude in decimal degrees.
    lat_deg : float
        Latitude in decimal degrees.

    Returns
    -------
    x : float
        Easting in metres (positive = east of origin).
    y : float
        Northing in metres (positive = north of equator).
    """
    lon_rad = math.radians(lon_deg)
    lat_rad = math.radians(lat_deg)

    # Clip to avoid ln(0) at poles
    lat_rad = max(min(lat_rad, math.radians(89.999)), math.radians(-89.999))

    sin_lat = math.sin(lat_rad)

    # Ellipsoidal isometric latitude (Mercator easting/northing)
    x = _A * _K0 * (lon_rad - _LON_0_RAD)
    # Gudermannian / conformal latitude term
    t = math.tan(math.pi / 4.0 + lat_rad / 2.0)
    t_e = ((1.0 - _E * sin_lat) / (1.0 + _E * sin_lat)) ** (_E / 2.0)
    y = _A * _K0 * math.log(t * t_e)

    return x, y


def xy_to_pixel(
    x_m: float,
    y_m: float,
    x_coords: np.ndarray,
    y_coords: np.ndarray,
) -> Tuple[int, int]:
    """Convert a Mercator (x, y) coordinate to the nearest pixel indices.

    Parameters
    ----------
    x_m, y_m : float
        Projected coordinates in metres.
    x_coords : np.ndarray
        1-D array of X coordinate values from the HDF5 file (shape = Nx).
    y_coords : np.ndarray
        1-D array of Y coordinate values from the HDF5 file (shape = Ny).

    Returns
    -------
    col : int
        Column index (0-based, corresponds to X / longitude direction).
    row : int
        Row index (0-based, corresponds to Y / latitude direction).

    Notes
    -----
    Row 0 in the image corresponds to the **first** element of y_coords.
    Verify the Y axis direction in the HDF5 file before assuming
    row 0 = north or row 0 = south.
    """
    col = int(np.argmin(np.abs(x_coords - x_m)))
    row = int(np.argmin(np.abs(y_coords - y_m)))
    return col, row


def lonlat_to_pixel(
    lon_deg: float,
    lat_deg: float,
    x_coords: np.ndarray,
    y_coords: np.ndarray,
) -> Tuple[int, int]:
    """Full pipeline: geographic → projected → nearest pixel.

    Returns
    -------
    col : int
    row : int
    """
    x_m, y_m = lonlat_to_xy(lon_deg, lat_deg)
    return xy_to_pixel(x_m, y_m, x_coords, y_coords)


def is_inside_insat3d(lon_deg: float, lat_deg: float) -> bool:
    """Return True if the point falls inside the INSAT-3D coverage box.

    Uses geographic bounds confirmed from ``Projection_Information`` attrs:
        44.5°E – 105.5°E
        10°S   – 45.5°N
    """
    return (
        INSAT3D_LON_MIN <= lon_deg <= INSAT3D_LON_MAX
        and INSAT3D_LAT_MIN <= lat_deg <= INSAT3D_LAT_MAX
    )


def extract_patch(
    image: np.ndarray,
    center_col: int,
    center_row: int,
    patch_half_size: int,
) -> Tuple[np.ndarray, bool]:
    """Extract a square patch centred at (center_col, center_row).

    Parameters
    ----------
    image : np.ndarray
        2-D float32 image of shape (H, W).
    center_col, center_row : int
        Column and row index of the patch centre.
    patch_half_size : int
        Half-width of the patch. Full patch = (2*patch_half_size+1)^2 pixels.

    Returns
    -------
    patch : np.ndarray
        Extracted patch. May be NaN-padded if the centre is near the edge.
    valid : bool
        True if the full patch fits within the image without padding.

    Notes
    -----
    Patch is NOT padded at this stage. If the bounding box extends outside
    the image, ``valid`` is ``False`` and the patch is padded with NaN.
    """
    H, W = image.shape
    r0 = center_row - patch_half_size
    r1 = center_row + patch_half_size + 1
    c0 = center_col - patch_half_size
    c1 = center_col + patch_half_size + 1

    within_bounds = (r0 >= 0 and r1 <= H and c0 >= 0 and c1 <= W)

    patch_size = 2 * patch_half_size + 1
    patch = np.full((patch_size, patch_size), np.nan, dtype=np.float32)

    # Clipped source indices
    src_r0 = max(r0, 0)
    src_r1 = min(r1, H)
    src_c0 = max(c0, 0)
    src_c1 = min(c1, W)

    # Destination indices in patch
    dst_r0 = src_r0 - r0
    dst_r1 = dst_r0 + (src_r1 - src_r0)
    dst_c0 = src_c0 - c0
    dst_c1 = dst_c0 + (src_c1 - src_c0)

    patch[dst_r0:dst_r1, dst_c0:dst_c1] = image[src_r0:src_r1, src_c0:src_c1]

    return patch, within_bounds
