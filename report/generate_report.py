"""
generate_report.py  —  File chạy chính, gọi tất cả các chapter
Chạy: python generate_report.py
Output: ..\BaoCao_CSDL_TiengDongCo.docx
"""
import sys
import os
sys.stdout.reconfigure(encoding='utf-8')

# Thêm thư mục report vào path để import được
sys.path.insert(0, os.path.dirname(__file__))

from docx import Document
from docx.shared import Cm

from report_helpers   import *
from cover_toc        import write_cover
from chapter1         import write_chapter1
from chapter2         import write_chapter2
from chapter3         import write_chapter3
from chapter4         import write_chapter4
from chapter5         import write_chapter5
from chapter6         import write_chapter6
from chapter7         import write_chapter7
from chapter8         import write_chapter8

# ── Khởi tạo document ────────────────────────────────────────────────────────
doc = Document()

# Cài đặt trang A4, lề chuẩn báo cáo
section = doc.sections[0]
section.page_width    = Cm(21)
section.page_height   = Cm(29.7)
section.left_margin   = Cm(3)
section.right_margin  = Cm(2)
section.top_margin    = Cm(2.5)
section.bottom_margin = Cm(2.5)

# ── Ghi từng phần ────────────────────────────────────────────────────────────
print("[ 0/9] Đang tạo trang bìa + mục lục...")
write_cover(doc)

print("[ 1/8] Chương 1: Giới thiệu đề tài...")
write_chapter1(doc)

print("[ 2/8] Chương 2: Xây dựng bộ dữ liệu...")
write_chapter2(doc)

print("[ 3/8] Chương 3: Bộ thuộc tính đặc trưng...")
write_chapter3(doc)

print("[ 4/8] Chương 4: Thiết kế hệ CSDL...")
write_chapter4(doc)

print("[ 5/8] Chương 5: Hệ thống tìm kiếm...")
write_chapter5(doc)

print("[ 6/8] Chương 6: Xây dựng hệ thống...")
write_chapter6(doc)

print("[ 7/8] Chương 7: Đánh giá kết quả...")
write_chapter7(doc)

print("[ 8/8] Chương 8: Kết luận + Tài liệu tham khảo...")
write_chapter8(doc)

# ── Lưu file ─────────────────────────────────────────────────────────────────
out_path = os.path.join(os.path.dirname(__file__), "..",
                        "BaoCao_CSDL_TiengDongCo.docx")
out_path = os.path.abspath(out_path)
doc.save(out_path)
print(f"\n✓ Đã tạo: {out_path}")
