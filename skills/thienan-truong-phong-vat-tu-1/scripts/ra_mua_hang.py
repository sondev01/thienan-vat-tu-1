#!/usr/bin/env python3
"""Rà danh sách mua hàng tìm dấu hiệu cần kiểm tra: chia nhỏ dưới ngưỡng duyệt, thiếu báo giá, tập trung nhà cung cấp, số tiền lặp.

python ra_mua_hang.py mua_hang.csv --nguong 50 --cua-so 30 -o ra_mua_hang.xlsx
Cột: ngay, nha_cung_cap, noi_dung, so_tien   (tùy chọn: nguoi_chon, so_bao_gia, cong_trinh, ghi_chu)
--nguong: mức phải trình duyệt, cùng đơn vị với so_tien. --cua-so: số ngày để cộng dồn đơn cùng nhà cung cấp, cùng công trình.
Tên như "Cty TNHH Minh Phát" và "Công ty Minh Phát" được gộp làm một và báo để đối chiếu mã số thuế.
Kết quả là dấu hiệu, không phải bằng chứng sai phạm.
"""
import argparse
import re

from openpyxl import Workbook

from xlsx_chung import (NEN_CANH_BAO, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang, ghi_hang, hang_tieu_de, luu, ngay, so, tieu_de, trang_in)


def chia_nho(don, nguong, cua_so):
    """don: [(ngày, khóa, tiền, chỉ số)] -> [[chỉ số]] nhóm đơn dưới ngưỡng, cùng khóa, cộng trong cửa sổ thì vượt ngưỡng."""
    kq = []
    for khoa in dict.fromkeys(x[1] for x in don):
        nhom = []
        for x in sorted(x for x in don if x[1] == khoa and x[2] < nguong):
            if nhom and (x[0] - nhom[0][0]).days >= cua_so:
                kq.append(nhom)
                nhom = []
            nhom.append(x)
        kq.append(nhom)
    return [[x[3] for x in n] for n in kq if len(n) > 1 and sum(x[2] for x in n) >= nguong]


