## Context

Dự án hiện dùng một dataset feature-based khá lớn (`durian_features_v3_all_columns.csv`) với 52,320 samples, 69 features và 545 groups. Pipeline train hiện tại đã có group-aware CV (`StratifiedGroupKFold`) và holdout group-aware (`GroupShuffleSplit`/custom group split), dùng SMOTE trong pipeline, so sánh RF và XGBoost, và ghi run history dưới dạng file. Đây là nền tảng tốt, nhưng chưa đủ để mặc định là report-grade nếu không có quy tắc kiểm soát leakage, metadata đầy đủ và chính sách giải thích rõ cho buổi báo cáo.

Các điểm cần đặc biệt coi là rủi ro học thuật:

- **Group leakage**: nếu một group đại diện cho cùng nguồn/phiên/đối tượng, việc để window từ cùng group xuất hiện ở train và test là không chấp nhận được.
- **Feature leakage**: các cột metadata như `group_id`, `source_file`, `source_column`, `clip_count`, `clip_ratio` hoặc bất kỳ cột nào xuất phát từ nhãn/nguồn thu không được đi vào `X`.
- **SMOTE leakage**: SMOTE phải chỉ xảy ra bên trong training fold, không được oversample trước khi split hay trên toàn train partition nếu CV chưa được tách đúng.
- **Preprocessing leakage**: scaling/imputation/selection phải nằm trong pipeline, không được fit trên toàn bộ data trước khi CV.
- **Evaluation mismatch**: CV score và holdout score hiện khá khớp, nhưng quick run chưa thể tự động xem là kết luận cuối cùng nếu chưa khóa protocol và kiểm tra độ ổn định qua nhiều seed hoặc nhiều split hợp lệ.

## Goals / Non-Goals

**Goals:**

- Định nghĩa một chuẩn report-grade đủ rõ để biết run nào có thể đưa vào báo cáo.
- Giảm rủi ro bị bắt bẻ về leakage, split fairness, và reproducibility.
- Làm cho run history đủ để audit lại một run từ command cho tới artifact.
- Làm cho local demo nói được đúng câu chuyện: pipeline là gì, kết quả nào đáng tin, và kết quả nào chỉ là quick check.
- Giữ thay đổi nhỏ, không phá pipeline hiện có, ưu tiên những việc có thể hoàn thành nhanh trước buổi báo cáo.

**Non-Goals:**

- Không thiết kế lại toàn bộ feature extraction hoặc thay đổi dataset representation.
- Không mở rộng sang deep learning end-to-end trên raw waveform.
- Không thay toàn bộ run history sang database trong giai đoạn này.
- Không tối ưu hyperparameter sâu hay chạy benchmark lớn nhiều seed nếu chưa cần cho báo cáo.
- Không thay đổi mục tiêu demo local thành production web app.

## Decisions

### 1) Xếp hạng run theo mức độ tin cậy: smoke / quick / full / report-grade

**Decision:** Mọi run phải mang nhãn mức độ tin cậy rõ ràng. `smoke` chỉ phục vụ kiểm tra plumbing. `quick` phục vụ sanity/repro check. `full` là run có thể dùng làm ứng viên báo cáo nếu đáp ứng đầy đủ metadata và policy. `report-grade` là trạng thái cao nhất, chỉ gán khi dataset checksum, command, seed, commit, split protocol, artifact set, và evaluation outputs đều đầy đủ.

**Rationale:** Hiện tại quick run đang rất ổn định, nhưng nếu không tách rõ, người xem dễ hiểu nhầm mọi kết quả đều tương đương. Điều này đặc biệt nguy hiểm trong báo cáo học thuật.

**Alternatives considered:**
- Chỉ dùng một cờ `report_grade` boolean. → Quá ít thông tin để debug và giải thích.
- Dùng nhiều trạng thái phức tạp hơn. → Không cần thiết trước báo cáo, tăng chi phí vận hành.

### 2) Report-grade phải dựa trên audit trail, không chỉ dựa trên metric

**Decision:** Một run chỉ được xem là report-grade nếu metric tốt *và* metadata đầy đủ: commit, command, environment, seed, dataset signature/checksum, split counts, group counts, model list, artifact paths, warnings rỗng hoặc giải thích được.

**Rationale:** Metric tốt nhưng không tái lập thì không đủ chuẩn học thuật. Buổi phản biện thường hỏi “nếu chạy lại có ra vậy không?” hơn là chỉ hỏi “accuracy bao nhiêu?”.

**Alternatives considered:**
- Chỉ dựa vào holdout F1 cao nhất. → Dễ chọn nhầm run may mắn.
- Dựa vào mean CV F1 בלבד. → Thiếu kiểm chứng cuối cùng trên holdout.

### 3) Giữ group-aware evaluation là chuẩn mặc định, và coi group leakage là lỗi nghiêm trọng

**Decision:** `StratifiedGroupKFold` cho CV và holdout split theo group là chuẩn bắt buộc. Nếu không thể duy trì group integrity, run đó không report-grade.

**Rationale:** Dataset audio/window gần như chắc chắn có tương quan nội group. Nếu không group-aware, metric sẽ bị thổi phồng.

