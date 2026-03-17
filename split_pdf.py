"""
split_pdf.py - 将单页超长 PDF 自动分割为多页 PDF

用法:
    python split_pdf.py <输入文件> [输出文件] [--gap <间距阈值>]

示例:
    python split_pdf.py "PDF Viewer.pdf"
    python split_pdf.py "PDF Viewer.pdf" "output.pdf"
    python split_pdf.py "PDF Viewer.pdf" "output.pdf" --gap 400
"""

import argparse
import os
import sys
import fitz  # PyMuPDF


def detect_page_boundaries(page, gap_threshold=500):
    """通过图片块的 Y 坐标检测页面分割点，返回每页的起始 Y 坐标列表。"""
    blocks = page.get_text("dict")["blocks"]
    img_blocks = [b for b in blocks if b["type"] == 1]

    if not img_blocks:
        return None

    ys = sorted(b["bbox"][1] for b in img_blocks)
    page_starts = [0.0]
    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] > gap_threshold:
            page_starts.append(ys[i] - 10)

    page_starts.append(page.rect.height)
    return page_starts


def split_pdf(input_path, output_path, gap_threshold=500):
    if not os.path.exists(input_path):
        print(f"错误: 找不到文件 {input_path!r}")
        sys.exit(1)

    doc = fitz.open(input_path)
    src_page = doc[0]
    width = src_page.rect.width
    total_height = src_page.rect.height

    print(f"PDF 尺寸: {width:.0f} x {total_height:.0f}")

    page_starts = detect_page_boundaries(src_page, gap_threshold)
    if page_starts is None:
        print("未检测到图片块，无法自动分割。")
        doc.close()
        sys.exit(1)

    total_pages = len(page_starts) - 1
    print(f"检测到 {total_pages} 页")

    output_doc = fitz.open()
    written = 0

    for i in range(total_pages):
        y0, y1 = page_starts[i], page_starts[i + 1]
        if y1 - y0 < 10:
            continue
        clip = fitz.Rect(0, y0, width, y1)
        if not clip.is_valid or clip.is_empty:
            continue

        new_page = output_doc.new_page(width=width, height=y1 - y0)
        new_page.show_pdf_page(new_page.rect, doc, 0, clip=clip)
        written += 1

        if written % 10 == 0:
            print(f"  已处理 {written}/{total_pages} 页...")

    output_doc.save(output_path, garbage=4, deflate=True)
    output_doc.close()
    doc.close()

    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"\n完成！共输出 {written} 页")
    print(f"输出文件: {output_path}  ({size_mb:.1f} MB)")


def main():
    parser = argparse.ArgumentParser(description="将单页超长 PDF 分割为多页 PDF")
    parser.add_argument("input", help="输入 PDF 文件路径")
    parser.add_argument("output", nargs="?", help="输出 PDF 文件路径（默认在原文件名加 _split）")
    parser.add_argument("--gap", type=int, default=500, help="页面间距检测阈值（默认 500）")
    args = parser.parse_args()

    if args.output:
        output_path = args.output
    else:
        base, ext = os.path.splitext(args.input)
        output_path = base + "_split" + ext

    split_pdf(args.input, output_path, gap_threshold=args.gap)


if __name__ == "__main__":
    main()
