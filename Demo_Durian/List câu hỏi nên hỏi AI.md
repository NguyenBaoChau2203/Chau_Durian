### **List câu hỏi nên hỏi AI sau 2 run cùng kiểu**

### 

### **Bạn có thể dùng nguyên bộ này:**



Bạn là senior ML systems auditor và phản biện học thuật khó tính.



Hãy so sánh 2 lần chạy gần nhất cùng kiểu trong run history.



Yêu cầu:

1\. Hai run này có thật sự cùng mode không? quick-quick hay full-full?

2\. Hai run có cùng dataset signature không?

3\. Hai run có cùng git commit không?

4\. Hai run có cùng command/config chính không?

5\. Hai run có cùng selected models không?

6\. Hai run có cùng XGBoost device CPU/GPU không?

7\. Hai run có cùng split protocol/random state/test size không?

8\. Primary metric thay đổi bao nhiêu?

9\. Holdout F1-macro thay đổi bao nhiêu?

10\. Holdout accuracy thay đổi bao nhiêu?

11\. CV F1-macro và holdout F1-macro có lệch nhau bất thường không?

12\. Runtime nhanh/chậm hơn bao nhiêu giây/phút?

13\. Run sau nhanh hơn là do GPU/config hay chỉ dao động bình thường?

14\. Metric giữ nguyên có nghĩa là mô hình ổn định hay có thể do seed/split cố định?

15\. Có dấu hiệu overfitting không?

16\. Có dấu hiệu data leakage/group leakage/preprocessing leakage/SMOTE leakage không?

17\. Hai run này có đủ điều kiện so sánh trực tiếp không?

18\. Nếu không đủ, lý do không đủ là gì?

19\. Run nào đáng tin hơn để dùng làm mốc tiếp theo?

20\. Có nên chạy full/report-grade sau cặp run này không?

21\. Kết quả này nên diễn giải thế nào khi báo cáo với giảng viên?

22\. Có câu nào không nên nói quá đà từ kết quả này không?

23\. 3 nhận định quan trọng nhất từ cặp run này là gì?

24\. 3 rủi ro lớn nhất còn lại là gì?

25\. Bước tiếp theo nên làm là gì?



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_



### **Prompt ngắn gọn hơn để dùng nhanh**



Hãy so sánh 2 run gần nhất cùng mode trong run history. 

Kiểm tra chúng có cùng dataset, commit, config, model, split protocol không. 

So sánh primary metric, holdout F1, holdout accuracy, CV F1, runtime. 

Kết luận run sau tốt hơn, tệ hơn hay tương đương. 

Nhắc rõ nếu đây chỉ là quick run và chưa phải report-grade.



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_



### **Câu hỏi riêng cho quick - quick**



Hai quick run này có đủ ổn định để tin rằng pipeline chạy tái lập không?

Metric có giữ nguyên hoặc dao động nhỏ không?

Runtime thay đổi có đáng kể không?

Có nên dùng kết quả này để demo không?

Có cần chạy full để xác nhận trước khi đưa vào báo cáo không?



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_





### **Câu hỏi riêng cho full - full**



Hai full run này có đủ điều kiện report-grade chưa?

Run nào nên chọn làm kết quả chính cho báo cáo?

Có warning hoặc metadata thiếu không?

Dataset signature, split protocol, command và git commit có đủ audit trail không?

Kết quả có đủ chắc để trình bày trước giảng viên không?



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_





### **Mình khuyên sau này bạn dùng quy tắc này:**



quick - quick: dùng để kiểm tra ổn định/demo

full - full: dùng để chọn kết quả báo cáo

quick - full: chỉ tham khảo, không kết luận trực tiếp



