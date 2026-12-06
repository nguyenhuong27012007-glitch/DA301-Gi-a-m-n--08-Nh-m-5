"""Deterministic Analytics Pipeline Skills for DA301 - De 08 (Trung tam dao tao Hoc Mo)."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def resolve_data_dir(data_dir: str | Path | None = None) -> Path:
    """Resolve read-only input dataset directory deterministically."""
    if data_dir is not None:
        p = Path(data_dir).resolve()
        if not p.exists():
            raise FileNotFoundError(f"Thư mục dữ liệu không tồn tại: {p}")
        return p

    candidates = [
        PROJECT_ROOT / "Du_lieu" / "De_08",
        PROJECT_ROOT / "DA301-Giữa môn-De_08-FILE DỮ LIỆU",
    ]
    for candidate in candidates:
        if candidate.exists() and (candidate / "schema_mapping.json").exists():
            return candidate.resolve()
    raise FileNotFoundError(
        "Không tìm thấy thư mục dữ liệu gốc 'Du_lieu/De_08' hoặc 'DA301-Giữa môn-De_08-FILE DỮ LIỆU'."
    )
