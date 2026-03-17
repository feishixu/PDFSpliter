# PDF 分页工具

将单页超长 PDF（所有书页垂直拼接在一张页面中）自动分割为每页独立的标准 PDF。

## 原理

部分网页 PDF 查看器导出的文件只有 1 页，但内容是将所有书页垂直拼接在一起的超长页面。本工具通过检测页面内图片块之间的 Y 轴间距，自动识别分割点，将其切割为多页正常 PDF。

## 安装

**前置要求：** Python 3.8+

安装依赖库：

```bash
pip install pymupdf
```

## 使用方法

**基本用法**（输出文件自动命名为 `原文件名_split.pdf`）：

```bash
python split_pdf.py "PDF Viewer.pdf"
```

**指定输出文件：**

```bash
python split_pdf.py "PDF Viewer.pdf" "output.pdf"
```

**调整分割灵敏度**（默认间距阈值为 500，值越小越敏感）：

```bash
python split_pdf.py "PDF Viewer.pdf" "output.pdf" --gap 400
```

## 参数说明

| 参数 | 说明 |
|------|------|
| `input` | 输入 PDF 文件路径（必填） |
| `output` | 输出 PDF 文件路径（可选） |
| `--gap` | 页面间距检测阈值，单位为 PDF 点，默认 `500` |

## 注意事项

- 仅适用于**第一页为超长页面**的 PDF
- 分割依赖页面内的图片块位置，若页面无图片则无法自动检测
- 若分割结果不准确，可尝试调整 `--gap` 参数
