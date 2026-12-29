"""python -m unittest discover tests"""
import csv
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

os.environ["KHONG_TINH_LAI"] = "1"
GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / "shared"))
COT = "ngay skill vi_tri ma_van_de skill_da_lam nen_lam ly_do muc_do trang_thai nguoi_duyet".split()


def nap(tep):
    s = importlib.util.spec_from_file_location(tep.stem, tep)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


class CongCu(unittest.TestCase):
    def test_chay_mau(self):
        for sk, tep, ds in json.loads((GOC / "tests/cong_cu.json").read_text(encoding="utf-8")):
            with self.subTest(f"{sk}/{tep}"), tempfile.TemporaryDirectory() as t:
                ra = [] if tep == "cham_thanh_toan.py" else ["-o", str(Path(t) / "r.xlsx")]
                r = subprocess.run([sys.executable, f"scripts/{tep}", *ds, *ra], cwd=GOC / "skills" / sk, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_luong(self):
        f = GOC / "shared/bang_luong.py"
        if not f.exists():
            self.skipTest("phòng không dùng")
        m = nap(f)
        for tntt, dung in ((0, 0), (10e6, 5e5), (30e6, 25e5), (60e6, 85e5), (100e6, 205e5), (120e6, 275e5)):
            self.assertAlmostEqual(m.thue(tntt), dung)
        ts = {"bhxh": 8, "bhyt": 1.5, "bhtn": 1, "muc_tham_chieu": 2530000, "giam_tru_ban_than": 15500000, "giam_tru_phu_thuoc": 6200000, "ltt_1": 5700000}
        self.assertAlmostEqual(m.tinh(50e6, 26, 26, 0, 0, 50e6, 0, 1, 0, ts)[-1], 42325000)
        self.assertAlmostEqual(m.tinh(80e6, 26, 26, 0, 0, 80e6, 2, 1, 0, ts)[1], 5607000)

    def test_nguong(self):
        f = GOC / "shared/so_nguong.py"
        if not f.exists():
            self.skipTest("phòng không dùng")
        d = nap(f).danh_gia
        self.assertEqual([d(5, 6, 9, 5), d(9.1, 6, 9, 5), d(7.5, 6, 9, 5), d(96, None, 100, 10), d(100, None, 100, 10)],
                         ["VƯỢT", "VƯỢT", "Đạt", "Gần ngưỡng", "Gần ngưỡng"])

    def test_han(self):
        f = GOC / "shared/theo_doi_han.py"
        if not f.exists():
            self.skipTest("phòng không dùng")
        import datetime as dt
        x, n = nap(f).xep, dt.date(2027, 1, 11)
        self.assertEqual([x(dt.date(2027, 1, 10), "dang", n, 15)[0], x(n, "dang", n, 15)[1], x(None, "chua", n, 15)[0], x(dt.date(2026, 1, 1), "xong", n, 15)[0]],
                         [0, "Còn 0 ngày", 2, 4])


class GopY(unittest.TestCase):
    def d(self, ma, muc, tt="moi", nguoi=""):
        sk = sorted(p.name for p in (GOC / "skills").iterdir())[0]
        return dict(zip(COT, ["2027-01-01", sk, "x", ma, "a", "b", "c", muc, tt, nguoi]))

    def test_xep(self):
        g = nap(GOC / "tools/tong_hop_gop_y.py").gom([self.d("x", "thap"), self.d("x", "thap"), self.d("y", "cao"), self.d("z", "cao", "tu-choi")])
        self.assertEqual([k[1] for k, _ in g], ["y", "x"])

    def test_duyet_thieu_nguoi(self):
        with self.assertRaises(ValueError):
            nap(GOC / "tools/tong_hop_gop_y.py").gom([self.d("x", "cao", "duyet")])

    def test_cot(self):
        with open(GOC / "gop-y/so-gop-y.csv", encoding="utf-8") as f:
            self.assertEqual(next(csv.reader(f)), COT)


class DocSo(unittest.TestCase):
    def test_doc_so(self):
        s = importlib.util.spec_from_file_location("xc", GOC / "shared/xlsx_chung.py")
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        for v, dung in (("1.500.000.000", 1.5e9), ("1,500,000", 1.5e6), ("1.234,5", 1234.5), ("1234.5", 1234.5), ("-2.000.000", -2e6)):
            self.assertEqual(m.so({"so_tien": v}, "so_tien", am=True), dung)
        for v in ("17.600", "17,600", "12,5", "abc"):
            with self.assertRaises(m.LoiDuLieu):
                m.so({"so_tien": v}, "so_tien")


if __name__ == "__main__":
    unittest.main()
