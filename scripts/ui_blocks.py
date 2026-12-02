# 화면 블록 종류(접시)를 양식으로 만들기

from typing import Literal
from pydantic import BaseModel, Field


class Metric(BaseModel):
    """큰 숫자 칸 하나"""

    type: Literal["metric"]
    label: str = Field(description="칸 이름. 예: 총 지출")
    value: str = Field(description="보여 줄 값. 예: 8만 원")


class BulletList(BaseModel):
    """글머리 목록"""

    type: Literal["list"]
    title: str = Field(description="목록 제목")
    items: list[str] = Field(description="목록의 항목들")


class Table(BaseModel):
    """표"""

    type: Literal["table"]
    columns: list[str] = Field(description="열 이름들")
    rows: list[list[str]] = Field(description="행들. 각 행은 열 개수와 같은 길이의 글자 목록")


class Screen(BaseModel):
    """화면 하나: 제목과 블록들"""

    title: str = Field(description="화면 제목")
    blocks: list[Metric | BulletList | Table] = Field(description="위에서 아래로 보여 줄 블록들")