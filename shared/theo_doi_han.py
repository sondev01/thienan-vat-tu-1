#!/usr/bin/env python3
"""Theo dõi hạn hồ sơ, hợp đồng, giấy phép, văn bản, công nợ: việc quá hạn và sắp đến hạn xếp trước.

python theo_doi_han.py ho_so.csv --ngay 2027-01-11 --truoc 15 -o theo_doi_han.xlsx
Cột: ma, noi_dung, nguoi, han, trang_thai (chua/dang/cho_ben_ngoai/xong)   (tùy chọn: nhom, vuong_mac, buoc_tiep)
han để trống: đưa vào danh sách chưa có hạn, không tự đặt hạn.
"""
import argparse
import datetime as dt

from openpyxl import Workbook

from xlsx_chung import (NEN_CANH_BAO, NEN_NHAP, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang, ghi_canh_bao, ghi_hang, hang_tieu_de, luu, ngay, tieu_de, trang_in)


def xep(han, tt, nay, truoc):
    """-> (thứ tự, nhãn)."""
    if tt == "xong":
        return 4, "Xong"
    if han is None:
        return 2, "Chưa có hạn"
    con = (han - nay).days
    return (0, f"Quá hạn {-con} ngày") if con < 0 else (1, f"Còn {con} ngày") if con <= truoc else (3, f"Còn {con} ngày")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bang")
    p.add_argument("--ngay", default=dt.date.today().isoformat())
    p.add_argument("--truoc", type=int, default=15)
    p.add_argument("-o", "--ra", default="theo_doi_han.xlsx")
    a = p.parse_args()
    nay, ds, co, cb = ngay(a.ngay, "--ngay"), [], set(), []
    for d in doc_bang(a.bang, ["ma", "noi_dung", "nguoi", "han", "trang_thai"]):
        m, tt = chu(d, "ma"), chuan_hoa(d["trang_thai"])
        if not m or m in co:
            raise LoiDuLieu(f"Dòng {d['_hang']}: mã trống hoặc bị lặp ({m})")
        if tt not in ("chua", "dang", "cho_ben_ngoai", "xong"):
            raise LoiDuLieu(f"Dòng {d['_hang']}: trang_thai phải là chua, dang, cho_ben_ngoai hoặc xong")
        co.add(m)
        han = ngay(d["han"], f"Dòng {d['_hang']}") if chu(d, "han") else None
        ds.append((*xep(han, tt, nay, a.truoc), han, m, tt, d))
        if tt != "xong" and not chu(d, "nguoi"):
            cb.append(f"{m}: chưa có người phụ trách")
    ds.sort(key=lambda x: (x[0], x[2] or dt.date.max, x[3]))
    wb = Workbook()
    ws = wb.active
    ws.title = "Theo dõi"
    cot = ["Mã", "Nhóm", "Nội dung", "Người phụ trách", "Hạn", "Tình trạng hạn", "Trạng thái", "Vướng mắc", "Bước tiếp"]
    tieu_de(ws, f"THEO DÕI HẠN NGÀY {nay:%d/%m/%Y}", len(cot))
    hang_tieu_de(ws, 3, cot, [12, 16, 40, 20, 13, 17, 15, 30, 30])
    ten = {"chua": "Chưa làm", "dang": "Đang làm", "cho_ben_ngoai": "Chờ bên ngoài", "xong": "Xong"}
    for i, (tu, nhan, han, m, tt, d) in enumerate(ds, 4):
        ghi_hang(ws, i, [an_toan(m), an_toan(chu(d, "nhom")), an_toan(chu(d, "noi_dung")), an_toan(chu(d, "nguoi")), han, nhan, ten[tt], an_toan(chu(d, "vuong_mac")), an_toan(chu(d, "buoc_tiep"))],
                 {5: "dd/mm/yyyy"}, nen=NEN_CANH_BAO if tu == 0 else NEN_NHAP if tu in (1, 2) else None)
        if tu < 3:
            print(f"  {m} {chu(d, 'noi_dung')} | {chu(d, 'nguoi') or 'chưa có người'} | {nhan} | {ten[tt]}")
    dem = [sum(x[0] == k for x in ds) for k in range(5)]
    print(f"Tổng {len(ds)}: quá hạn {dem[0]}, sắp đến hạn {dem[1]}, chưa có hạn {dem[2]}, còn xa {dem[3]}, xong {dem[4]}")
    ghi_canh_bao(ws, len(ds) + 5, cb)
    trang_in(ws)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")


if __name__ == "__main__":
    chay(main)