**Alternatives considered:**
- KFold/StratifiedKFold thường. → Không chấp nhận cho báo cáo.
- Leave-one-group-out. → Quá nặng cho thời gian hiện tại.

### 4) SMOTE chỉ được chấp nhận nếu nằm trong pipeline và chỉ trên training fold

**Decision:** Dùng SMOTE bên trong `ImbPipeline` là hợp lý, nhưng cần ghi rõ trong metadata và giải thích rằng oversampling chỉ trên fold train.

**Rationale:** Đây là điểm dễ bị phản biện nhất vì SMOTE có thể vô tình tạo leakage nếu đặt sai vị trí. Cần chứng minh nó nằm trong pipeline, không áp dụng trước split.

**Alternatives considered:**
- Bỏ SMOTE để tránh tranh cãi. → Có thể làm giảm F1 và không cần thiết nếu pipeline đúng.
- Dùng class_weight בלבד. → Đơn giản hơn nhưng chưa chắc tối ưu cho dataset hiện tại.

### 5) Local demo nên là viewer + runner + explainer, không phải notebook thay thế

**Decision:** Web local phải làm ba việc: chạy demo/training, hiển thị trạng thái và log thân thiện, và giải thích artifact/quy trình theo ngôn ngữ dễ hiểu. Nó không cần trở thành dashboard analytics đầy đủ.

**Rationale:** Mục tiêu là phục vụ buổi báo cáo: thầy cần thấy pipeline có tổ chức và kết quả có thể truy vết. Quá nhiều tính năng dashboard sẽ không tăng nhiều giá trị so với rủi ro làm app khó bảo trì.

**Alternatives considered:**
- Xây dashboard đầy đủ chạy lịch sử nhiều run, filter, chart, export. → Có ích nhưng không bắt buộc cho deadline hiện tại.
- Chỉ dùng terminal. → Không phù hợp cho demo trước giảng viên.

### 6) Comparison/report export chỉ cần đủ để trích số liệu và viết báo cáo

**Decision:** Export phải ưu tiên CSV/JSON/Markdown tóm tắt, có thể so sánh 2 run hoặc 2 nhóm run. Không cần hệ thống report builder lớn.

**Rationale:** Báo cáo học thuật cần trích số liệu, bảng metric, confusion matrix, và mô tả ngắn gọn. Một export nhỏ nhưng nhất quán hữu ích hơn nhiều so với UI phức tạp.

## Risks / Trade-offs

- **[Risk]** Chọn nhầm run quick làm số liệu báo cáo → **Mitigation:** Chỉ gắn `report-grade` cho full run có metadata và protocol đầy đủ; UI phải cảnh báo quick run không phải report-grade.
- **[Risk]** Metric hiện tại có thể ổn định nhưng vẫn “đẹp giả” do leakage ẩn → **Mitigation:** Audit feature whitelist, group split integrity, and SMOTE placement; xem lại cột metadata khi build `X`.
- **[Risk]** So sánh RF vs XGBoost chưa hoàn toàn công bằng nếu pipeline/hyperparams khác nhau về cost hoặc sensitivity → **Mitigation:** Ghi rõ cùng split, cùng feature set, cùng protocol; nếu thời gian cho phép thì so sánh thêm baseline đơn giản.
- **[Risk]** Tăng thêm metadata/logging có thể làm pipeline phức tạp hơn → **Mitigation:** Chỉ lưu thông tin bắt buộc cho audit, tránh over-engineering.
- **[Risk]** Web local có thể trở thành nơi “trình diễn quá mức” và gây cảm giác production-ready → **Mitigation:** Hiển thị rõ đây là demo local nội bộ, có giới hạn, và không thay thế pipeline nghiên cứu.
- **[Risk]** Nếu thêm compare/export quá tham vọng, có thể phá deadline → **Mitigation:** Ưu tiên compare 2 runs và export summary tối thiểu trước; dashboard nâng cao để P2.

## Migration Plan

1. Chốt policy report-grade và các metadata bắt buộc trong run history.
2. Cập nhật summary/demo để phản ánh rõ quick vs full vs report-grade.
3. Thêm kiểm tra/diễn giải leakage risks trong tài liệu và UI demo.
4. Nếu cần, backfill các run lịch sử tối thiểu để có index thống nhất.
5. Chỉ sau đó mới cân nhắc mở rộng compare/export/dashboards chi tiết hơn.

Rollback strategy: nếu các thay đổi metadata/demo gây nhiễu trước báo cáo, có thể giữ nguyên core training pipeline, chỉ tắt các kiểm tra hoặc phần hiển thị mới mà không ảnh hưởng model/artifact hiện có.

## Open Questions

- Có cần định nghĩa report-grade dựa trên một hay nhiều run seed khác nhau trước buổi báo cáo không?
- Có cần lưu commit hash đầy đủ, package versions, hardware/GPU info, và dataset checksum ở mọi run hay chỉ full/report-grade?
- Web local có nên cho phép compare trực tiếp 2 run gần nhất hay chỉ cần một bảng lịch sử đơn giản?
- Có cần policy rõ cho việc dùng `models/best_durian_model_advanced.pkl` được ghi đè bởi run mới hay nên lưu versioned model artifact theo run?
