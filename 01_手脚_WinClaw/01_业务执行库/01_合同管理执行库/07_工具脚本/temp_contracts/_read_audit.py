import sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
import openpyxl

wb = openpyxl.load_workbook(r'D:\5AI-Workspace\合同管理库\06_审核要点库\合同审核要点库.xlsx')

# Show all sheets structure
for name in wb.sheetnames:
    ws = wb[name]
    print(f'\n=== {name} (rows={ws.max_row}, cols={ws.max_column}) ===')
    for r in ws.iter_rows(min_row=1, max_row=min(5, ws.max_row), values_only=True):
        print(' | '.join([str(c)[:60] if c else '' for c in r]))
    if ws.max_row > 5:
        print('  ...')
