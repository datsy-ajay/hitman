from dataclasses import asdict, dataclass
from typing import Any, Mapping, Optional


@dataclass
class Expense:
    """Domain model for a personal expense."""

    id: Optional[int] = None
    title: str = ""
    amount: float = 0.0
    category: str = ""
    date: str = ""
    description: str = ""

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "Expense":
        """Build an expense from a SQLite row or mapping."""
        return cls(
            id=row["id"],
            title=row["title"],
            amount=float(row["amount"]),
            category=row["category"],
            date=row["date"],
            description=row["description"] or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Return the JSON representation of this expense."""
        return asdict(self)
