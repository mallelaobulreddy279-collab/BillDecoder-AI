from decimal import Decimal, InvalidOperation

TOL = Decimal("0.01")


def D(value):
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value).replace("₹", "").replace(",", "").strip())
    except (InvalidOperation, ValueError):
        return None


def verify(bill):
    findings = []
    items = bill.get("items", [])
    seen = {}
    valid_lines = []
    for n, item in enumerate(items, 1):
        q, p, total = D(item.get("quantity")), D(item.get("unit_price")), D(item.get("line_total"))
        if total is not None:
            valid_lines.append(total)
        if None not in (q, p, total) and abs(q * p - total) > TOL:
            findings.append({"level": "red", "message": f"Line {n}: {q} x {p} = {q*p}, bill shows {total}"})
        key = (str(item.get("description", "")).strip().lower(), q, p)
        if key in seen:
            findings.append({"level": "yellow", "message": f"Lines {seen[key]} and {n} look repeated. Please check."})
        seen.setdefault(key, n)

    shown = D(bill.get("grand_total"))
    calc = None
    if items and len(valid_lines) == len(items):
        calc = sum(valid_lines, Decimal("0"))
        calc += (D(bill.get("tax_total")) or Decimal("0"))
        calc += (D(bill.get("fees")) or Decimal("0"))
        calc -= (D(bill.get("discount")) or Decimal("0"))
    if calc is None or shown is None:
        findings.append({"level": "yellow", "message": "Items or total missing. Verify manually."})
    elif abs(calc - shown) > TOL:
        findings.append({"level": "red", "message": f"Calculated {calc:.2f}, bill shows {shown:.2f}"})
    levels = {finding["level"] for finding in findings}
    status = "red" if "red" in levels else "yellow" if levels else "green"
    return {"status": status,
            "calculated_total": None if calc is None else f"{calc:.2f}",
            "displayed_total": None if shown is None else f"{shown:.2f}",
            "findings": findings}
