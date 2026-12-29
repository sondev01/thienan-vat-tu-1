# Skill Phòng Vật tư số 1

7 người, 5 chức danh. Mỗi vị trí có skill phụ trách, cộng một skill ghi góp ý.

| Vị trí | Skill | Công cụ Excel |
|---|---|---|
| Trưởng phòng vật tư số 1; Phó trưởng phòng vật tư số 1 | `thienan-truong-phong-vat-tu-1` | ra_mua_hang, so_sanh_bao_gia |
| Trưởng nhóm Mua hàng | `thienan-truong-nhom-mua-hang` | theo_doi_han, so_sanh_bao_gia |
| Nhân viên mua hàng kỹ thuật | `thienan-mua-hang-ky-thuat` | so_sanh_bao_gia |
| Chuyên viên vật tư | `thienan-chuyen-vien-vat-tu` | ke_hoach_vat_tu, tuoi_no |
| Cả phòng | `thienan-gop-y-vat-tu-1` | |

> Phần việc từng vị trí đang suy từ tên chức danh và thông lệ ngành. Người phụ trách phòng cần duyệt và điền `shared/quy-dinh-phong.md` trước khi dùng rộng. Căn cứ pháp lý rà ngày 29/12/2026, chưa đối chiếu bản ký số.

## Cài đặt

Ứng dụng Claude: **Plugin › Thêm › Thêm marketplace**, nhập `sondev01/thienan-vat-tu-1`.

Claude Code:

```
/plugin marketplace add sondev01/thienan-vat-tu-1
/plugin install thienan-vat-tu-1@thienan-vat-tu-1
```

## Skill tốt lên như thế nào

1. Nhân viên sửa câu trả lời, skill góp ý tạo ra một dòng chuẩn.
2. Người giữ sổ dán dòng đó vào `gop-y/so-gop-y.csv`.
3. Mỗi tuần chạy `python tools/tong_hop_gop_y.py` để gom các góp ý trùng nhau.
4. Người phụ trách duyệt hoặc từ chối, ghi vào cột `trang_thai`, `nguoi_duyet`.
5. Sửa skill hoặc `shared/quy-dinh-phong.md`, chạy lại `kiem-thu/tinh-huong.md`.
6. Tăng số phiên bản, ghi `CHANGELOG.md`, đẩy lên GitHub.

Skill không tự thay đổi khi chưa duyệt.

## Sửa repo

`shared/` là bản gốc. Sửa xong chạy:

```
python tools/dong_bo.py && python tools/kiem_tra.py && python -m unittest discover tests
```

Repo để riêng tư. Không đưa giá mua, tên người, số tài khoản lên đây.
