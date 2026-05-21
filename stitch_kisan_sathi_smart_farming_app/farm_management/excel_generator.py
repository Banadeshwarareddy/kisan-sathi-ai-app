from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from io import BytesIO
from datetime import datetime

# Color constants
GREEN_FILL = PatternFill('solid', fgColor='22c55e')
BLUE_FILL = PatternFill('solid', fgColor='3b82f6')
ORANGE_FILL = PatternFill('solid', fgColor='f97316')
DARK_FILL = PatternFill('solid', fgColor='1b4332')
GRAY_FILL = PatternFill('solid', fgColor='f3f4f6')
WHITE_FILL = PatternFill('solid', fgColor='ffffff')
LIGHT_GREEN = PatternFill('solid', fgColor='dcfce7')
LIGHT_BLUE = PatternFill('solid', fgColor='dbeafe')

WHITE_FONT = Font(name='Calibri', color='FFFFFF', bold=True)
DARK_FONT = Font(name='Calibri', color='1a1a1a')
BOLD_FONT = Font(name='Calibri', bold=True)
GREEN_FONT = Font(name='Calibri', color='16a34a', bold=True)
RED_FONT = Font(name='Calibri', color='dc2626', bold=True)

THIN_BORDER = Border(
    left=Side(style='thin', color='e5e7eb'),
    right=Side(style='thin', color='e5e7eb'),
    top=Side(style='thin', color='e5e7eb'),
    bottom=Side(style='thin', color='e5e7eb'),
)

CENTER = Alignment(horizontal='center', vertical='center')
LEFT = Alignment(horizontal='left', vertical='center')
RIGHT = Alignment(horizontal='right', vertical='center')


def auto_fit_columns(ws, min_width=10, max_width=40):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, min_width), max_width)


