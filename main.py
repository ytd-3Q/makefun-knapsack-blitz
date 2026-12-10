"""Exact 0/1 knapsack with a method selected for each input case."""

from bisect import bisect_right
from math import gcd
from pathlib import Path


DP_WORK_LIMIT = 2_000_000


def _capacity_dp(items: list[tuple[int, int]], capacity: int) -> int:
    """dp[c] is the best value using at most c weight."""
    dp = [0] * (capacity + 1)
    for weight, value in items:
        # Descending capacities prevent an item from being used twice.
        for c in range(capacity, weight - 1, -1):
            candidate = dp[c - weight] + value
            if candidate > dp[c]:
                dp[c] = candidate
    return dp[capacity]


def _value_dp(
    items: list[tuple[int, int]], capacity: int, total_value: int
) -> int:
    """dp[v] is the minimum weight achieving exactly value v."""
    infinity = capacity + 1
    dp = [infinity] * (total_value + 1)
    dp[0] = 0
    best_value = 0
    for weight, value in items:
        # Any feasible new subset extends a previously feasible subset.
        # The range is fixed before this descending pass updates best_value.
        for v in range(best_value + value, value - 1, -1):
            candidate = dp[v - value] + weight
            if candidate < dp[v]:
                # Since infinity is capacity + 1, this update is feasible.
                dp[v] = candidate
                if v > best_value:
                    best_value = v
    return best_value


def _subsets(items: list[tuple[int, int]], capacity: int) -> list[tuple[int, int]]:
    """Enumerate feasible (weight, value) pairs, including the empty subset."""
    subsets = [(0, 0)]
    for weight, value in items:
        additions = [
            (w + weight, v + value)
            for w, v in subsets
            if w + weight <= capacity
        ]
        subsets.extend(additions)
    return subsets


def _meet_in_middle(items: list[tuple[int, int]], capacity: int) -> int:
    middle = len(items) // 2
    left = _subsets(items[:middle], capacity)
    left.sort()

    # Keep only strict improvements: binary search then gives the best value
    # at or below any remaining capacity, including for duplicate weights.
    weights = []
    values = []
    best = -1
    for weight, value in left:
        if value > best:
            weights.append(weight)
            values.append(value)
            best = value

    answer = 0
    for weight, value in _subsets(items[middle:], capacity):
        index = bisect_right(weights, capacity - weight) - 1
        candidate = value + values[index]
        if candidate > answer:
            answer = candidate
    return answer


def _knapsack(items: list[tuple[int, int]], capacity: int) -> int:
    if not items:
        return 0
    total_weight = sum(weight for weight, _ in items)
    total_value = sum(value for _, value in items)
    if total_weight <= capacity:
        return total_value

    # Scaling by the common weight divisor preserves feasibility exactly.
    divisor = 0
    for weight, _ in items:
        divisor = gcd(divisor, weight)
        if divisor == 1:
            break
    if divisor > 1:
        capacity //= divisor
        items = [(weight // divisor, value) for weight, value in items]

    n = len(items)
    capacity_work = n * capacity
    value_work = n * total_value
    best_dp_work = min(capacity_work, value_work)

    if n <= 30:
        # A rough comparison includes enumeration, sorting, and searches.
        subset_work = 8 * ((1 << (n // 2)) + (1 << (n - n // 2)))
        if best_dp_work > DP_WORK_LIMIT or subset_work < best_dp_work:
            return _meet_in_middle(items, capacity)

    if capacity_work <= value_work:
        return _capacity_dp(items, capacity)
    return _value_dp(items, capacity, total_value)


def solve_bytes(data: bytes) -> bytes:
    """Parse a batch and return one exact optimum per line."""
    numbers = iter(map(int, data.split()))
    case_count = next(numbers)
    answers = []
    for _ in range(case_count):
        count = next(numbers)
        capacity = next(numbers)
        items = []
        for _ in range(count):
            weight = next(numbers)
            value = next(numbers)
            if weight <= capacity and value > 0:
                items.append((weight, value))
        answers.append(str(_knapsack(items, capacity)))
    return ("\n".join(answers) + ("\n" if answers else "")).encode("ascii")


def main() -> None:
    inputs = list(Path("/input").glob("*.in"))
    if len(inputs) != 1:
        raise RuntimeError("Expected exactly one .in file in /input")
    source = inputs[0]
    result = solve_bytes(source.read_bytes())
    output = Path("/output")
    output.mkdir(parents=True, exist_ok=True)
    (output / (source.stem + ".out")).write_bytes(result)


if __name__ == "__main__":
    main()
