import os
from bisect import bisect_right
from math import gcd


def _capacity_dp(items, capacity):
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for c in range(capacity, weight - 1, -1):
            candidate = dp[c - weight] + value
            if candidate > dp[c]:
                dp[c] = candidate
    return dp[capacity]


def _value_dp(items, capacity, total_value):
    infinity = capacity + 1
    dp = [infinity] * (total_value + 1)
    dp[0] = 0
    reachable_value = 0

    for weight, value in items:
        upper = reachable_value + value
        for target in range(upper, value - 1, -1):
            candidate = dp[target - value] + weight
            if candidate < dp[target]:
                dp[target] = candidate

        while dp[upper] > capacity:
            upper -= 1
        reachable_value = upper

    return reachable_value


def _frontier(items, capacity):
    pairs = [(0, 0)]
    for weight, value in items:
        additions = [
            (old_weight + weight, old_value + value)
            for old_weight, old_value in pairs
            if old_weight + weight <= capacity
        ]
        pairs.extend(additions)

    pairs.sort()
    weights = []
    values = []
    best_value = -1

    for weight, value in pairs:
        if value <= best_value:
            continue
        if weights and weights[-1] == weight:
            values[-1] = value
        else:
            weights.append(weight)
            values.append(value)
        best_value = value

    return weights, values


def _meet_in_the_middle(items, capacity):
    middle = len(items) // 2
    left_weights, left_values = _frontier(items[:middle], capacity)
    right_weights, right_values = _frontier(items[middle:], capacity)

    if len(left_weights) > len(right_weights):
        left_weights, right_weights = right_weights, left_weights
        left_values, right_values = right_values, left_values

    answer = 0
    for weight, value in zip(left_weights, left_values):
        index = bisect_right(right_weights, capacity - weight) - 1
        candidate = value + right_values[index]
        if candidate > answer:
            answer = candidate

    return answer


def solve_bytes(data: bytes) -> bytes:
    numbers = iter(map(int, data.split()))
    test_count = next(numbers, 0)
    answers = []
    work_limit = 2_000_000

    for _ in range(test_count):
        item_count = next(numbers)
        capacity = next(numbers)
        items = []
        total_weight = 0
        total_value = 0
        weight_gcd = 0
        bonus = 0

        for _ in range(item_count):
            weight = next(numbers)
            value = next(numbers)
            if weight > capacity or value <= 0:
                continue
            if weight == 0:
                bonus += value
                continue
            items.append((weight, value))
            total_weight += weight
            total_value += value
            weight_gcd = gcd(weight_gcd, weight)

        if total_weight <= capacity:
            answers.append(str(bonus + total_value))
            continue

        if weight_gcd > 1:
            capacity //= weight_gcd
            items = [
                (weight // weight_gcd, value)
                for weight, value in items
            ]

        n = len(items)
        capacity_work = n * capacity
        value_work = n * total_value
        dp_work = min(capacity_work, value_work)

        use_mitm = False
        if n <= 30:
            half = n // 2
            mitm_work = 6 * ((1 << half) + (1 << (n - half)))
            use_mitm = dp_work > work_limit or mitm_work < dp_work

        if use_mitm:
            answer = _meet_in_the_middle(items, capacity)
        elif capacity_work <= value_work:
            answer = _capacity_dp(items, capacity)
        else:
            answer = _value_dp(items, capacity, total_value)

        answers.append(str(bonus + answer))

    if not answers:
        return b""
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    input_name = next(
        name for name in os.listdir("/input") if name.endswith(".in")
    )
    input_path = os.path.join("/input", input_name)
    output_path = os.path.join("/output", input_name[:-3] + ".out")

    with open(input_path, "rb") as source:
        result = solve_bytes(source.read())

    os.makedirs("/output", exist_ok=True)
    with open(output_path, "wb") as destination:
        destination.write(result)


if __name__ == "__main__":
    main()