def generate_expense_excel(expenses, farmer) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = 'Expenses'

    farmer_name = farmer.get_full_name() or farmer.username
    total = sum(e.amount for e in expenses)

    # Title
    ws.merge_cells('A1:E1')
    ws['A1'] = '🌾 KISAN SATHI - EXPENSE REPORT'
    ws['A1'].fill = DARK_FILL
    ws['A1'].font = Font(name='Calibri', color='FFFFFF', bold=True, size=14)
    ws['A1'].alignment = CENTER
    ws.row_dimensions[1].height = 35

    ws.merge_cells('A2:E2')
    ws['A2'] = f'Farmer: {farmer_name} | Generated: {datetime.now().strftime("%d %b %Y %I:%M %p")}'
    ws['A2'].fill = PatternFill('solid', fgColor='2d6a4f')
    ws['A2'].font = Font(name='Calibri', color='FFFFFF', size=9)
    ws['A2'].alignment = CENTER
    ws.row_dimensions[2].height = 18

    # Summary cards row
    ws['A4'] = 'Total Expenses'
    ws['B4'] = f'₹{total:,.2f}'
    ws['C4'] = 'Total Records'
    ws['D4'] = expenses.count()
    ws['E4'] = f'Report: {datetime.now().strftime("%d %b %Y")}'

    for col in range(1, 6):
        cell = ws.cell(row=4, column=col)
        cell.fill = LIGHT_BLUE if col in [1,2] else LIGHT_GREEN
        cell.font = BOLD_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER
    ws.row_dimensions[4].height = 22

    # Column headers
    headers = ['#', 'Category', 'Amount (₹)', 'Date', 'Notes']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=6, column=col, value=header)
        cell.fill = BLUE_FILL
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER
    ws.row_dimensions[6].height = 20

    # Data rows
    for row_num, expense in enumerate(expenses, 7):
        row_data = [
            row_num - 6,
            expense.get_category_display(),
            float(expense.amount),
            expense.date.strftime('%d %b %Y'),
            expense.notes,
        ]
        fill = WHITE_FILL if row_num % 2 == 0 else GRAY_FILL
        for col, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_num, column=col, value=value)
            cell.fill = fill
            cell.font = DARK_FONT
            cell.border = THIN_BORDER
            cell.alignment = RIGHT if col == 3 else (CENTER if col in [1, 4] else LEFT)
            if col == 3:
                cell.number_format = '₹#,##0.00'

    # Total row
    total_row = expenses.count() + 7
    total_data = ['', 'TOTAL', float(total), '', '']
    for col, value in enumerate(total_data, 1):
        cell = ws.cell(row=total_row, column=col, value=value)
        cell.fill = LIGHT_BLUE
        cell.font = Font(name='Calibri', bold=True, color='1d4ed8', size=11)
        cell.border = THIN_BORDER
        cell.alignment = RIGHT if col == 3 else CENTER
        if col == 3:
            cell.number_format = '₹#,##0.00'

    auto_fit_columns(ws)
    ws.column_dimensions['E'].width = 40
    ws.freeze_panes = 'A7'

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def generate_income_excel(incomes, farmer) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = 'Income'

    farmer_name = farmer.get_full_name() or farmer.username
    total = sum(i.total_amount or 0 for i in incomes)

    # Title
    ws.merge_cells('A1:H1')
    ws['A1'] = '🌾 KISAN SATHI - INCOME REPORT'
    ws['A1'].fill = DARK_FILL
    ws['A1'].font = Font(name='Calibri', color='FFFFFF', bold=True, size=14)
    ws['A1'].alignment = CENTER
    ws.row_dimensions[1].height = 35

    ws.merge_cells('A2:H2')
    ws['A2'] = f'Farmer: {farmer_name} | Generated: {datetime.now().strftime("%d %b %Y %I:%M %p")}'
    ws['A2'].fill = PatternFill('solid', fgColor='2d6a4f')
    ws['A2'].font = Font(name='Calibri', color='FFFFFF', size=9)
    ws['A2'].alignment = CENTER

    # Summary
    ws['A4'] = 'Total Income'
    ws['B4'] = f'₹{total:,.2f}'
    ws['C4'] = 'Records'
    ws['D4'] = incomes.count()
    ws['E4'] = 'Received'
    ws['F4'] = sum(1 for i in incomes if i.payment_status=='received')
    ws['G4'] = 'Pending'
    ws['H4'] = sum(1 for i in incomes if i.payment_status=='pending')

    for col in range(1, 9):
        cell = ws.cell(row=4, column=col)
        cell.fill = LIGHT_GREEN if col in [1,2] else LIGHT_BLUE
        cell.font = BOLD_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    # Headers
    headers = ['#', 'Crop', 'Quantity', 'Unit', 'Rate/Unit (₹)', 'Total (₹)', 'Buyer', 'Date', 'Status']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=6, column=col, value=header)
        cell.fill = GREEN_FILL
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    # Data
    for row_num, inc in enumerate(incomes, 7):
        row_data = [
            row_num - 6,
            inc.crop,
            float(inc.quantity) if inc.quantity else '-',
            inc.get_unit_display(),
            float(inc.rate_per_unit) if inc.rate_per_unit else '-',
            float(inc.total_amount) if inc.total_amount else 0,
            inc.buyer_name or '-',
            inc.sale_date.strftime('%d %b %Y'),
            inc.payment_status.title(),
        ]
        fill = WHITE_FILL if row_num % 2 == 0 else GRAY_FILL
        for col, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_num, column=col, value=value)
            cell.fill = fill
            cell.font = DARK_FONT
            cell.border = THIN_BORDER
            cell.alignment = RIGHT if col in [5,6] else CENTER
            if col in [5,6] and isinstance(value, float):
                cell.number_format = '₹#,##0.00'

        # Color payment status
        status_cell = ws.cell(row=row_num, column=9)
        if inc.payment_status == 'received':
            status_cell.font = GREEN_FONT
        elif inc.payment_status == 'pending':
            status_cell.font = RED_FONT

    # Total row
    total_row = incomes.count() + 7
    for col in range(1, 10):
        cell = ws.cell(row=total_row, column=col)
        cell.fill = LIGHT_GREEN
        cell.font = Font(name='Calibri', bold=True, color='16a34a', size=11)
        cell.border = THIN_BORDER
        cell.alignment = CENTER

    ws.cell(row=total_row, column=2, value='TOTAL')
    ws.cell(row=total_row, column=6, value=float(total)).number_format = '₹#,##0.00'

    auto_fit_columns(ws)
    ws.freeze_panes = 'A7'

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def generate_full_report_excel(farmer) -> BytesIO:
    """Multi-sheet full farm report"""
    from .models import Expense, Income, CropPlan, Livestock, Loan

    wb = Workbook()

    # ── Sheet 1: Summary ──
    ws_sum = wb.active
    ws_sum.title = 'Summary'

    expenses = Expense.objects.filter(farmer=farmer, is_deleted=False)
    incomes = Income.objects.filter(farmer=farmer, is_deleted=False)
    crops = CropPlan.objects.filter(farmer=farmer)
    livestock = Livestock.objects.filter(farmer=farmer, is_active=True)
    loans = Loan.objects.filter(farmer=farmer, status='active')

    total_exp = sum(e.amount for e in expenses)
    total_inc = sum(i.total_amount or 0 for i in incomes)
    net = total_inc - total_exp

    farmer_name = farmer.get_full_name() or farmer.username

    ws_sum.merge_cells('A1:D1')
    ws_sum['A1'] = '🌾 KISAN SATHI - COMPLETE FARM REPORT'
    ws_sum['A1'].fill = DARK_FILL
    ws_sum['A1'].font = Font(name='Calibri', color='FFFFFF', bold=True, size=14)
    ws_sum['A1'].alignment = CENTER
    ws_sum.row_dimensions[1].height = 35

    ws_sum.merge_cells('A2:D2')
    ws_sum['A2'] = f'Farmer: {farmer_name} | Generated: {datetime.now().strftime("%d %b %Y %I:%M %p")}'
    ws_sum['A2'].fill = PatternFill('solid', fgColor='2d6a4f')
    ws_sum['A2'].font = Font(name='Calibri', color='FFFFFF', size=9)
    ws_sum['A2'].alignment = CENTER

    # Summary table
    summary_data = [
        ['Metric', 'Value', 'Status', 'Details'],
        ['Total Income', f'₹{total_inc:,.2f}', '✅ Good', f'{incomes.count()} records'],
        ['Total Expenses', f'₹{total_exp:,.2f}', '📊 Tracked', f'{expenses.count()} records'],
        ['Net Profit/Loss', f'₹{net:,.2f}', '✅ Profit' if net >= 0 else '❌ Loss', ''],
        ['Active Crop Plans', str(crops.count()), '🌾 Active', ''],
        ['Livestock Count', str(livestock.count()), '🐄 Active', ''],
        ['Active Loans', str(loans.count()), '🏦 Active', f'₹{sum(l.loan_amount for l in loans):,.2f}'],
    ]

    for row_num, row_data in enumerate(summary_data, 4):
        for col, value in enumerate(row_data, 1):
            cell = ws_sum.cell(row=row_num, column=col, value=value)
            if row_num == 4:
                cell.fill = DARK_FILL
                cell.font = WHITE_FONT
            else:
                cell.fill = LIGHT_GREEN if row_num % 2 == 0 else WHITE_FILL
                cell.font = BOLD_FONT if col == 1 else DARK_FONT
            cell.border = THIN_BORDER
            cell.alignment = CENTER

    auto_fit_columns(ws_sum)

    # ── Sheet 2: Expenses ──
    ws_exp = wb.create_sheet('Expenses')
    headers = ['#', 'Category', 'Amount (₹)', 'Date', 'Notes']
    for col, h in enumerate(headers, 1):
        cell = ws_exp.cell(row=1, column=col, value=h)
        cell.fill = BLUE_FILL
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    for i, e in enumerate(expenses, 2):
        row = [i-1, e.get_category_display(), float(e.amount), str(e.date), e.notes]
        fill = WHITE_FILL if i % 2 == 0 else GRAY_FILL
        for col, val in enumerate(row, 1):
            cell = ws_exp.cell(row=i, column=col, value=val)
            cell.fill = fill
            cell.border = THIN_BORDER
            cell.alignment = CENTER

    auto_fit_columns(ws_exp)

    # ── Sheet 3: Income ──
    ws_inc = wb.create_sheet('Income')
    inc_headers = ['#', 'Crop', 'Qty', 'Unit', 'Rate (₹)', 'Total (₹)', 'Buyer', 'Date', 'Status']
    for col, h in enumerate(inc_headers, 1):
        cell = ws_inc.cell(row=1, column=col, value=h)
        cell.fill = GREEN_FILL
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    for i, inc in enumerate(incomes, 2):
        row = [
            i-1, inc.crop,
            float(inc.quantity) if inc.quantity else '-',
            inc.unit,
            float(inc.rate_per_unit) if inc.rate_per_unit else '-',
            float(inc.total_amount) if inc.total_amount else 0,
            inc.buyer_name, str(inc.sale_date),
            inc.payment_status.title()
        ]
        fill = WHITE_FILL if i % 2 == 0 else GRAY_FILL
        for col, val in enumerate(row, 1):
            cell = ws_inc.cell(row=i, column=col, value=val)
            cell.fill = fill
            cell.border = THIN_BORDER
            cell.alignment = CENTER

    auto_fit_columns(ws_inc)

    # ── Sheet 4: Crops ──
    ws_crop = wb.create_sheet('Crop Plans')
    crop_headers = ['#', 'Crop', 'Area (acres)', 'Planted', 'Harvest', 'Est.Cost', 'Revenue', 'Status']
    for col, h in enumerate(crop_headers, 1):
        cell = ws_crop.cell(row=1, column=col, value=h)
        cell.fill = GREEN_FILL
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    for i, c in enumerate(crops, 2):
        row = [
            i-1, c.get_crop_display(), float(c.area_acres),
            str(c.planting_date),
            str(c.expected_harvest) if c.expected_harvest else '-',
            float(c.estimated_cost) if c.estimated_cost else '-',
            float(c.expected_revenue) if c.expected_revenue else '-',
            c.status.title()
        ]
        fill = WHITE_FILL if i % 2 == 0 else GRAY_FILL
        for col, val in enumerate(row, 1):
            cell = ws_crop.cell(row=i, column=col, value=val)
            cell.fill = fill
            cell.border = THIN_BORDER
            cell.alignment = CENTER

    auto_fit_columns(ws_crop)

    # ── Sheet 5: Livestock ──
    ws_live = wb.create_sheet('Livestock')
    live_headers = ['#', 'Animal', 'Tag/ID', 'Age(months)', 'Purchase Date', 'Price', 'Health']
    for col, h in enumerate(live_headers, 1):
        cell = ws_live.cell(row=1, column=col, value=h)
        cell.fill = ORANGE_FILL
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    for i, a in enumerate(livestock, 2):
        row = [
            i-1, a.get_animal_type_display(), a.tag_number,
            a.age_months or '-',
            str(a.purchase_date) if a.purchase_date else '-',
            float(a.purchase_price) if a.purchase_price else '-',
            a.health_status.title()
        ]
        fill = WHITE_FILL if i % 2 == 0 else GRAY_FILL
        for col, val in enumerate(row, 1):
            cell = ws_live.cell(row=i, column=col, value=val)
            cell.fill = fill
            cell.border = THIN_BORDER
            cell.alignment = CENTER

    auto_fit_columns(ws_live)

    # ── Sheet 6: Loans ──
    ws_loan = wb.create_sheet('Loans')
    loan_headers = ['#', 'Lender', 'Type', 'Amount (₹)', 'Rate%', 'Start', 'Tenure', 'EMI (₹)', 'Status']
    for col, h in enumerate(loan_headers, 1):
        cell = ws_loan.cell(row=1, column=col, value=h)
        cell.fill = PatternFill('solid', fgColor='7c3aed')
        cell.font = WHITE_FONT
        cell.alignment = CENTER
        cell.border = THIN_BORDER

    all_loans = Loan.objects.filter(farmer=farmer)
    for i, l in enumerate(all_loans, 2):
        row = [
            i-1, l.lender_name, l.get_loan_type_display(),
            float(l.loan_amount), float(l.interest_rate),
            str(l.start_date), f'{l.tenure_months} months',
            float(l.emi_amount), l.status.title()
        ]
        fill = WHITE_FILL if i % 2 == 0 else GRAY_FILL
        for col, val in enumerate(row, 1):
            cell = ws_loan.cell(row=i, column=col, value=val)
            cell.fill = fill
            cell.border = THIN_BORDER
            cell.alignment = CENTER

    auto_fit_columns(ws_loan)

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
