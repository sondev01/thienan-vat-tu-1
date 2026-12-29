#!/usr/bin/env python3
"""Theo dõi hạn hồ sơ, hợp đồng, giấy phép, văn bản, công nợ: việc quá hạn và sắp đến hạn xếp trước.

python theo_doi_han.py ho_so.csv --ngay 2027-01-11 --truoc 15 -o theo_doi_han.xlsx
Cột: ma, noi_dung, nguoi, han, trang_thai (chua/dang/cho_ben_ngoai/xong/con_han)
Tùy chọn: nhom, vuong_mac, buoc_tiep
          muc_do     nguy_hiem (nguy hiểm tính mạng: luôn xếp đầu), cao (hạn tòa, thuế, bảo lãnh...), thuong
          bao_truoc  số ngày phải làm trước hạn (nộp gia hạn, báo chấm dứt): công cụ xếp theo hạn trừ số ngày này
          can_truoc  ngày công việc cần kết quả; hạn muộn hơn ngày này thì báo và xếp theo ngày sớm hơn
          phu_thuoc  mã việc phải xong trước; hạn sớm hơn việc đó thì báo sai trình tự
con_han = giấy tờ còn hiệu lực, chỉ theo dõi. Ngày làm việc phải đổi ra ngày cụ thể trước khi nhập.
han để trống: đưa vào danh sách chưa có hạn, không tự đặt hạn.
"""
import argparse
import datetime as dt

from openpyxl import Workbook

from xlsx_chung import (NEN_CANH_BAO, NEN_NHAP, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang, ghi_canh_bao, ghi_hang, hang_tieu_de, luu, ngay, so, tieu_de, trang_in)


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
    nay, ds, co, cb, thieu, hoan = ngay(a.ngay, "--ngay"), [], {}, [], [], []
    for d in doc_bang(a.bang, ["ma", "noi_dung", "nguoi", "han", "trang_thai"]):
        m, tt = chu(d, "ma"), chuan_hoa(d["trang_thai"])
        if not m or m in co:
            raise LoiDuLieu(f"Dòng {d['_hang']}: mã trống hoặc bị lặp ({m})")
        if tt not in ("chua", "dang", "cho_ben_ngoai", "xong", "con_han"):
            raise LoiDuLieu(f"Dòng {d['_hang']}: trang_thai phải là chua, dang, cho_ben_ngoai, xong hoặc con_han")
        md = chuan_hoa(d.get("muc_do")) or "thuong"
        if md not in ("nguy_hiem", "cao", "thuong"):
            raise LoiDuLieu(f"Dòng {d['_hang']}: muc_do phải là nguy_hiem, cao hoặc thuong")
        han = ngay(d["han"], f"Dòng {d['_hang']}") if chu(d, "han") else None
        co[m], moc, vi = (han, tt), han, []
        if han and chu(d, "bao_truoc"):
            moc = han - dt.timedelta(int(so(d, "bao_truoc")))
            vi.append(f"phải làm trước {moc:%d/%m/%Y}")
        if chu(d, "can_truoc"):
            can = ngay(d["can_truoc"], f"Dòng {d['_hang']}, cột can_truoc")
            if tt != "xong" and (han is None or han > can):
                cb.append(f"{m}: công việc cần trước {can:%d/%m/%Y} nhưng hạn " + (f"là {han:%d/%m/%Y}, muộn {(han - can).days} ngày" if han else "chưa có"))
            if moc is None or can < moc:
                moc = can
                vi.append(f"công việc cần {can:%d/%m/%Y}")
        tu, nhan = xep(moc, tt, nay, a.truoc)
        if md == "nguy_hiem" and tt != "xong":
            tu, nhan = -1, "NGUY HIỂM, xử lý ngay. " + nhan
        if tt not in ("xong", "con_han") and moc and moc >= nay and (moc.weekday() > 4 or (moc.month, moc.day) == (1, 1)):
            vi.append("rơi vào cuối tuần hoặc 01/01, làm trước đó")
        ds.append((tu, "; ".join([nhan, *vi]), han, m, tt, d, moc, md))
        if chu(d, "phu_thuoc"):
            hoan.append((m, han, tt, [x.strip() for x in chu(d, "phu_thuoc").split(";") if x.strip()]))
        if tt != "xong" and not chu(d, "nguoi"):
            thieu.append(m)
    for m, han, tt, truoc in hoan:
        for t in truoc:
            if t not in co:
                raise LoiDuLieu(f"{m}: phu_thuoc ghi mã {t} không có trong bảng")
            h2, tt2 = co[t]
            if tt2 != "xong" and tt == "xong":
                cb.append(f"{m}: đã ghi xong nhưng việc phải làm trước là {t} chưa xong")
            elif tt2 != "xong" and (h2 is None or (han and han < h2)):
                cb.append(f"{m}: sai trình tự, phải sau {t} nhưng {t} " + (f"hạn {h2:%d/%m/%Y}" if h2 else "chưa có hạn"))
    if thieu:
        cb.append(f"{len(thieu)} việc chưa có người phụ trách: {', '.join(thieu)}")
    ds.sort(key=lambda x: (x[0], x[7] != "cao", x[6] or dt.date.max, x[3]))
    wb = Workbook()
    ws = wb.active
    ws.title = "Theo dõi"
    cot = ["Mã", "Nhóm", "Nội dung", "Người phụ trách", "Hạn", "Tình trạng hạn", "Trạng thái", "Vướng mắc", "Bước tiếp"]
    tieu_de(ws, f"THEO DÕI HẠN NGÀY {nay:%d/%m/%Y}", len(cot))
    hang_tieu_de(ws, 3, cot, [12, 16, 40, 20, 13, 30, 15, 30, 30])
    ten = {"chua": "Chưa làm", "dang": "Đang làm", "cho_ben_ngoai": "Chờ bên ngoài", "xong": "Xong", "con_han": "Còn hiệu lực"}
    for i, (tu, nhan, han, m, tt, d, _, md) in enumerate(ds, 4):
        ghi_hang(ws, i, [an_toan(m), an_toan(chu(d, "nhom")), an_toan(chu(d, "noi_dung")), an_toan(chu(d, "nguoi")), han, nhan, ten[tt], an_toan(chu(d, "vuong_mac")), an_toan(chu(d, "buoc_tiep"))],
                 {5: "dd/mm/yyyy"}, nen=NEN_CANH_BAO if tu < 1 else NEN_NHAP if tu in (1, 2) else None)
        if tu < 3:
            print(f"  {m} {chu(d, 'noi_dung')} | {chu(d, 'nguoi') or 'chưa có người'} | {nhan} | {ten[tt]}")
    dem = [sum(x[0] == k for x in ds) for k in range(5)]
    nguy = sum(x[0] == -1 for x in ds)
    if nguy:
        print(f"CÓ {nguy} VIỆC NGUY HIỂM TÍNH MẠNG: yêu cầu dừng ngay, nêu đầu báo cáo")
    print(f"Tổng {len(ds)}: quá hạn {dem[0]}, sắp đến hạn {dem[1]}, chưa có hạn {dem[2]}, còn xa {dem[3]}, xong {dem[4]}")
    ghi_canh_bao(ws, len(ds) + 5, cb)
    trang_in(ws)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")


if __name__ == "__main__":
    chay(main)