def khoa_ncc(ten):
    """Bỏ chữ chỉ loại hình doanh nghiệp để 'Cty TNHH Minh Phát' và 'Công ty Minh Phát' về cùng một khóa."""
    bo = r"(cong_ty|cty|ct|tnhh|co_phan|cp|ctcp|mtv|mot_thanh_vien|hai_thanh_vien|dntn|doanh_nghiep_tu_nhan)"
    k = re.sub(rf"(^|_){bo}(?=_|$)", "", re.sub(rf"(^|_){bo}(?=_|$)", "", chuan_hoa(ten))).strip("_")
    return k or chuan_hoa(ten)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bang")
    p.add_argument("--nguong", type=float, required=True)
    p.add_argument("--cua-so", type=int, default=30)
    p.add_argument("--so-bao-gia", type=int, default=3, help="số báo giá tối thiểu theo quy định công ty")
    p.add_argument("-o", "--ra", default="ra_mua_hang.xlsx")
    a = p.parse_args()
    if a.nguong <= 0 or a.cua_so < 1:
        p.error("ngưỡng và số ngày phải lớn hơn 0")
    ds = []
    for d in doc_bang(a.bang, ["ngay", "nha_cung_cap", "noi_dung", "so_tien"]):
        ncc = chu(d, "nha_cung_cap")
        if not ncc:
            raise LoiDuLieu(f"Dòng {d['_hang']}: thiếu nhà cung cấp. Ghi chú chung để ở tệp khác")
        ds.append({"h": d["_hang"], "n": ngay(d["ngay"], f"Dòng {d['_hang']}"), "ncc": ncc, "nd": chu(d, "noi_dung"), "t": so(d, "so_tien"),
                   "ng": chu(d, "nguoi_chon"), "bg": int(so(d, "so_bao_gia")) if chu(d, "so_bao_gia") else None, "ct": chu(d, "cong_trinh"),
                   "gc": chu(d, "ghi_chu"), "co": []})
    dau, tien = [], lambda x: f"{x:,.10g}"  # noqa: E731

    def them(ten, so_lieu, khac, x, nhan, dau_tien=False):
        dau.insert(0 if dau_tien else len(dau), (ten, so_lieu, khac, [y["h"] for y in x]))
        for y in x:
            y["co"].append(nhan)

    giua = sorted(y["t"] for y in ds)[len(ds) // 2]
    lech = [y for y in ds if len(ds) > 3 and giua > 0 and (y["t"] >= 10000 * giua or 0 < y["t"] * 10000 <= giua)]
    if lech:
        them("NGHI NHẬP SAI ĐƠN VỊ TIỀN", "; ".join(f"dòng {y['h']}: {tien(y['t'])}" for y in lech), "Sửa về cùng đơn vị với --nguong rồi chạy lại; các dấu hiệu khác chưa đủ tin", lech, "nghi sai đơn vị", True)
    ten_goc = {}
    for y in ds:
        ten_goc.setdefault(khoa_ncc(y["ncc"]), {})[chuan_hoa(y["ncc"])] = y["ncc"]
    for v in ten_goc.values():
        if len(v) > 1:
            print("LƯU Ý: đã gộp các tên gần giống, đối chiếu mã số thuế trước khi kết luận:", "; ".join(v.values()))
    don = [(x["n"], khoa_ncc(x["ncc"]) + "|" + chuan_hoa(x["ct"]), x["t"], i) for i, x in enumerate(ds)]
    for nhom in chia_nho(don, a.nguong, a.cua_so):
        x = [ds[i] for i in nhom]
        them("Nhiều đơn dưới ngưỡng, cộng lại vượt ngưỡng", f"{x[0]['ncc']}: {len(x)} đơn từ {x[0]['n']:%d/%m/%Y} đến {x[-1]['n']:%d/%m/%Y}, tổng "
             f"{tien(sum(y['t'] for y in x))}, mỗi đơn dưới {a.nguong:g}", "Gọi hàng từng đợt mà không ai gộp", x, "cộng dồn vượt ngưỡng")
    sat = [y for y in ds if 0.95 * a.nguong <= y["t"] < a.nguong]
    if len(sat) > 1:
        them(f"Đơn sát ngay dưới ngưỡng {a.nguong:g}", f"{len(sat)} đơn từ {tien(min(y['t'] for y in sat))} đến {tien(max(y['t'] for y in sat))}",
             "Trùng hợp về khối lượng xe, bao gói", sat, "sát ngưỡng")
    it = [y for y in ds if y["bg"] is not None and y["bg"] < a.so_bao_gia]
    if it:
        them(f"Dưới {a.so_bao_gia} báo giá", f"{len(it)} đơn, tổng {tien(sum(y['t'] for y in it))}", "Đơn nhỏ được miễn báo giá, hoặc nhà cung cấp độc quyền", it, "thiếu báo giá")
    lap = {}
    for y in ds:
        lap.setdefault((khoa_ncc(y["ncc"]), y["t"]), []).append(y)
    for v in lap.values():
        if len(v) > 1:
            ngay_nd = {}
            for y in v:
                ngay_nd.setdefault((y["n"], chuan_hoa(y["nd"]), chuan_hoa(y["ct"])), []).append(y)
            for k in ngay_nd.values():
                if len(k) > 1:
                    them("NGHI GHI HOẶC TRẢ HAI LẦN", f"{k[0]['ncc']} ngày {k[0]['n']:%d/%m/%Y}: {len(k)} đơn giống hệt, mỗi đơn {tien(k[0]['t'])}",
                         "Hai chuyến hàng thật; phải có đủ phiếu nhập, phiếu cân cho từng đơn, số hóa đơn khác nhau chưa đủ", k, "nghi trùng", True)
            if len(ngay_nd) == 1:
                continue
            them("Cùng nhà cung cấp, cùng số tiền", f"{v[0]['ncc']}: {len(v)} đơn cùng {tien(v[0]['t'])}", "Mua định kỳ cùng khối lượng; cũng có thể nhập hoặc trả hai lần", v, "trùng số tiền")
    for y in ds:
        if any(k in chuan_hoa(y["gc"]) for k in ("doi_tai_khoan", "tai_khoan_moi", "doi_so_tai_khoan")):
            them("KHẨN: đổi tài khoản nhận tiền", f"{y['ncc']} ngày {y['n']:%d/%m/%Y}, {tien(y['t'])}: {y['gc']}",
                 "Nhà cung cấp đổi ngân hàng thật; phải gọi số cũ để xác minh trước khi trả", [y], "đổi tài khoản", True)

    tc = sum(y["t"] for y in ds)
    print(f"Đang dùng: ngưỡng duyệt {a.nguong:g}, tối thiểu {a.so_bao_gia} báo giá; xác nhận với quy định công ty")
    wb = Workbook()
    ws = wb.active
    ws.title = "Dấu hiệu"
    tieu_de(ws, "DẤU HIỆU CẦN KIỂM TRA TRONG MUA HÀNG", 5)
    hang_tieu_de(ws, 3, ["Dấu hiệu", "Số liệu", "Cũng có thể do", "Dòng dữ liệu", "Kết quả kiểm tra"], [36, 64, 44, 18, 36])
    for i, x in enumerate(dau, 4):
        ghi_hang(ws, i, [x[0], an_toan(x[1]), x[2], ", ".join(map(str, x[3])), None])
    ws.cell(6 + len(dau), 1, "Đây là dấu hiệu, chưa phải bằng chứng. Không kết luận về cá nhân từ bảng này.")
    ct = wb.create_sheet("Giao dịch")
    hang_tieu_de(ct, 1, ["Dòng", "Ngày", "Nhà cung cấp", "Nội dung", "Số tiền", "Người chọn", "Số báo giá", "Công trình", "Ghi chú", "Dấu hiệu"],
                 [7, 12, 28, 34, 15, 16, 9, 18, 40, 34])
    for i, y in enumerate(sorted(ds, key=lambda y: y["n"]), 2):
        ghi_hang(ct, i, [y["h"], y["n"], an_toan(y["ncc"]), an_toan(y["nd"]), y["t"], an_toan(y["ng"]), y["bg"], an_toan(y["ct"]), an_toan(y["gc"]),
                         ", ".join(dict.fromkeys(y["co"]))], {2: "dd/mm/yyyy", 5: "#,##0.##"}, nen=NEN_CANH_BAO if y["co"] else None)
    tk = wb.create_sheet("Tập trung")
    hang_tieu_de(tk, 1, ["Loại", "Tên", "Số đơn", "Tổng tiền", "% tổng"], [18, 34, 9, 18, 9])
    i = 2
    for loai, k in (("Nhà cung cấp", "ncc"), ("Người chọn", "ng")):
        gop = {}
        for y in ds:
            gop.setdefault(y[k] or "(không ghi)", []).append(y["t"])
        for t, v in sorted(gop.items(), key=lambda z: -sum(z[1])):
            ghi_hang(tk, i, [loai, an_toan(t), len(v), sum(v), sum(v) / tc if tc else 0], {4: "#,##0.##", 5: "0%"})
            i += 1
    for w in (ws, ct, tk):
        trang_in(w)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}: {len(ds)} giao dịch, {len(dau)} dấu hiệu")
    for x in dau:
        print(f"  {x[0]}: {x[1]} (dòng {', '.join(map(str, x[3]))})")
    print("  Công cụ không thấy được: báo giá giống nhau, hàng thiếu so hóa đơn, nhà cung cấp mới lập hoặc trùng địa chỉ. Phải xem chứng từ")


if __name__ == "__main__":
    chay(main)
