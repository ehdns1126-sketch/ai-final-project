# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import argparse
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        if 설정["이름"] == "공부시간":
            분류 = {"수 학": "수학", "Math": "수학"}.get(분류, 분류)
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]
        결과[분류][0] = 결과[분류][0] + 값
        결과[분류][1] = 결과[분류][1] + 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)
    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 기간평균(남김, 시작, 끝):
    """시작과 끝 날짜 사이의 평균 수치를 돌려준다."""
    기간값 = [값 for 날짜, 분류, 값 in 남김 if 시작 <= 날짜 <= 끝]
    if not 기간값:
        return None
    return sum(기간값) / len(기간값)


def 기간비교_출력하기(남김, 설정, 시작1, 끝1, 시작2, 끝2):
    """두 기간의 평균과 차이를 출력한다."""
    평균1 = 기간평균(남김, 시작1, 끝1)
    평균2 = 기간평균(남김, 시작2, 끝2)
    단위 = 설정["단위"]

    print()
    print("[기간별 평균]")
    if 평균1 is None:
        print("  %s ~ %s: 데이터가 없습니다" % (시작1, 끝1))
    else:
        print("  %s ~ %s: %.1f %s" % (시작1, 끝1, 평균1, 단위))

    if 평균2 is None:
        print("  %s ~ %s: 데이터가 없습니다" % (시작2, 끝2))
    else:
        print("  %s ~ %s: %.1f %s" % (시작2, 끝2, 평균2, 단위))

    if 평균1 is not None and 평균2 is not None:
        print("  평균 차이: %.1f %s" % (평균2 - 평균1, 단위))


def 인수_읽기():
    """기간 비교 옵션을 읽는다."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--start1")
    parser.add_argument("--end1")
    parser.add_argument("--start2")
    parser.add_argument("--end2")
    return parser.parse_args()


def main():
    설정 = config.설정()
    인수 = 인수_읽기()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    기간옵션 = (인수.start1, 인수.end1, 인수.start2, 인수.end2)
    if all(기간옵션):
        기간비교_출력하기(남김, 설정, *기간옵션)
    elif any(기간옵션):
        raise ValueError("기간 비교에는 시작일과 종료일 4개를 모두 입력해야 합니다")
    else:
        분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
