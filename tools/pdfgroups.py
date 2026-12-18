"""Split a page's content into its top-level q..Q groups and find where each
group's text actually lands (top-based baseline, in points)."""
import pikepdf

def groups(page):
    ops = list(pikepdf.parse_content_stream(page))
    gs, depth, cur, prefix = [], 0, None, []
    for a, op in ops:
        o = str(op)
        if depth == 0:
            if o == "q":
                depth = 1; cur = [(a, op)]
            else:
                prefix.append((a, op))
            continue
        cur.append((a, op))
        if o == "q":
            depth += 1
        elif o == "Q":
            depth -= 1
            if depth == 0:
                gs.append(cur)
    return prefix, gs

def mul(m, n):
    a, b, c, d, e, f = m; A, B, C, D, E, F = n
    return [a*A + b*C, a*B + b*D, c*A + d*C, c*B + d*D, e*A + f*C + E, e*B + f*D + F]

def baselines(group, base=(1, 0, 0, -1, 0, 792)):
    """Top-based baseline y for every text-showing op in the group."""
    ctm_stack, ctm = [], list(base)
    tm = lm = None; out = []; leading = 0
    for a, op in group:
        o = str(op)
        if o == "q": ctm_stack.append(ctm[:])
        elif o == "Q": ctm = ctm_stack.pop() if ctm_stack else ctm
        elif o == "cm": ctm = mul([float(x) for x in a], ctm)
        elif o == "BT": tm = lm = [1, 0, 0, 1, 0, 0]
        elif o == "Tm": tm = lm = [float(x) for x in a]
        elif o == "Td":
            lm = mul([1, 0, 0, 1, float(a[0]), float(a[1])], lm); tm = lm[:]
        elif o == "TD":
            leading = -float(a[1]); lm = mul([1, 0, 0, 1, float(a[0]), float(a[1])], lm); tm = lm[:]
        elif o == "TL": leading = float(a[0])
        elif o in ("T*", "'", '"'):
            lm = mul([1, 0, 0, 1, 0, -leading], lm); tm = lm[:]
        if o in ("Tj", "TJ", "'", '"'):
            m = mul(tm, ctm)
            y_pdf = m[5]                 # device y (PDF, y-up)
            out.append(792 - y_pdf)
    return out

def kind(group):
    k = set()
    for a, op in group:
        o = str(op)
        if o in ("Tj", "TJ", "'", '"'): k.add("T")
        if o == "Do": k.add("Do")
        if o in ("f", "f*", "F", "B", "b"): k.add("f")
    return k
