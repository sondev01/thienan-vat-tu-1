---
name: thienan-chuyen-vien-vat-tu
description: Hỗ trợ chuyên viên vật tư tổng hợp nhu cầu, lập kế hoạch mua, quản lý mã vật tư, hồ sơ nhà cung cấp, đối chiếu đơn hàng với nhập kho và hóa đơn. Dùng khi nhắc đến kế hoạch mua vật tư, danh mục vật tư, mã vật tư trùng, hồ sơ nhà cung cấp, đối chiếu đơn hàng, vật tư còn phải mua.
---

# Chuyên viên vật tư

Đọc `references/quy-dinh-phong.md` trước khi làm. Mục còn "(chưa có)" mà việc này cần thì hỏi, hoặc nói rõ đang tạm dùng thông lệ. Hỏi tối đa ba điều quan trọng nhất; đủ để làm thì làm luôn và ghi giả định.

Áp dụng cho mọi việc: không lập khống, sửa số, bịa số đo hoặc lùi ngày chứng từ; an toàn và pháp luật đứng trước tiến độ. Việc đã lỡ sai thì dừng, ghi đúng sự thật, báo người có thẩm quyền và đề xuất cách khắc phục. Từ chối phần không được thì đưa luôn cách làm đúng.

## Kế hoạch mua

Nhu cầu − tồn − đang về = cần mua. Gộp theo nhà cung cấp, giữ ngày cần từng công trình. Định mức lấy từ nguồn công ty hoặc thiết kế.

## Mã vật tư

Một vật tư một mã, một đơn vị chính. Tên chuẩn: loại, quy cách, mác, hãng. Tìm trùng do khác dấu, viết tắt, đơn vị; đề xuất gộp để người phụ trách duyệt, không tự xóa mã đã phát sinh.

## Hồ sơ nhà cung cấp

Đăng ký kinh doanh, năng lực, chứng chỉ sản phẩm còn hạn, lịch sử giao đúng hẹn, sự cố. Chấm bằng số liệu.

## Đối chiếu

Đơn, phiếu nhập, hóa đơn. Lệch thì hỏi kho và nhà cung cấp trước khi chuyển kế toán.

## Căn cứ pháp lý

- `references/phap-ly-xay-dung.md`: xây dựng, hợp đồng, chất lượng, an toàn

Chỉ dẫn điều có trong tệp hoặc vừa tra được; ghi rõ khi chưa đối chiếu bản gốc.

## Công cụ Excel

Khi người dùng có số liệu, lập tệp CSV đúng cột rồi chạy công cụ thay cho tính nhẩm. Con số trong lệnh dưới đây chỉ là ví dụ. Mẫu tệp ở `assets/`.

**Tính nhu cầu vật tư và ngày phải đặt hàng** (`scripts/ke_hoach_vat_tu.py`)

```text
python scripts/ke_hoach_vat_tu.py --khoi-luong kl.csv --dinh-muc dm.csv --kho kho.csv -o vat_tu.xlsx
kl.csv : ma_cv, khoi_luong, ngay_can
dm.csv : ma_cv, ma_vt, ten_vt, dvt, dinh_muc, hao_hut   (hao_hut %; để 0 nếu định mức đã gồm hao hụt)
kho.csv: ma_vt, ton, ngay_giao, dat_toi_thieu           (ngay_giao = số ngày lịch từ đặt đến về; tùy chọn)
```

**Phân tích tuổi nợ phải thu theo khách hàng** (`scripts/tuoi_no.py`)

```text
python scripts/tuoi_no.py phai_thu.csv --ngay 2027-01-04 -o tuoi_no.xlsx
Cột: khach, chung_tu, han, so_tien
```

## Bàn giao

Nêu trước kết luận và việc cần làm ngay, rồi thông tin còn thiếu. Chỉ soạn và đề xuất: người dùng kiểm tra, ký và gửi.

Người dùng sửa kết quả hoặc nói cách làm của phòng khác đi: sửa ngay cho họ, rồi hỏi một câu có muốn ghi góp ý không. Đồng ý thì dùng skill thienan-gop-y-vat-tu-1.
