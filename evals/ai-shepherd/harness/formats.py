"""Make the fixture draft in other formats: plain text, Word, PDF and LaTeX.

Standard library only. The output is the same for each call, so runs are comparable.
"""
import re
import zipfile
import zlib
from xml.sax.saxutils import escape as xml_escape


# --- Markdown blocks -------------------------------------------------------------------------

def blocks(md):
    """Split the fixture Markdown into (kind, data) blocks.

    kinds: heading (level, text), para (lines), bullets (items), numbers (items), table (rows), code (lines)
    """
    lines = md.replace("\r", "").split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append(("code", lines[i + 1:j]))
            i = j + 1
        elif m := re.match(r"(#{1,6}) (.*)", line):
            out.append(("heading", (len(m.group(1)), m.group(2))))
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s:|-]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            out.append(("table", rows))
        elif re.match(r"- ", line):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:])
                i += 1
            out.append(("bullets", items))
        elif re.match(r"\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i]):
                items.append(re.sub(r"^\d+\. ", "", lines[i]))
                i += 1
            out.append(("numbers", items))
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6} |\||- |\d+\. |```)", lines[i]):
                para.append(lines[i])
                i += 1
            out.append(("para", para))
    return out


def spans(text):
    """Split inline Markdown into (style, text) with style in '', 'b', 'i', 'code'."""
    out = []
    for m in re.finditer(r"\*\*([^*]+)\*\*|\*([^*]+)\*|`([^`]+)`|([^*`]+|[*`])", text):
        if m.group(1) is not None:
            out.append(("b", m.group(1)))
        elif m.group(2) is not None:
            out.append(("i", m.group(2)))
        elif m.group(3) is not None:
            out.append(("code", m.group(3)))
        else:
            out.append(("", m.group(4)))
    return out


def plain(text):
    return "".join(t for _, t in spans(text))


# --- Plain text ------------------------------------------------------------------------------

def to_txt(md):
    out = []
    for kind, data in blocks(md):
        if kind == "heading":
            out.append(plain(data[1]))
        elif kind == "para":
            out.append("\n".join(plain(line) for line in data))
        elif kind == "bullets":
            out.append("\n".join("\u2022 " + plain(it) for it in data))
        elif kind == "numbers":
            out.append("\n".join(f"{n}. {plain(it)}" for n, it in enumerate(data, 1)))
        elif kind == "table":
            out.append("\n".join("\t".join(plain(c) for c in row) for row in data))
        elif kind == "code":
            out.append("\n".join(data))
    return "\n\n".join(out) + "\n"


# --- Word ------------------------------------------------------------------------------------

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _runs(text):
    out = []
    for style, t in spans(text):
        props = {"b": "<w:b/>", "i": "<w:i/>", "code": '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/>'}.get(style, "")
        rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
        out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{xml_escape(t)}</w:t></w:r>')
    return "".join(out)


def _para(content, style=None):
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{ppr}{content}</w:p>"


def to_docx(md, path):
    body = []
    for kind, data in blocks(md):
        if kind == "heading":
            level, text = data
            body.append(_para(_runs(text), "Title" if level == 1 else f"Heading{level - 1}"))
        elif kind == "para":
            body.append(_para('<w:r><w:br/></w:r>'.join(_runs(line) for line in data)))
        elif kind == "bullets":
            body += [_para(_runs(it), "ListBullet") for it in data]
        elif kind == "numbers":
            body += [_para(_runs(f"{n}. {it}"), "ListNumber") for n, it in enumerate(data, 1)]
        elif kind == "table":
            rows = "".join("<w:tr>" + "".join(f"<w:tc>{_para(_runs(c))}</w:tc>" for c in row) + "</w:tr>" for row in data)
            body.append(f'<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/></w:tblPr>{rows}</w:tbl>')
        elif kind == "code":
            body += [_para(f'<w:r><w:t xml:space="preserve">{xml_escape(line)}</w:t></w:r>', "Code") for line in data]
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document xmlns:w="{W_NS}"><w:body>'
                + "".join(body) + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>')

    def style(sid, name, rpr="", based="Normal"):
        return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/><w:basedOn w:val="{based}"/>'
                f'<w:pPr><w:spacing w:after="120"/></w:pPr><w:rPr>{rpr}</w:rPr></w:style>')
    styles = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:styles xmlns:w="{W_NS}">'
              '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
              '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="20"/></w:rPr></w:style>'
              + style("Title", "Title", '<w:b/><w:sz w:val="28"/>')
              + style("Heading1", "heading 1", '<w:b/><w:sz w:val="24"/>')
              + style("Heading2", "heading 2", '<w:b/><w:sz w:val="22"/>')
              + style("Heading3", "heading 3", '<w:b/><w:i/>')
              + style("ListBullet", "List Bullet")
              + style("ListNumber", "List Number")
              + style("Code", "Code", '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/><w:sz w:val="18"/>')
              + '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/></w:style></w:styles>')
    content_types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                     '<Default Extension="xml" ContentType="application/xml"/>'
                     '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                     '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                     '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '</Relationships>')
    doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                '</Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in [("[Content_Types].xml", content_types), ("_rels/.rels", rels),
                           ("word/document.xml", document), ("word/styles.xml", styles),
                           ("word/_rels/document.xml.rels", doc_rels)]:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)


