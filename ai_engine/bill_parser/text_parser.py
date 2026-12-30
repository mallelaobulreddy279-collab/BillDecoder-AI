"""Rule-based parser for common Indian invoices and receipts.

OCR is inherently uncertain: values extracted here should be reviewed against
 the source document before being treated as authoritative.
"""
import re

NUM = r"(?:₹\s*)?([0-9][0-9,]*(?:\.[0-9]{1,2})?)"
ITEM = re.compile(rf"^(.+?)\s+(\d+(?:\.\d+)?)\s+{NUM}\s+{NUM}\s*$")
AMOUNT_AT_END = re.compile(rf"{NUM}\s*$")


def _money(value):
    return value.replace(",", "").strip()


def _label_amount(line, labels):
    """Return amount for a matching label, ignoring unrelated payment lines."""
    low = line.lower().strip()
    for label in labels:
        if re.match(rf"^{label}\b", low):
            m = AMOUNT_AT_END.search(line)
            if m:
                return _money(m.group(1))
    return None


def parse(text):
    bill = {"items": [], "grand_total": None, "tax_total": None, "discount": None,
            "merchant_name": None, "invoice_number": None, "bill_date": None}
    taxes = []
    lines = [re.sub(r"\s+", " ", x).strip(" |\t") for x in text.splitlines() if x.strip()]

    # Prefer explicit final-amount labels. Never use Amount Paid as grand total.
    total_labels = (r"bill\s*amount", r"grand\s*total", r"net\s*amount",
                    r"invoice\s*total", r"amount\s*due", r"total\s*payable")
    fallback_total = None
    for line in lines:
        value = _label_amount(line, total_labels)
        if value is not None:
            bill["grand_total"] = value
        elif re.match(r"^total\b", line, re.I):
            value = _label_amount(line, (r"total",))
            if value is not None:
                fallback_total = value
        tax = _label_amount(line, (r"cgst", r"sgst", r"igst", r"gst", r"tax"))
        if tax is not None:
            taxes.append(float(tax))
        discount = _label_amount(line, (r"discount",))
        if discount is not None:
            bill["discount"] = discount

        # Standard four-column item row: description, qty, unit price, amount.
        m = ITEM.match(line)
        if m:
            bill["items"].append({"description": m.group(1), "quantity": m.group(2),
                                  "unit_price": _money(m.group(3)), "line_total": _money(m.group(4))})
            continue

        # Common two-column service table: service description followed by amount.
        # Exclude labels, metadata and totals to avoid treating them as items.
        m = re.match(rf"^(.+?)\s+{NUM}\s*$", line)
        if m and not re.match(r"^(bill|grand|net|invoice|amount|discount|tax|cgst|sgst|igst|gst|total|balance|paid|date|ip\s*no|room|patient|contact|gender|admission|discharge)\b", line, re.I):
            desc = m.group(1).strip(" .:-")
            amount = _money(m.group(2))
            if desc and not re.fullmatch(r"[\d\-/ :]+", desc):
                bill["items"].append({"description": desc, "quantity": "1",
                                      "unit_price": amount, "line_total": amount})

    if bill["grand_total"] is None:
        bill["grand_total"] = fallback_total
    if taxes:
        bill["tax_total"] = f"{sum(taxes):.2f}"

    # Merchant name: first plausible prominent text line, excluding common headers.
    for line in lines[:8]:
        if (len(line) >= 3 and not re.search(r"\d{3,}", line)
                and not re.match(r"^(inpatient bill|invoice|receipt|tax invoice|bill)\b", line, re.I)):
            bill["merchant_name"] = line
            break

    inv = re.search(r"(?:invoice|bill)\s*(?:no\.?|number|#)\s*[:\-]?\s*([A-Z0-9][A-Z0-9\-/]+)", text, re.I)
    date = re.search(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b", text)
    if not date:
        date = re.search(r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b", text)
    bill["invoice_number"] = inv.group(1) if inv else None
    bill["bill_date"] = date.group(0) if date else None
    return bill
