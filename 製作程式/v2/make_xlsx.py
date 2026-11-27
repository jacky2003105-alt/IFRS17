#!/usr/bin/env python3
"""由 sh_chNN.py 的練習定義產生 site/xlsx/<id>.xlsx，並用 LibreOffice 重算、和網頁試算表的答案比對。
用法：python3 make_xlsx.py [練習id ...]
"""
import json, re, subprocess, sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter
import sheets as SH

R = Path(__file__).resolve().parent
OUT = R / 'site' / 'xlsx'; OUT.mkdir(parents=True, exist_ok=True)
RECALC = '/root/.claude/skills/synced/1808ad0a-e7e2-4480-850f-e5a4d302143b_890b72d5-e2c7-4aee-be9b-5f2b57457af3/xlsx/scripts/recalc.py'
F = 'Arial'
YEL = PatternFill('solid', fgColor='FFF2CC'); HEAD = PatternFill('solid', fgColor='E2EFDA'); GIVENF = PatternFill('solid', fgColor='F2F2F2')
thin = Side(style='thin', color='BFBFBF'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

XLFN = re.compile(r'(?<![A-Za-z_.])(NORM\.S\.INV|NORM\.S\.DIST|NORM\.INV|NORM\.DIST)\(')

def xl(f):
    return XLFN.sub(lambda m: '_xlfn.' + m.group(1) + '(', f) if isinstance(f, str) and f.startswith('=') else f

def xfmt(f):
    return {None: 'General'}.get(f, f)

def write_sheet(ws, d, solved):
    fm = {a: f for k, f in (d.get('fmt') or {}).items() for a in SH.expand(k)}
    st = {a: f for k, f in (d.get('style') or {}).items() for a in SH.expand(k)}
    for col, w in (d.get('widths') or {}).items():
        ws.column_dimensions[col].width = max(10, w / 7)
    for a, v in d['cells'].items():
        c = ws[a]; c.value = v; c.font = Font(name=F, color='0000FF' if isinstance(v, (int, float)) else '000000', bold=st.get(a) in ('head', 'bold'))
        if st.get(a) == 'head': c.fill = HEAD
        if a in fm: c.number_format = xfmt(fm[a])
        c.border = BOX
    for a, f in d['targets'].items():
        c = ws[a]; c.value = xl(f) if solved else None; c.fill = YEL; c.border = BOX
        c.font = Font(name=F, color='000000')
        if a in fm: c.number_format = xfmt(fm[a])
        if not solved and a in (d.get('hints') or {}):
            c.comment = Comment('提示：' + re.sub(r'<[^>]+>', '', d['hints'][a]), '講義')
    ws.sheet_view.showGridLines = True

def build(k):
    d = SH.load()[k]
    wb = Workbook(); info = wb.active; info.title = '說明'
    info['A1'] = d['title']; info['A1'].font = Font(name=F, bold=True, size=14)
    info['A3'] = '黃色格子是要你填的公式；藍色數字是題目給的資料。'; info['A3'].font = Font(name=F)
    info['A4'] = '「練習」工作表：自己輸入公式。「解答」工作表：參考公式（可以按 Ctrl＋` 顯示公式）。'; info['A4'].font = Font(name=F)
    for i, s in enumerate(d.get('steps', []), 6):
        info[f'A{i}'] = f'{i-5}. ' + re.sub(r'<[^>]+>', '', s); info[f'A{i}'].font = Font(name=F)
    info.column_dimensions['A'].width = 110
    ws = wb.create_sheet('練習'); write_sheet(ws, d, False)
    sol = wb.create_sheet('解答'); write_sheet(sol, d, True)
    p = OUT / f'{k}.xlsx'; wb.save(p)
    return p

def node_expect(ids):
    js = R / 'site' / 'assets' / 'sheet.js'
    prog = f"""global.window={{}};require({json.dumps(str(js))});const D={json.dumps({k: SH.web_def(k) for k in ids}, ensure_ascii=False)};
const out={{}};for(const k in D){{const d=D[k];const M=new window.XL.Model(d.rows,d.cols);for(const a in d.cells)M.set(a,d.cells[a]);for(const a in d.targets)M.set(a,d.targets[a]);out[k]={{}};for(const a in d.targets){{const v=M.value(a);out[k][a]=typeof v==='number'?v:String(v);}}}}console.log(JSON.stringify(out));"""
    return json.loads(subprocess.run(['node', '-e', prog], capture_output=True, text=True, check=True).stdout)

if __name__ == '__main__':
    from openpyxl import load_workbook
    ids = sys.argv[1:] or list(SH.load())
    exp = node_expect(ids)
    worst = 0
    for k in ids:
        p = build(k)
        r = json.loads(subprocess.run(['python3', RECALC, str(p), '60'], capture_output=True, text=True).stdout or '{}')
        wb = load_workbook(p, data_only=True); ws = wb['解答']
        bad = []
        for a, v in exp[k].items():
            x = ws[a].value
            if isinstance(v, (int, float)):
                if not isinstance(x, (int, float)) or abs(x - v) > 1e-7 * max(1, abs(v)): bad.append((a, v, x))
                else: worst = max(worst, abs(x - v) / max(1, abs(v)))
        errs = [a for a, v in exp[k].items() if isinstance(v, str) and v.startswith('#')]
        d = SH.load()[k]
        out = [a for a in list(d['cells']) + list(d['targets']) if SH.parse_addr(a)[0] >= d['rows'] or SH.parse_addr(a)[1] >= d['cols']]
        print(k, r.get('status'), r.get('total_errors'), 'mismatch:', bad[:5], 'JS錯誤:' + str(errs[:5]) if errs else '', '超出範圍:' + str(out[:5]) if out else '')
    print('max rel diff', worst)
