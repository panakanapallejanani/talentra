"""Compact table spec for the Talentra schema (116 tables, 11 modules). Edit here, then run tools/gen_ddl.py.
Column line:  name type [null] [d=default] [cas|snull] [uq] [noidx]  [-- justification]
Types: ev:<enum_type> | fk:<table> | m (numeric(14,2)) | pct | ts | bool | v<N> | c<N> | raw SQL type.
Class: S = soft-delete, R = hard/reference, A = append-only."""
from spec_enums import ENUMS  # noqa
from spec_modules1 import M1
from spec_modules2 import M2
MODULES = M1 + M2