# --- LaTeX -----------------------------------------------------------------------------------

TEX_ESCAPES = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
               "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def _tex_text(t):
    t = "".join(TEX_ESCAPES.get(c, c) for c in t)
    t = re.sub(r'"([^"]*)"', r"``\1''", t)
    return t.replace("\u2013", "--")


def _tex(text):
    wrap = {"b": r"\textbf{%s}", "i": r"\emph{%s}", "code": r"\texttt{%s}"}
    return "".join(wrap[s] % _tex_text(t) if s else _tex_text(t) for s, t in spans(text))


def to_tex(md):
    out = [r"\documentclass[runningheads]{llncs}", r"\usepackage[T1]{fontenc}", r"\usepackage[utf8]{inputenc}",
           r"\usepackage{graphicx}", "", r"\begin{document}", ""]
    bl = blocks(md)
    in_abstract = False
    for kind, data in bl:
        if kind == "heading":
            level, text = data
            if in_abstract:
                out += [r"\end{abstract}", ""]
                in_abstract = False
            if level == 1:
                out += [r"\title{%s}" % _tex(text), ""]
                continue
            plain_head = re.sub(r"^[\d.]+ ", "", text)
            if text == "Abstract":
                out += [r"\begin{abstract}"]
                in_abstract = True
            elif level == 2:
                star = "" if re.match(r"\d", text) else "*"
                out += [rf"\section{star}{{{_tex(plain_head)}}}"]
            elif re.match(r"\d", text):
                out += [r"\subsection{%s}" % _tex(plain_head)]
            else:
                out += [r"\subsubsection*{%s}" % _tex(text)]
        elif kind == "para":
            out.append(" \\\\\n".join(_tex(line) for line in data))
        elif kind == "bullets":
            out += [r"\begin{itemize}"] + [r"  \item " + _tex(it) for it in data] + [r"\end{itemize}"]
        elif kind == "numbers":
            out += [r"\begin{enumerate}"] + [r"  \item " + _tex(it) for it in data] + [r"\end{enumerate}"]
        elif kind == "table":
            cols = len(data[0])
            out += [r"\begin{tabular}{%s}" % ("p{3.5cm}" * cols), r"\hline"]
            out += [" & ".join(_tex(c) for c in row) + r" \\ \hline" for row in data]
            out += [r"\end{tabular}"]
        elif kind == "code":
            out += [r"\begin{verbatim}"] + data + [r"\end{verbatim}"]
        out.append("")
    if in_abstract:
        out.append(r"\end{abstract}")
    out += [r"\end{document}", ""]
    tex = "\n".join(out)
    # \maketitle comes after the author block: put it before the abstract.
    return tex.replace(r"\begin{abstract}", "\\maketitle\n\n\\begin{abstract}", 1)


# --- PDF -------------------------------------------------------------------------------------

PAGE_W, PAGE_H, MARGIN, SIZE, LEAD = 595, 842, 64, 9.5, 12.5
CHARS = int((PAGE_W - 2 * MARGIN) / (0.6 * SIZE))  # Courier: every character is 0.6 em wide


