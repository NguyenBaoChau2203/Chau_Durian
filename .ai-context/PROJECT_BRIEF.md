# DurianSoundAI — Project brief

Đọc `AGENTS.md` trước; file đó là nguồn chuẩn cho claim scope và quy tắc review.

## Mục tiêu

Phân loại ba trạng thái chín của sầu riêng từ tín hiệu âm thanh gõ vỏ:

- `0`: Xanh / unripe
- `1`: Chín / ripe
- `2`: Vừa chín / mid-ripe

## Pipeline hiện tại

`11 raw CSV -> 545 source signals -> 96 non-overlapping windows/signal -> DWT db2 level 3 -> 69 features -> grouped classical-ML pipelines`

Pipeline chính:

- Feature extraction: `src/features/extract_features_v3_all_columns.py`
- Training: `src/models/train_model_advanced.py`
- Inference demo: `src/inference/predict_live_advanced.py`
- Features: `data/Processed/durian_features_v3_all_columns.csv`
- Promoted model metadata: `models/training_metadata.json`

## Phạm vi bằng chứng

- `group_id` hiện là `source_file + source_column`; chưa có `fruit_id`, device, session, operator hoặc location được kiểm chứng.
- Group-aware split chỉ hỗ trợ kết luận trên unseen signal groups theo định nghĩa hiện tại.
- Scaler và SMOTE của advanced trainer nằm trong fold-local pipeline.
- XGBoost + SMOTE là mô hình tốt nhất trong các pipeline đã so sánh theo protocol hiện tại.
- Holdout đã được xem qua nhiều seed/run và không còn là holdout cuối hoàn toàn độc lập.
- Metric báo cáo hiện là window-level; demo majority-vote ở signal level chưa có metric tương ứng.

Không diễn giải demo ngẫu nhiên trên raw data của repository như independent validation và không claim fruit/field/device/session generalization hoặc zero leakage.

## Tài liệu tiếp theo

- `.ai-context/EXPERIMENT_RULES.md`
- `.ai-context/CONVENTIONS.md`
- `.ai-context/CURRENT_STATUS.md`
- `docs/data-collection-protocol.md`
- `docs/experiment-protocol.md`
- `experiments/run_history/index.csv`
