from docx import Document
from typing import Dict, Tuple, List


class DocxWriter:
    def __init__(self, doc: Document):
        self.doc = doc

    def _apply_to_paragraph_runs(self, paragraph, replacements: List[tuple]):
        # replacements: list of (start, end, rep) with start/end local to paragraph
        if not replacements:
            return
        # collect runs with their text and start/end offsets
        runs = list(paragraph.runs)
        run_spans = []  # (run, start, end, text)
        pos = 0
        for r in runs:
            txt = r.text or ""
            start = pos
            end = pos + len(txt)
            run_spans.append([r, start, end, txt])
            pos = end

        # sort replacements right-to-left to avoid shifting
        replacements_sorted = sorted(replacements, key=lambda x: x[0], reverse=True)
        # build full paragraph text
        full_text = ''.join([rs[3] for rs in run_spans])
        # detect if any replacement spans multiple runs; if so, reconstruct paragraph
        multi_run = False
        for start, end, rep in replacements_sorted:
            # if start/end cross any run boundary -> mark multi_run
            for i in range(len(run_spans) - 1):
                if start < run_spans[i][2] and end > run_spans[i][2]:
                    multi_run = True
                    break
            if multi_run:
                break

        if multi_run:
            # apply replacements on full_text
            new_text = full_text
            for start, end, rep in replacements_sorted:
                new_text = new_text[:start] + rep + new_text[end:]
            # distribute new_text across existing runs to preserve run count/formatting
            pos = 0
            for r, rs_start, rs_end, txt in run_spans:
                orig_len = rs_end - rs_start
                if pos >= len(new_text):
                    r.text = ''
                    continue
                take = new_text[pos: pos + orig_len]
                r.text = take
                pos += len(take)
            # if leftover text beyond runs, append to last run
            if pos < len(new_text) and runs:
                runs[-1].text = runs[-1].text + new_text[pos:]
            return

        # otherwise apply per-run safe replacements
        for start, end, rep in replacements_sorted:
            for rs in run_spans:
                r, rs_start, rs_end, txt = rs
                if rs_end <= start or rs_start >= end:
                    continue
                local_s = max(0, start - rs_start)
                local_e = min(rs_end - rs_start, end - rs_start)
                new_txt = txt[:local_s] + rep + txt[local_e:]
                r.text = new_txt
                delta = len(new_txt) - len(txt)
                rs[3] = new_txt
                rs[2] = rs_start + len(new_txt)
                idx = run_spans.index(rs)
                for j in range(idx + 1, len(run_spans)):
                    run_spans[j][1] += delta
                    run_spans[j][2] += delta

    def apply_replacements(self, replacements: Dict[int, List[tuple]]):
        # replacements keyed by block index -> list of (start, end, rep)
        # iterate paragraphs and table cells in the same order as reader.extract_text_blocks
        blocks = []
        for p in self.doc.paragraphs:
            blocks.append(("paragraph", p))
        for table in self.doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    blocks.append(("table_cell", cell))

        for idx, (kind, obj) in enumerate(blocks):
            repls = replacements.get(idx)
            if not repls:
                continue
            if kind == "paragraph":
                self._apply_to_paragraph_runs(obj, repls)
            else:
                # fallback: replace whole cell text (may lose run-level formatting)
                text = obj.text or ""
                # apply replacements right-to-left on cell text
                for start, end, rep in sorted(repls, key=lambda x: x[0], reverse=True):
                    text = text[:start] + rep + text[end:]
                obj.text = text

    def save(self, path: str):
        self.doc.save(path)
