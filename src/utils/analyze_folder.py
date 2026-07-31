import pandas as pd
from collections import defaultdict
from pathlib import Path

def analyze_directory(directory_path):
    print("\n" + "="*60)
    print(f"🔍 BÁO CÁO PHÂN TÍCH THƯ MỤC: {directory_path}")
    print("="*60)
    
    # Sử dụng pathlib để quản lý đường dẫn linh hoạt trên mọi hệ điều hành
    path = Path(directory_path)
    if not path.is_dir():
        print(f"❌ Lỗi: Đường dẫn '{directory_path}' không tồn tại hoặc không phải là thư mục.")
        return

    ext_counts = defaultdict(int)
    total_files = 0
    first_tabular_file = None

    # Các định dạng dữ liệu bảng thông dụng
    tabular_extensions = ['.csv']

    # path.rglob('*') quét toàn bộ files và thư mục con đệ quy (recursive scan)
    for file_path in path.rglob('*'):
        if file_path.is_file():
            total_files += 1
            ext = file_path.suffix.lower()
            if not ext:
                ext = "[Không có đuôi]"
            
            ext_counts[ext] += 1
            
            # Ghi nhận file dữ liệu bảng (.csv) đầu tiên nó bắt gặp
            if first_tabular_file is None and ext in tabular_extensions:
                first_tabular_file = file_path

    # --- 1. IN TÓM TẮT CẤU TRÚC THƯ MỤC ---
    print(f"📂 Tổng số file: {total_files}")
    print("\n📊 Phân loại theo định dạng (Extension/Đuôi file):")
    
    # Sắp xếp các đuôi file theo số lượng (giảm dần) để dễ nhìn
    for ext, count in sorted(ext_counts.items(), key=lambda item: item[1], reverse=True):
        print(f"   ➤ {ext:<15} : {count} file")
        
    print("-" * 60)

    # --- 2. XỬ LÝ FILE TABULAR ĐẦU TIÊN (NẾU CÓ) ---
    if first_tabular_file:
        print(f"📄 Đọc mẫu file bảng đầu tiên: {first_tabular_file.name}")
        try:
            # Đọc dữ liệu bằng Pandas
            df = pd.read_csv(first_tabular_file)
            
            print(f"   • Kích thước (Shape) : {df.shape[0]} dòng, {df.shape[1]} cột")
            print("\n   • Chú thích dữ liệu chuẩn - 5 dòng đầu tiên (df.head()):")
            print("-" * 60)
            print(df.head())
            print("-" * 60)
            
        except Exception as e:
            print(f"⚠️ Lỗi khi đọc file '{first_tabular_file.name}': {e}")
    else:
        print("ℹ️ Không tìm thấy file dữ liệu bảng (ví dụ: .csv) nào trong thư mục.")
        
    print("="*60 + "\n")


if __name__ == "__main__":
    # Yêu cầu người dùng nhập vào thư mục cần quét
    folder_path = input("Vui lòng nhập đường dẫn thư mục cần phân tích (VD: D:\\Data): ").strip()
    
    if folder_path:
        # Xóa bỏ các ký tự nháy kép nếu người dùng copy/paste đường dẫn từ Windows Explorer 
        folder_path = folder_path.strip('"\'')
        analyze_directory(folder_path)
    else:
        print("❌ Bạn chưa nhập đường dẫn nào!")
