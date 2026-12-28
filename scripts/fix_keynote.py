#!/usr/bin/env python3
"""Patch python-pptx output so Apple Keynote accepts it:
1. add <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr> to every notes slide
2. register <p:notesMasterIdLst> in presentation.xml (python-pptx bug #1128)
Both are schema-optional but Keynote-required. Idempotent."""
import re
import shutil
import sys
import zipfile

src = sys.argv[1] if len(sys.argv) > 1 else "/Users/varmonke/Development/nsut-CodeSolstice/pitch/manthan-pitch.pptx"
tmp = src + ".tmp"

zin = zipfile.ZipFile(src)
names = zin.namelist()

# find the notesMaster relationship id from presentation.xml.rels
rels = zin.read("ppt/_rels/presentation.xml.rels").decode("utf-8")
m = re.search(r'Id="([^"]+)"[^>]*Target="notesMasters/notesMaster1\.xml"', rels) or \
    re.search(r'Target="notesMasters/notesMaster1\.xml"[^>]*Id="([^"]+)"', rels)
notes_rid = m.group(1) if m else None

zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
patched_notes = 0
patched_pres = False
for name in names:
    data = zin.read(name)
    if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", name):
        xml = data.decode("utf-8")
        if "clrMapOvr" not in xml:
            xml = xml.replace("</p:notes>",
                              '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')
            patched_notes += 1
        data = xml.encode("utf-8")
    elif name == "ppt/presentation.xml" and notes_rid:
        xml = data.decode("utf-8")
        if "notesMasterIdLst" not in xml:
            ins = f'<p:notesMasterIdLst><p:notesMasterId r:id="{notes_rid}"/></p:notesMasterIdLst>'
            xml = xml.replace("</p:sldMasterIdLst>", "</p:sldMasterIdLst>" + ins)
            patched_pres = True
        data = xml.encode("utf-8")
    zout.writestr(name, data)
zout.close()
zin.close()
shutil.move(tmp, src)
print(f"patched {patched_notes} notes slides, presentation.xml: {'yes' if patched_pres else 'already ok'}"
      f" (notes rid: {notes_rid})")
