# NLP tiếng Việt (tách từ, NER, sentiment)

> Bài toán 3/4 — nguồn: `Tổng hợp Repo AI Thực chiến.xlsx`, sheet `Repo Tổng Hợp`, dòng 18

Toolkit xử lý văn bản tiếng Việt cho phân tích bình luận, review du lịch, mạng xã hội.

| | |
|---|---|
| **Input** | Câu / đoạn tiếng Việt |
| **Output** | Token + POS + NER + nhãn cảm xúc |

## Repo tham khảo

| Vai trò | Repo | Trạng thái |
|---|---|---|
| Chính | [`undertheseanlp/underthesea`](https://github.com/undertheseanlp/underthesea) | ✅ chạy được, v9.5.0 |
| Liên quan | [`vndee/awsome-vietnamese-nlp`](https://github.com/vndee/awsome-vietnamese-nlp) | danh sách Markdown, không có gì để chạy |

Fork đã bổ sung example: [hoanglong7802/underthesea @ `review-analysis-example`](https://github.com/hoanglong7802/underthesea/tree/review-analysis-example)

> **Lưu ý về tên repo liên quan:** file Excel ghi `vndee/awesome-vietnamese-nlp` → **404**.
> Tên thật là `awsome-vietnamese-nlp` — thiếu chữ `e`, do chính tác giả gõ sai khi tạo repo.

## Đã verify chạy được

Python 3.14, Windows. Cài bằng `pip install underthesea` (bản clone cũng là v9.5.0, trùng PyPI).
Model cho `sentiment`/`classify` tự tải về `~/.underthesea/models/` lần đầu (~10 MB).

```
tokenize : ['Chàng','trai','9X','Quảng Trị','khởi nghiệp','từ','nấm','sò','tại','Hà Nội','.']
pos_tag  : [('Chàng','Nc'),('trai','N'),('9X','N'),('Quảng Trị','Np'),('khởi nghiệp','V'),…]
normalize: 'Ðảm baỏ chất lựơng phòng thí nghịêm hoá học'
        → 'Đảm bảo chất lượng phòng thí nghiệm hóa học'
```

Tách từ và gán nhãn từ loại **chính xác** trong mọi ca đã thử. `text_normalize` cũng tốt.

## ⚠️ Nhưng NER và sentiment sai nghiêm trọng

Đây là phát hiện quan trọng nhất của bài toán này. Đo trên underthesea 9.5.0:

### Sentiment bị đảo ngược

| Input | Đúng phải là | Trả về |
|---|---|---|
| `Phòng bẩn, điều hoà không mát, nhân viên lễ tân thái độ rất kém.` | negative | **positive** |
| `Nhà hàng này phục vụ rất chậm, món ăn nguội lạnh.` | negative | **positive** |

Hai review tiêu cực không hề mơ hồ, cả hai đều bị gán `positive`. **Không phải ngẫu nhiên.**

### NER gán sai loại thực thể

| Input | Đúng phải là | Trả về |
|---|---|---|
| `Hội An` | `LOC` | **`PER`** |
| `Nha Trang` | `LOC` | **`PER`** |
| `Vietnam Airlines` | `ORG` | **`PER`** |
| `công ty Saigontourist` | `ORG` | **`LOC`** |
| `Tour` (danh từ chung) | không phải thực thể | **`PER`** |
| `9X` trong `Chàng trai 9X Quảng Trị…` | không phải thực thể | **`LOC`** |

### `classify` cũng yếu

| Input | Trả về |
|---|---|
| `Bắc Kạn: Sản xuất nông nghiệp gặp khó khăn do hạn hán` | **`Van hoa`** |

### Hệ quả thực tế

Bảng phân bố cảm xúc dựng trên các nhãn này có thể ra kết quả **gần như ngược hẳn**, và
không có gì trong output báo hiệu độ tin cậy thấp. Nếu chọn bài toán này để dự thi,
**phải fine-tune** (PhoBERT là điểm khởi đầu thường dùng cho tiếng Việt) chứ không dùng
model general có sẵn.

## Đóng góp đã thực hiện

Thêm `examples/review_analysis.py` vào fork — pipeline hoàn chỉnh cho đúng mục đích bài toán:

- Mỗi bình luận: tách từ → POS → NER → sentiment
- Tổng hợp cả lô: phân bố cảm xúc, địa điểm/tổ chức được nhắc nhiều nhất
- Nhận input từ lô mẫu có sẵn, từ file, hoặc stdin

Điểm kỹ thuật đáng chú ý: hàm `extract_entities()` **ghép lại các dòng `B-`/`I-` liền nhau
cùng loại**, nên thực thể nhiều từ như `Vịnh Hạ Long` và `công ty Saigontourist` trả về
nguyên vẹn thay vì bị tách thành nhiều mảnh. Đây là bước hầu hết người dùng phải tự viết
trước khi output IOB dùng được.

`examples/README.md` ghi rõ toàn bộ số đo sai sót ở trên — không che, vì demo trông sạch mà
nhãn bên dưới sai thì gây nhầm lẫn.

## Cài đặt

```powershell
.\scripts\setup.ps1
```

Rồi:

```bash
python examples/review_analysis.py                 # lô mẫu có sẵn
python examples/review_analysis.py reviews.txt     # mỗi dòng một bình luận
cat reviews.txt | python examples/review_analysis.py -
```

## Các bài toán khác

- [`quiz-flashcard-generator`](https://github.com/The-PiTA/quiz-flashcard-generator) — dòng 3
- [`adaptive-tutor-srs`](https://github.com/The-PiTA/adaptive-tutor-srs) — dòng 6
- [`vietnamese-legal-qa`](https://github.com/The-PiTA/vietnamese-legal-qa) — dòng 21
