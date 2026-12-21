"""comp_build_types.py: the row shapes lint_covers.py reads out of a comp (order D1-7, ticket T6, 2026-12-20).

Types only: importing this module runs nothing but definitions. lint_covers.py imports it for real; the graph runs
lint_covers.py as a script (`python -u <path>`), so this folder is first on sys.path when it loads.
Both use TypedDict's call form because a row has a `from` key, and `from` is a Python keyword.
"""
from typing import TypedDict

# One row of the comp's COVERS array (lint_covers.parse_covers).
Cover = TypedDict("Cover", {"tIn": float, "tOut": float, "kind": str, "ref": str | None, "lead": bool, "cap": bool,
                            "state": str | None, "from": float | None})

# One row of the comp's FACE_BODY array (lint_covers.parse_face_body).
FaceBodyRow = TypedDict("FaceBodyRow", {"tIn": float, "tOut": float, "kind": str, "ref": str | None,
                                        "from": float | None})
