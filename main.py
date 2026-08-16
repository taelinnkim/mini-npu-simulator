import json
import time

def input_matrix(size, name):
    print(f"\n{name} ({size}줄 입력, 공백 구분)")

    matrix = []

    while len(matrix) < size:
        try:
            row = input().split()

            if len(row) != size:
                print(
                    f"입력 형식 오류: 각 줄에 {size}개의 숫자를 "
                    "공백으로 구분해 입력하세요."
                )
                continue

            row = [float(value) for value in row]
            matrix.append(row)

        except ValueError:
            print("입력 형식 오류: 숫자만 입력하세요.")

    return matrix

def mac(pattern, filter_matrix):
    score = 0.0

    for i in range(len(pattern)):
        for j in range(len(pattern[i])):
            score += pattern[i][j] * filter_matrix[i][j]

    return score

def decide(score_a, score_b, epsilon=1e-9):
    if abs(score_a - score_b) < epsilon:
        return "UNDECIDED"

    if score_a > score_b:
        return "A"

    return "B"

def measure_mac_time(pattern, filter_matrix, repeat=10):
    start = time.perf_counter()

    for _ in range(repeat):
        mac(pattern, filter_matrix)

    end = time.perf_counter()

    average_seconds = (end - start) / repeat
    average_ms = average_seconds * 1000

    return average_ms

def load_json_data(filename="data.json"):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data

    except FileNotFoundError:
        print(f"오류: {filename} 파일을 찾을 수 없습니다.")
        return None

    except json.JSONDecodeError:
        print(f"오류: {filename} 파일 형식이 올바르지 않습니다.")
        return None

def normalize_label(label):
    label_map = {
        "+": "Cross",
        "cross": "Cross",
        "x": "X"
    }

    return label_map.get(str(label).lower())

def normalize_filter_labels(filter_group):
    normalized_filters = {}

    if not isinstance(filter_group, dict):
        return normalized_filters

    for key, matrix in filter_group.items():
        normalized_label = normalize_label(key)

        if normalized_label in ("Cross", "X"):
            normalized_filters[normalized_label] = matrix

    return normalized_filters

def decide_label(score_cross, score_x, epsilon=1e-9):
    if abs(score_cross - score_x) < epsilon:
        return "UNDECIDED"

    if score_cross > score_x:
        return "Cross"

    return "X"

def validate_matrix_size(matrix, expected_size):
    if not isinstance(matrix, list):
        return False

    if len(matrix) != expected_size:
        return False

    for row in matrix:
        if not isinstance(row, list):
            return False

        if len(row) != expected_size:
            return False

        for value in row:
            if not isinstance(value, (int, float)):
                return False

    return True

def print_performance_analysis(filters, patterns):
    print("\n[성능 분석 - 평균/10회]")
    print(f"{'크기':<10}{'평균 시간(ms)':<20}{'연산 횟수(N²)'}")
    print("-" * 45)

    # 3×3은 data.json에 없으므로 직접 준비
    pattern_3 = [
        [0.0, 1.0, 0.0],
        [1.0, 1.0, 1.0],
        [0.0, 1.0, 0.0]
    ]

    filter_3 = [
        [0.0, 1.0, 0.0],
        [1.0, 1.0, 1.0],
        [0.0, 1.0, 0.0]
    ]

    average_time = measure_mac_time(pattern_3, filter_3, 10)
    print(f"{'3×3':<10}{average_time:<20.6f}{3 * 3}")

    # 5×5, 13×13, 25×25
    for size in [5, 13, 25]:
        filter_key = f"size_{size}"

        pattern_key = None

        for key in patterns:
            if key.startswith(f"size_{size}_"):
                pattern_key = key
                break

        if filter_key not in filters or pattern_key is None:
            print(f"{size}×{size:<7}측정 불가")
            continue

        pattern = patterns[pattern_key]["input"]
        filter_matrix = filters[filter_key]["cross"]

        average_time = measure_mac_time(
            pattern,
            filter_matrix,
            10
        )

        print(
            f"{f'{size}×{size}':<10}"
            f"{average_time:<20.6f}"
            f"{size * size}"
        )

