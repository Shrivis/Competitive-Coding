from dataclasses import dataclass


@dataclass
class Group:
    group_id: str
    name: str
    member_ids: frozenset[str]