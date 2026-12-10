"""Parse OICA's per-year tables (xlsx, xls, and the PDFs for 1999-2011) into (year, label, value) records."""
import re, subprocess, math
import openpyxl, xlrd

def num(x):
    if x is None: return None
    if isinstance(x, (int, float)):
        return None if (isinstance(x, float) and math.isnan(x)) else float(x)
    s = str(x).strip().replace(' ', ' ')
    if re.fullmatch(r'-?\d{1,3}([ ,]\d{3})+', s) or re.fullmatch(r'-?\d+', s):
        return float(re.sub(r'[ ,]', '', s))
    return None

def rows_of(path):
    if path.endswith('.xls'):
        sh = xlrd.open_workbook(path).sheets()[0]
        return [sh.row_values(i) for i in range(sh.nrows)]
    ws = openpyxl.load_workbook(path, data_only=True)[openpyxl.load_workbook(path, read_only=True).sheetnames[0]]
    return [list(r) for r in ws.iter_rows(values_only=True)]

def parse_sheet(path):
    """Return {year: [(label, value_or_None_or_text)]} for a table with a year header row."""
    rows = rows_of(path)
    hdr_i = None; cols = {}
    for i, r in enumerate(rows[:30]):
        found = {}
        for j, c in enumerate(r):
            if c is None: continue
            s = str(c).strip()
            m = re.fullmatch(r'(?:YTD |Q1-Q4 )?(\d{4})(?:\.0)?', s)
            if m and 1990 < int(m.group(1)) < 2100: found[j] = int(m.group(1))
        if len(found) >= 2 or (len(found) == 1 and 'YTD' in ' '.join(str(c) for c in r if c)):
            hdr_i, cols = i, found; break
    if hdr_i is None: raise ValueError('no header in ' + path)
    out = {y: [] for y in cols.values()}
    for r in rows[hdr_i + 1:]:
        label = None
        for c in r[:max(min(cols), 1)]:
            if isinstance(c, str) and c.strip() and c.strip().upper() != 'SUBSET': label = c.strip()
        if not label: continue
        for j, y in cols.items():
            v = r[j] if j < len(r) else None
            n = num(v)
            out[y].append((label, n if n is not None else (str(v).strip() if v not in (None, '') else None)))
        if label.upper() == 'TOTAL': break
    return out

def parse_pdf(path):
    """OICA PDFs 1999-2011: a label, then two year columns (space or comma thousands), then % change."""
    txt = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout
    lines = txt.splitlines()
    hdr = None
    for ln in lines[:30]:
        ys = [(m.group(1), m.end()) for m in re.finditer(r'\b((?:19|20)\d\d)\b', ln)]
        if len(ys) >= 2 and not re.search(r'\d{4}\s*-\s*\d{4}', ln):
            hdr = [(int(y), e) for y, e in ys[:2]]; break
    if hdr is None: raise ValueError('no header in ' + path)
    y0, y1 = hdr[0][0], hdr[1][0]
    out = {y0: [], y1: []}
    parsed = []
    seen_hdr = False
    for ln in lines:
        if not seen_hdr:
            seen_hdr = bool(re.search(r'\b%d\b\s+\b%d\b' % (y0, y1), ln)); continue
        chunks = [(m.group(0), m.end()) for m in re.finditer(r'\S+(?: \S+)*', ln)]
        if len(chunks) < 2: continue
        label = chunks[0][0]
        if not re.search(r'[A-Za-z]', label) or label.strip().upper().startswith('SOURCE'): continue
        nums = [(num(t), e) for t, e in chunks[1:] if num(t) is not None]
        if not nums: continue
        parsed.append((label, nums))
        if label.strip().upper() == 'TOTAL': break
    firsts = sorted(n[0][1] for _, n in parsed if len(n) >= 2)
    seconds = sorted(n[1][1] for _, n in parsed if len(n) >= 2)
    mid = (firsts[len(firsts) // 2] + seconds[len(seconds) // 2]) / 2
    for label, nums in parsed:
        v = {y0: None, y1: None}
        if len(nums) >= 2: v[y0], v[y1] = nums[0][0], nums[1][0]
        else: v[y0 if nums[0][1] < mid else y1] = nums[0][0]
        out[y0].append((label, v[y0])); out[y1].append((label, v[y1]))
    return out
