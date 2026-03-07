"""
Transition Time Finder — Binary Search

Finds the exact time when a panchanga element transitions (e.g., tithi changes).
Uses binary search on the distance-to-boundary function.

Accuracy: ~0.5 minutes (sufficient for muhurtha).
"""


def find_transition_time(
    start_jd: float,
    end_jd: float,
    distance_fn,
    tolerance_days: float = 0.5 / 1440.0,  # 0.5 minutes in days
) -> float | None:
    """
    Binary search for when distance_fn crosses from positive to near-zero.

    The distance_fn(jd) should return a value that decreases toward zero
    as we approach the transition, then jumps high (wraps around).

    We detect the transition as the point where the value drops below
    a threshold or the sign of a derivative changes dramatically.

    Args:
        start_jd: Search start (Julian Day)
        end_jd: Search end (Julian Day)
        distance_fn: f(jd) -> float, distance to next boundary
        tolerance_days: Stop when interval < this (default 0.5 min)

    Returns:
        Julian Day of transition, or None if not found.
    """
    # Sample at intervals to find the bracket containing the transition
    n_samples = 96  # ~30-min intervals for 48h search
    step = (end_jd - start_jd) / n_samples

    prev_jd = start_jd
    prev_val = distance_fn(start_jd)

    bracket_start = None
    bracket_end = None

    for i in range(1, n_samples + 1):
        curr_jd = start_jd + i * step
        curr_val = distance_fn(curr_jd)

        # Transition detected: value jumps from small to large (wrap-around)
        # e.g., distance goes from 0.3 to 11.8 (crossed the 12-degree boundary)
        if curr_val > prev_val + 6.0:  # Jump of >6 degrees signals crossing
            bracket_start = prev_jd
            bracket_end = curr_jd
            break

        prev_jd = curr_jd
        prev_val = curr_val

    if bracket_start is None:
        return None

    # Binary search within the bracket
    lo = bracket_start
    hi = bracket_end

    for _ in range(50):  # Max 50 iterations = ~10^-15 precision
        if (hi - lo) < tolerance_days:
            break

        mid = (lo + hi) / 2.0
        mid_val = distance_fn(mid)
        lo_val = distance_fn(lo)

        # If mid still has a small value (hasn't crossed), transition is after mid
        # If mid has a large value (has crossed/wrapped), transition is before mid
        if mid_val > lo_val + 6.0:
            # Crossed between lo and mid
            hi = mid
        else:
            # Haven't crossed yet, transition is between mid and hi
            lo = mid

    return (lo + hi) / 2.0
