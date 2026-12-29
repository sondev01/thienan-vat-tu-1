#!/usr/bin/env python3
"""Phân tích tuổi nợ phải thu theo khách hàng.

python tuoi_no.py phai_thu.csv --ngay 2027-01-04 -o tuoi_no.xlsx
Cột: khach, chung_tu, han, so_tien   (tùy chọn: da_tra, được trừ vào so_tien). Tiền khách ứng trước không tự bù trừ.
"""
import argparse
import datetime as dt

from openpyxl import Workbook

from xlsx_chung import (NEN_NHOM, TIEN, an_toan, chay, chu, doc_bang, ghi_hang, hang_tieu_de, luu, ngay, so, tieu_de, trang_in)

NHOM = ["Chưa đến hạn", "1-30 ngày", "31-60 ngày", "61-90 ngày", "Trên 90 ngày"]


def nhom_tuoi(qua_han):
    return 0 if qua_han <= 0 else 1 if qua_han <= 30 else 2 if qua_han <= 60 else 3 if qua_han <= 90 else 4


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bang")
    p.add_argument("--ngay", default=dt.date.today().isoformat())
    p.add_argument("-o", "--ra", default="tuoi_no.xlsx")
    a = p.parse_args()
    moc = ngay(a.ngay)
    dong, khach, co, cb = [], {}, {}, []
    for d in doc_bang(a.bang, ["khach", "chung_tu", "han", "so_tien"]):
        t, q = so(d, "so_tien") - so(d, "da_tra", 0.0), (moc - ngay(d["han"], f"Dòng {d['_hang']}")).days
        khoa = (chu(d, "khach"), chu(d, "chung_tu"), chu(d, "han"), chu(d, "so_tien"))
        if khoa in co:
            cb.append(f"Dòng {d['_hang']} trùng dòng {co[khoa]} ({khoa[0]}, {khoa[1]}): kiểm tra có nhập hai lần không")
        co.setdefault(khoa, d["_hang"])
        if t < 0:
            raise LoiDuLieu(f"Dòng {d['_hang']}: đã trả nhiều hơn số tiền. Khách trả trước thì để tệp riêng, không tự bù trừ")
        dong.append((chu(d, "khach"), chu(d, "chung_tu"), moc - dt.timedelta(q), t, max(q, 0), nhom_tuoi(q)))
        khach.setdefault(chu(d, "khach"), [0.0] * 5)[nhom_tuoi(q)] += t
    ds = sorted(khach.items(), key=lambda x: -sum(x[1][1:]))

    wb = Workbook()
    ws = wb.active
    ws.title = "Tuổi nợ"
    tieu_de(ws, f"TUỔI NỢ PHẢI THU ĐẾN {moc:%d/%m/%Y}", 8)
    hang_tieu_de(ws, 3, ["Khách hàng", *NHOM, "Tổng", "% quá hạn"], [34] + [19] * 6 + [11])
    dd = {k: TIEN for k in range(2, 8)} | {8: "0.0%"}
    for i, (k, v) in enumerate(ds, 4):
        ghi_hang(ws, i, [an_toan(k), *v, f"=SUM(B{i}:F{i})", f"=IF(G{i}=0,0,1-B{i}/G{i})"], dd)
    c = 3 + len(ds)
    ghi_hang(ws, c + 1, ["TỔNG"] + [f"=SUM({x}4:{x}{c})" for x in "BCDEFG"] + [f"=IF(G{c + 1}=0,0,1-B{c + 1}/G{c + 1})"], dd, dam=True, nen=NEN_NHOM)
    ct = wb.create_sheet("Chi tiết")
    hang_tieu_de(ct, 1, ["Khách hàng", "Chứng từ", "Hạn", "Số tiền", "Quá hạn (ngày)", "Nhóm"], [34, 26, 12, 20, 12, 16])
    for i, (k, s, h, t, q, n) in enumerate(sorted(dong, key=lambda x: (-x[4], -x[3])), 2):
        ghi_hang(ct, i, [an_toan(k), an_toan(s), h, t, q, NHOM[n]], {3: "dd/mm/yyyy", 4: TIEN})
    trang_in(ws)
    trang_in(ct)
    luu(wb, a.ra)

    tong = sum(x[3] for x in dong)
    qh = sum(x[3] for x in dong if x[5])
    print(f"Đã ghi {a.ra}\n  Tổng phải thu {tong:,.0f}; quá hạn {qh:,.0f} ({qh / tong * 100 if tong else 0:.1f}%); "
          f"trên 90 ngày {sum(x[3] for x in dong if x[5] == 4):,.0f}")
    for x in cb:
        print("CẢNH BÁO:", x)
    for k, v in ds[:5]:
        if sum(v[1:]):
            print(f"  {k}: quá hạn {sum(v[1:]):,.0f}")
    if tong and ds and max(sum(v) for v in khach.values()) > 0.4 * tong and len(khach) > 1:
        print("CẢNH BÁO: một khách hàng chiếm trên 40% tổng phải thu")


if __name__ == "__main__":
    chay(main)