def main():
    print("=== Mini NPU Simulator ===")
    print()
    print("[모드 선택]")
    print("1. 사용자 입력 (3x3)")
    print("2. data.json 분석")

    choice = input("선택: ")

    # --------------------------------------------------
    # 모드 1: 사용자 입력
    # --------------------------------------------------
    if choice == "1":
        filter_a = input_matrix(3, "필터 A")
        print("필터 A 저장 완료")

        filter_b = input_matrix(3, "필터 B")
        print("필터 B 저장 완료")

        pattern = input_matrix(3, "패턴")
        print("패턴 저장 완료")

        score_a = mac(pattern, filter_a)
        score_b = mac(pattern, filter_b)

        print("\n[MAC 결과]")
        print(f"A 점수: {score_a}")
        print(f"B 점수: {score_b}")

        result = decide(score_a, score_b)

        if result == "UNDECIDED":
            print("판정: 판정 불가")
        else:
            print(f"판정: {result}")

        average_time = measure_mac_time(pattern, filter_a, 10)
        print(f"연산 시간(평균/10회): {average_time:.6f} ms")

    # --------------------------------------------------
    # 모드 2: data.json 분석
    # --------------------------------------------------
    elif choice == "2":
        data = load_json_data()

        if data is None:
            return

        print("\n[필터 로드]")

        filters = data.get("filters", {})
        patterns = data.get("patterns", {})

        for size_key in ["size_5", "size_13", "size_25"]:
            if size_key in filters:
                print(f"✓ {size_key} 필터 로드 완료 (Cross, X)")
            else:
                print(f"✗ {size_key} 필터가 없습니다.")

        print("\n[패턴 분석]")

        total_count = 0
        pass_count = 0
        fail_count = 0
        failed_cases = []

        # 각 패턴을 하나씩 검사
        for case_name, case_data in patterns.items():
            total_count += 1

            parts = case_name.split("_")

            if len(parts) < 3:
                fail_count += 1
                reason = "패턴 키 형식 오류"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            size = parts[1]
            filter_key = f"size_{size}"

            if filter_key not in filters:
                fail_count += 1
                reason = "필터를 찾을 수 없음"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            if not isinstance(case_data, dict):
                fail_count += 1
                reason = "패턴 데이터 스키마 오류"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            pattern = case_data.get("input")
            expected = normalize_label(case_data.get("expected"))

            if expected not in ("Cross", "X"):
                fail_count += 1
                reason = "expected 라벨 오류"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            filter_group = filters.get(filter_key, {})
            normalized_filters = normalize_filter_labels(filter_group)

            if "Cross" not in normalized_filters or "X" not in normalized_filters:
                fail_count += 1
                reason = "필터 라벨/스키마 오류"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            cross_filter = normalized_filters["Cross"]
            x_filter = normalized_filters["X"]

            expected_size = int(size)

            # 패턴 크기 검사
            if not validate_matrix_size(pattern, expected_size):
                fail_count += 1
                reason = "패턴 크기 불일치"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            # Cross 필터 크기 검사
            if not validate_matrix_size(cross_filter, expected_size):
                fail_count += 1
                reason = "Cross 필터 크기 불일치"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            # X 필터 크기 검사
            if not validate_matrix_size(x_filter, expected_size):
                fail_count += 1
                reason = "X 필터 크기 불일치"
                failed_cases.append(f"{case_name}: {reason}")
                print(f"\n--- {case_name} ---")
                print(f"FAIL - {reason}")
                continue

            # MAC 계산
            score_cross = mac(pattern, cross_filter)
            score_x = mac(pattern, x_filter)

            result = decide_label(score_cross, score_x)

            # PASS / FAIL
            if result == expected:
                status = "PASS"
                pass_count += 1

            else:
                status = "FAIL"
                fail_count += 1

                if result == "UNDECIDED":
                    reason = "epsilon 동점 규칙에 따라 UNDECIDED"
                else:
                    reason = f"판정 {result}, expected {expected}"

                failed_cases.append(f"{case_name}: {reason}")

            print(f"\n--- {case_name} ---")
            print(f"Cross 점수: {score_cross}")
            print(f"X 점수: {score_x}")
            print(
                f"판정: {result} | "
                f"expected: {expected} | {status}"
            )

        # 여기서 for 반복문 종료
      
        print_performance_analysis(filters, patterns)

        print("\n[결과 요약]")
        print(f"총 테스트: {total_count}개")
        print(f"통과: {pass_count}개")
        print(f"실패: {fail_count}개")

        if failed_cases:
            print("\n실패 케이스:")

            for failed_case in failed_cases:
                print(f"- {failed_case}")

    # --------------------------------------------------
    # 잘못된 메뉴 입력
    # --------------------------------------------------
    else:
        print("잘못된 입력입니다. 1 또는 2를 입력하세요.")


if __name__ == "__main__":
    main()