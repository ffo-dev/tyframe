from collections.abc import Sequence
from typing import Literal

PolarsJoinType = Literal['inner', 'left', 'right', 'outer', 'semi', 'anti', 'cross']


def flip_bool(v: bool | Sequence[bool]) -> bool | Sequence[bool]:  # noqa: FBT001
    if isinstance(v, bool):
        return not v
    return tuple(not el for el in v)
