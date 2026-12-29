#!/usr/bin/env python3
"""Chép shared/ vào từng skill đang có tệp cùng tên.  --kiem-tra: chỉ báo lệch."""
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


def main():
    chi_kiem = "--kiem-tra" in sys.argv
    lech = []
    for a in sorted((GOC / "shared").iterdir()):
        con = "scripts" if a.suffix == ".py" else "references"
        lech += [(a, b) for b in sorted(GOC.glob(f"skills/*/{con}/{a.name}")) if a.read_bytes() != b.read_bytes()]
    for a, b in lech:
        print(("Lệch: " if chi_kiem else "Đã chép: ") + str(b.relative_to(GOC)))
        if not chi_kiem:
            b.write_bytes(a.read_bytes())
    sys.exit(1 if chi_kiem and lech else 0)


if __name__ == "__main__":
    main()