def _wrap(text, width=CHARS):
    """Wrap at spaces. A long word that does not fit is split with a hyphen at the line end."""
    lines, line = [], ""
    for word in text.split():
        if not line:
            line = word
        elif len(line) + 1 + len(word) <= width:
            line += " " + word
        else:
            room = width - len(line) - 2
            if len(word) >= 10 and room >= 4 and word.isalpha():
                lines.append(line + " " + word[:room] + "-")
                line = word[room:]
            else:
                lines.append(line)
                line = word
    if line:
        lines.append(line)
    return lines


def _pdf_lines(md):
    """(font, text) lines: F1 regular, F2 bold. None is an empty line."""
    out = []
    for kind, data in blocks(md):
        if kind == "heading":
            out += [None] + [("F2", ln) for ln in _wrap(plain(data[1]))]
        elif kind == "para":
            for line in data:
                out += [("F1", ln) for ln in _wrap(plain(line))]
        elif kind in ("bullets", "numbers"):
            for n, it in enumerate(data, 1):
                mark = "- " if kind == "bullets" else f"{n}. "
                wrapped = _wrap(plain(it), CHARS - len(mark))
                out += [("F1", mark + wrapped[0])] + [("F1", " " * len(mark) + ln) for ln in wrapped[1:]]
        elif kind == "table":
            for row in data:
                out += [("F1", ln) for ln in _wrap("  |  ".join(plain(c) for c in row))]
        elif kind == "code":
            out += [("F1", ln) for ln in data]
        out.append(None)
    return out


def _pdf_str(text):
    raw = text.encode("cp1252")
    return raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def to_pdf(md, path):
    per_page = int((PAGE_H - 2 * MARGIN) / LEAD)
    lines = _pdf_lines(md)
    pages = [lines[i:i + per_page] for i in range(0, len(lines), per_page)]
    objs = {1: b"<< /Type /Catalog /Pages 2 0 R >>",
            3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
            4: b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold /Encoding /WinAnsiEncoding >>"}
    kids = []
    for n, page in enumerate(pages):
        cmds = [b"BT", b"/F1 %.1f Tf" % SIZE, b"%.1f TL" % LEAD, b"%d %d Td" % (MARGIN, PAGE_H - MARGIN)]
        font = "F1"
        for item in page:
            if item is None:
                cmds.append(b"T*")
                continue
            f, text = item
            if f != font:
                cmds.append(b"/%s %.1f Tf" % (f.encode(), SIZE))
                font = f
            cmds.append(b"(" + _pdf_str(text) + b") Tj T*")
        cmds += [b"/F1 %.1f Tf" % SIZE, b"ET", b"BT %d %d Td (%d) Tj ET" % (PAGE_W // 2, MARGIN // 2, n + 1)]
        stream = zlib.compress(b"\n".join(cmds))
        content_id, page_id = 5 + 2 * n, 6 + 2 * n
        objs[content_id] = b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(stream) + stream + b"\nendstream"
        objs[page_id] = (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] /Contents %d 0 R "
                         b"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>" % (PAGE_W, PAGE_H, content_id))
        kids.append(page_id)
    objs[2] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(b"%d 0 R" % k for k in kids), len(kids))
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = {}
    for oid in sorted(objs):
        offsets[oid] = len(out)
        out += b"%d 0 obj\n" % oid + objs[oid] + b"\nendobj\n"
    xref = len(out)
    size = max(objs) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % size
    out += b"".join(b"%010d 00000 n \n" % offsets[i] for i in range(1, size))
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (size, xref)
    with open(path, "wb") as f:
        f.write(bytes(out))


def pdf_text(path):
    """Read back the text of a PDF that to_pdf wrote. Used only by the selftest."""
    data = open(path, "rb").read()
    text = []
    for m in re.finditer(rb"stream\n(.*?)\nendstream", data, re.S):
        for s in re.findall(rb"\(((?:\\.|[^\\)])*)\) Tj", zlib.decompress(m.group(1))):
            text.append(re.sub(rb"\\(.)", rb"\1", s).decode("cp1252"))
    return "\n".join(text)


def write_draft(md, fmt, path):
    if fmt == "md":
        path.write_text(md, encoding="utf-8")
    elif fmt == "txt":
        path.write_text(to_txt(md), encoding="utf-8")
    elif fmt == "tex":
        path.write_text(to_tex(md), encoding="utf-8")
    elif fmt == "docx":
        to_docx(md, path)
    elif fmt == "pdf":
        to_pdf(md, path)
    else:
        raise ValueError(f"unknown draft format {fmt!r}")
