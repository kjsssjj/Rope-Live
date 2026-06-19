"""数据导出服务 - CSV、Excel、PDF 导出"""

import io
import csv
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    XLSX_AVAILABLE = True
except ImportError:
    XLSX_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

logger = logging.getLogger(__name__)


class ExportFormat(str, Enum):
    """导出格式"""
    CSV = "csv"
    XLSX = "xlsx"
    PDF = "pdf"


class OrderExporter:
    """订单数据导出器"""

    @staticmethod
    def _prepare_headers() -> List[str]:
        """准备导出列"""
        return [
            "订单号",
            "状态",
            "源群组",
            "目标群组",
            "创建时间",
            "更新时间",
            "描述",
        ]

    @staticmethod
    def _prepare_rows(orders: List[Any]) -> List[List[str]]:
        """准备导出行"""
        rows = []
        for order in orders:
            rows.append([
                order.order_id,
                order.latest_status,
                str(order.source_group),
                str(order.target_group),
                order.created_at.strftime("%Y-%m-%d %H:%M:%S") if order.created_at else "",
                order.updated_at.strftime("%Y-%m-%d %H:%M:%S") if order.updated_at else "",
                order.description or "",
            ])
        return rows

    @staticmethod
    async def export_to_csv(orders: List[Any]) -> bytes:
        """导出为 CSV"""
        output = io.StringIO()
        writer = csv.writer(output)

        # 写入表头
        headers = OrderExporter._prepare_headers()
        writer.writerow(headers)

        # 写入数据行
        rows = OrderExporter._prepare_rows(orders)
        writer.writerows(rows)

        return output.getvalue().encode('utf-8-sig')  # BOM for Excel

    @staticmethod
    async def export_to_xlsx(orders: List[Any]) -> bytes:
        """导出为 XLSX"""
        if not XLSX_AVAILABLE:
            raise ImportError("openpyxl not installed. Install with: pip install openpyxl")

        wb = Workbook()
        ws = wb.active
        ws.title = "订单数据"

        # 设置列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 18
        ws.column_dimensions['F'].width = 18
        ws.column_dimensions['G'].width = 25

        # 写入表头
        headers = OrderExporter._prepare_headers()
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")

        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # 写入数据
        rows = OrderExporter._prepare_rows(orders)
        for row_idx, row_data in enumerate(rows, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.value = value
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

        # 保存到字节流
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        return output.getvalue()

    @staticmethod
    async def export_to_pdf(orders: List[Any], title: str = "订单数据报表") -> bytes:
        """导出为 PDF"""
        if not PDF_AVAILABLE:
            raise ImportError("reportlab not installed. Install with: pip install reportlab")

        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=A4, title=title)
        story = []

        # 添加标题
        styles = getSampleStyleSheet()
        title_style = styles['Heading1']
        title_paragraph = Paragraph(f"<b>{title}</b>", title_style)
        story.append(title_paragraph)

        # 添加导出时间
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        story.append(Paragraph(f"导出时间: {timestamp}", styles['Normal']))
        story.append(Spacer(1, 12))

        # 准备表格数据
        headers = OrderExporter._prepare_headers()
        rows = OrderExporter._prepare_rows(orders)
        table_data = [headers] + rows

        # 创建表格
        table = Table(table_data, colWidths=[70, 60, 70, 70, 100, 100, 120])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F0F0')]),
        ]))

        story.append(table)

        # 生成 PDF
        doc.build(story)
        output.seek(0)
        return output.getvalue()


class ReportGenerator:
    """报表生成器"""

    @staticmethod
    async def generate_summary_report(
        orders: List[Any],
        format_type: ExportFormat = ExportFormat.XLSX,
    ) -> bytes:
        """生成汇总报表"""
        if format_type == ExportFormat.CSV:
            return await OrderExporter.export_to_csv(orders)
        elif format_type == ExportFormat.XLSX:
            return await OrderExporter.export_to_xlsx(orders)
        elif format_type == ExportFormat.PDF:
            return await OrderExporter.export_to_pdf(orders, title="订单汇总报表")
        else:
            raise ValueError(f"不支持的导出格式: {format_type}")

    @staticmethod
    async def generate_analytics_report(
        stats: Dict[str, Any],
        format_type: ExportFormat = ExportFormat.XLSX,
    ) -> bytes:
        """生成分析报表"""
        if format_type == ExportFormat.CSV:
            output = io.StringIO()
            writer = csv.writer(output)

            writer.writerow(["指标", "数值"])
            for key, value in stats.items():
                writer.writerow([key, value])

            return output.getvalue().encode('utf-8-sig')

        elif format_type == ExportFormat.XLSX:
            wb = Workbook()
            ws = wb.active
            ws.title = "分析数据"

            # 写入统计数据
            ws['A1'] = "指标"
            ws['B1'] = "数值"

            for row_idx, (key, value) in enumerate(stats.items(), 2):
                ws[f'A{row_idx}'] = key
                ws[f'B{row_idx}'] = value

            output = io.BytesIO()
            wb.save(output)
            output.seek(0)
            return output.getvalue()

        else:
            raise ValueError(f"不支持的导出格式: {format_type}")


class ExportTask:
    """导出任务跟踪"""

    def __init__(self, task_id: str, task_type: str, status: str = "pending"):
        self.task_id = task_id
        self.task_type = task_type
        self.status = status  # pending, processing, completed, failed
        self.progress = 0
        self.created_at = datetime.now()
        self.completed_at: Optional[datetime] = None
        self.file_path: Optional[str] = None
        self.error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "status": self.status,
            "progress": self.progress,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "file_path": self.file_path,
            "error_message": self.error_message,
        }


class ExportTaskManager:
    """导出任务管理器"""

    def __init__(self):
        self.tasks: Dict[str, ExportTask] = {}
        self.max_tasks = 100

    def create_task(self, task_type: str) -> str:
        """创建导出任务"""
        import uuid
        task_id = str(uuid.uuid4())
        task = ExportTask(task_id, task_type)
        self.tasks[task_id] = task

        # 清理旧任务
        if len(self.tasks) > self.max_tasks:
            oldest_task_id = min(
                self.tasks.keys(),
                key=lambda k: self.tasks[k].created_at
            )
            del self.tasks[oldest_task_id]

        return task_id

    def update_task(self, task_id: str, **kwargs):
        """更新任务状态"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)

    def get_task(self, task_id: str) -> Optional[ExportTask]:
        """获取任务"""
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> List[ExportTask]:
        """获取所有任务"""
        return list(self.tasks.values())


# 全局导出任务管理器
_export_task_manager = ExportTaskManager()


def get_export_task_manager() -> ExportTaskManager:
    """获取导出任务管理器"""
    return _export_task_manager
