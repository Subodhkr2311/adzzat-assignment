def money(value):
    return f"{int(value * 100) / 100:.2f}"


def render(totals):
    lines = [f"{region},{money(total)}" for region, total in sorted(totals.items())]
    lines.append(f"ALL,{money(sum(totals.values()))}")
    return "\n".join(lines)
