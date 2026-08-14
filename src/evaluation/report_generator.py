# Placeholder for report generation

def generate_markdown(report: dict, out_path: str):
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Evaluation Report\n\n")
        f.write(str(report))
