# 报告生成器 (Report Generator)

一个Python命令行工具，用于从CSV/JSON数据生成美观的HTML和Markdown报告。

## 功能特性

- 📊 **数据可视化**: 自动生成统计图表和分布分析
- 🎨 **精美HTML报告**: 深色主题，响应式设计
- 📝 **Markdown导出**: 便于文档集成和版本控制
- 📈 **智能分析**: 自动识别数值列和分类列，生成相应统计
- 🔍 **数据摘要**: 快速查看数据概况

## 安装

```bash
# 克隆仓库
git clone https://github.com/Vera-l7/project-44-report-generator.git
cd project-44-report-generator

# 确保Python 3.7+ 已安装
python --version
```

## 使用方法

### 生成HTML报告

```bash
python report_generator.py html data.csv
python report_generator.py html data.json -t "销售数据分析" -o report.html
```

### 生成Markdown报告

```bash
python report_generator.py markdown data.csv
python report_generator.py markdown data.json -t "用户统计报告" -o report.md
```

### 显示数据摘要

```bash
python report_generator.py summary data.csv
python report_generator.py summary data.json
```

## 示例数据

创建一个示例CSV文件进行测试：

```csv
姓名,年龄,城市,部门,薪资
张三,28,北京,技术部,15000
李四,32,上海,销售部,12000
王五,25,北京,技术部,13000
赵六,30,深圳,市场部,11000
孙七,35,上海,技术部,18000
周八,29,北京,销售部,14000
```

## 报告内容

生成的报告包含：

1. **数据概览**: 总记录数、列数、关键指标
2. **数据预览**: 前10条记录的表格展示
3. **列统计信息**: 每列的详细统计（非空值、唯一值、数值范围等）
4. **分布图表**: 分类列的频率分布可视化

## 技术栈

- Python 3.7+
- 标准库：csv, json, argparse, pathlib, datetime

## 许可证

MIT License
