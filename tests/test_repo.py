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

import openpyxl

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


class HoiQuy(unittest.TestCase):
    """Các lỗi đã gặp khi chạy thử câu hỏi thực tế; số liệu lấy đúng từ câu đã làm lộ lỗi."""

    def chay(self, tep, bang, *ds):
        f = next(iter([*GOC.glob(f"shared/{tep}.py"), *GOC.glob(f"skills/*/scripts/{tep}.py")]), None)
        if not f:
            self.skipTest("phòng không dùng")
        with tempfile.TemporaryDirectory() as t:
            ten = []
            for i, b in enumerate(bang):
                ten.append(str(Path(t) / f"{i}.csv"))
                Path(ten[-1]).write_text(b, encoding="utf-8")
            ra = Path(t) / "r.xlsx"
            r = subprocess.run([sys.executable, str(f), *[x.format(*ten) for x in ds], "-o", str(ra)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            o = [c for ws in openpyxl.load_workbook(ra) for h in ws.iter_rows(values_only=True) for c in h if c is not None]
            return r.stdout, o

    def test_nguong_am(self):
        f = GOC / "shared/so_nguong.py"
        if not f.exists():
            self.skipTest("phòng không dùng")
        d = nap(f).danh_gia
        self.assertEqual([d(-7.5, -8, 8, 5), d(0, -8, 8, 5), d(-9, -8, 8, 5), d(-5, None, -4, 10)], ["Gần ngưỡng", "Đạt", "VƯỢT", "Đạt"])

    def test_dat_toi_thieu(self):
        f = next(iter([*GOC.glob("shared/ke_hoach_vat_tu.py"), *GOC.glob("skills/*/scripts/ke_hoach_vat_tu.py")]), None)
        if not f:
            self.skipTest("phòng không dùng")
        d = nap(f).luong_dat
        self.assertEqual([d(251, 200, 0), d(150, 200, 0), d(251, 200, 50), d(0, 200, 50), d(8000, 0, 1000)], [251, 200, 300, 0, 8000])

    def test_ra_soat(self):
        _, o = self.chay("ra_soat_du_toan", ["ma,cong_tac,dvt,khoi_luong,don_gia,thanh_tien\nA1,Ván khuôn cột,100m2,78,15000000,1170000000\n"
                                             "B1,Xây tường 220,m3,40,1800000,72000000\nB2,Xây tường 220,m3,40,1800000,72000000\n"], "{0}")
        o = " ".join(map(str, o))
        self.assertIn("quên chia 100", o)
        self.assertIn("cùng tên", o)

    def test_ngan_sach_nguon_thu(self):
        _, o = self.chay("ngan_sach", ["khoan_muc,loai,kh_nam,kh_luy_ke,tt_luy_ke,bien_doi\nDoanh thu xây lắp,thu,10000,5000,4000,\n"
                                       "Doanh thu khác,thu,2000,1000,2000,\nGiá vốn,chi,8000,4000,3700,Doanh thu xây lắp\n"], "{0}", "--nguong-tien", "500")
        self.assertIn("=D6*$E$4/$D$4", o)

    def test_han_nguy_hiem(self):
        r, o = self.chay("theo_doi_han", ["ma,noi_dung,nguoi,han,trang_thai,muc_do,can_truoc\nA,Nộp hồ sơ,X,2027-01-01,chua,,\n"
                                          "B,Hố đào sạt,Y,2027-01-20,chua,nguy_hiem,\nC,Trả lời RFI,Z,2027-01-20,chua,,2027-01-13\n"], "{0}", "--ngay", "2027-01-11")
        self.assertIn("NGUY HIỂM", r)
        self.assertLess(o.index("B"), o.index("A"))
        self.assertTrue(any("muộn 7 ngày" in str(x) for x in o))

    def test_tuoi_no_trung(self):
        r, _ = self.chay("tuoi_no", ["khach,chung_tu,han,so_tien,da_tra\nA,HD1,2026-12-01,100,40\nA,HD1,2026-12-01,100,40\n"], "{0}", "--ngay", "2027-01-04")
        self.assertIn("trùng dòng", r)

    def test_ten_ncc(self):
        r, _ = self.chay("ra_mua_hang", ["ngay,nha_cung_cap,noi_dung,so_tien\n2027-01-04,Cty TNHH Minh Phát,Sơn,30\n2027-01-06,Công ty Minh Phát,Sơn,30\n"], "{0}", "--nguong", "50", "--cua-so", "30")
        self.assertIn("đã gộp các tên gần giống", r)

    def test_dau_tu_cham(self):
        r, _ = self.chay("dau_tu", ["phuong_an,nam,thu,chi\nA,0,0,100\nA,1,121,0\n"], "{0}", "--lai-suat", "10")
        self.assertIn("NPV 10.00", r)
        self.assertIn("chậm 1 năm: 0.00", r)

    def test_tien_do_nguoi(self):
        r, _ = self.chay("tien_do_cpm", ["ma,ten,thoi_gian,truoc,nhan_cong\nA,Đào,3,,10\nB,Đắp,3,,10\n"], "{0}", "--bat-dau", "2027-01-04", "--han", "2027-01-05", "--toi-da-nguoi", "15")
        self.assertIn("VƯỢT 15 người", r)
        self.assertIn("ít nhất 1 ngày", r)

    def test_thay_doi_du_bao(self):
        r, _ = self.chay("so_thay_doi", ["ma,noi_dung,nguon,ngay,gia_de_nghi,gia_duyet,chi_phi,so_ngay,trang_thai,da_lam,kha_nang\n"
                                         "T1,Thêm,CĐT,2027-01-04,200,,,0,da_gui,khong,50\n"], "{0}", "--gia-hd", "1000", "--ngay", "2027-01-11", "--ngan-sach", "1050")
        self.assertIn("1,100", r)
        self.assertIn("VƯỢT 50", r)

    def test_cau_thap_chuyen(self):
        r, o = self.chay("theo_doi_thiet_bi", ["ma_tb,ten,can_kiem_dinh,han_kiem_dinh,han_bao_duong\nCT1,Cẩu tháp 1,co,2027-12-01,2027-06-01\n",
                                               "ma_tb,cong_trinh,tu_ngay,den_ngay\nCT1,X,2027-01-04,2027-02-01\nCT1,Y,2027-02-10,2027-03-01\n"], "{0}", "--dieu-dong", "{1}", "--ngay", "2027-01-05")
        self.assertTrue(any("kiểm định lại" in str(x) for x in [r, *o]))

    def test_danh_muc_lac_quan(self):
        r, _ = self.chay("danh_muc", ["cong_trinh,gia_hd,gia_von_kh,pct_kh,pct_tt,chi_phi_tt,uoc_con_lai\nA,100,90,50,50,48,44\n"], "{0}")
        self.assertIn("theo CPI", r)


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
