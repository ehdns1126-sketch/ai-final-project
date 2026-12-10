import pytest
import config
from main import 읽기, 정제

설정 = config.설정()
최댓값 = 설정["최댓값"]


def 행(분류, 값):
    """테스트용 행 하나 — 열 이름은 config.py에서 가져온다"""
    return {설정["날짜열"]: "2026-03-01", 설정["분류열"]: 분류, 설정["수치열"]: 값}


def test_정상_행은_남는다():
    남김, 버림 = 정제([행("수학", "60")], 설정)
    assert 남김 == [("2026-03-01", "수학", 60)]


def test_빈_칸은_버린다():
    남김, 버림 = 정제([행("수학", "")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1

def test_없는_파일은_오류를_낸다():
    # 공통 버그 ① 을 지킨다
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")


@pytest.mark.parametrize("값, 남는가", [
    (최댓값 - 1, True), (최댓값, True), (최댓값 + 1, False),
])
def test_최댓값까지는_남는다(값, 남는가):
    # 공통 버그 ② 를 지킨다
    남김, 버림 = 정제([행("수학", str(값))], 설정)
    assert (len(남김) == 1) == 남는가

def test_같은_과목은_하나로_묶인다():
    남김, 버림 = 정제([
        행("수학", "60"),
        행("수 학", "30"),
        행("Math", "30"),
    ], 설정)
    assert {분류 for 날짜, 분류, 값 in 남김} == {"수학"}