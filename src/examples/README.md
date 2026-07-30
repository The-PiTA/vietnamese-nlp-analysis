# Examples

## `review_analysis.py`

An end-to-end pass over Vietnamese reviews and social-media comments:
segmentation → POS → NER → sentiment, plus a batch summary of how opinion
splits and which places and organisations are mentioned.

```bash
pip install underthesea
python examples/review_analysis.py                 # built-in sample batch
python examples/review_analysis.py reviews.txt     # one comment per line
cat reviews.txt | python examples/review_analysis.py -
```

The `sentiment` and `classify` models download to `~/.underthesea/models/` on
first use (~10 MB total).

Consecutive `B-`/`I-` rows of the same type are joined back into one span, so
multi-word entities such as `Vịnh Hạ Long` and `công ty Saigontourist` come
out whole rather than as separate hits.

### Accuracy of the bundled general models

Measured with underthesea 9.5.0 on the five sample comments in the script.
Segmentation and POS tagging were correct throughout. The general `sentiment`
and `ner` models were not:

| Input | Expected | Got |
|---|---|---|
| `Phòng bẩn, điều hoà không mát, nhân viên lễ tân thái độ rất kém.` | negative | **positive** |
| `Nhà hàng này phục vụ rất chậm, món ăn nguội lạnh.` | negative | **positive** |
| `Hội An` | `LOC` | **`PER`** |
| `Nha Trang` | `LOC` | **`PER`** |
| `công ty Saigontourist` | `ORG` | **`LOC`** |
| `Vietnam Airlines` | `ORG` | **`PER`** |
| `Tour` (a common noun) | not an entity | **`PER`** |

Two further cases from the same version, outside this script:

| Input | Expected | Got |
|---|---|---|
| `9X` in `Chàng trai 9X Quảng Trị khởi nghiệp…` | not an entity | **`LOC`** |
| `classify("Bắc Kạn: Sản xuất nông nghiệp gặp khó khăn do hạn hán")` | agriculture / weather | **`Van hoa`** |

The unambiguously negative hotel review being labelled positive is the one to
be careful about: a sentiment breakdown built on these labels can come out
close to inverted, and nothing in the output signals low confidence.

So: use this script as the wiring for the pipeline, and fine-tune before
relying on the labels. PhoBERT is the usual starting point for Vietnamese
sentiment and NER; the structure here stays the same once the model is swapped.
