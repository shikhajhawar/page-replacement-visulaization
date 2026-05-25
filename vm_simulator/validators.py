def parse_page_range(raw):
    raw = raw.strip()
    if "-" in raw:
        left, right = raw.split("-", 1)
        if not left.strip().isdigit() or not right.strip().isdigit():
            raise ValueError("Page range must use numeric values, for example 0-9.")
        low, high = int(left), int(right)
    else:
        if not raw.isdigit():
            raise ValueError("Page limit must be numeric, for example 9 or 0-9.")
        low, high = 0, int(raw)
    if low < 0 or high < 0 or high < low:
        raise ValueError("Invalid page range. Use a non-negative range like 0-9.")
    return low, high


def parse_frame_count(raw):
    raw = raw.strip()
    if not raw.isdigit():
        raise ValueError("Frame count must be a positive integer.")
    frame_count = int(raw)
    if frame_count <= 0:
        raise ValueError("Frame count must be greater than zero.")
    return frame_count


def parse_reference_string(raw, page_range):
    raw = raw.strip()
    if not raw:
        raise ValueError("Empty reference string.")
    tokens = raw.replace(",", " ").split()
    references = []
    for token in tokens:
        if not token.lstrip("-").isdigit():
            raise ValueError(f"Non-numeric reference value detected: {token}")
        value = int(token)
        if value < 0:
            raise ValueError("Negative page references are not allowed.")
        references.append(value)
    low, high = page_range
    outside = [page for page in references if page < low or page > high]
    if outside:
        raise ValueError(f"Page values outside configured range {low}-{high}: {outside[:5]}")
    return references
