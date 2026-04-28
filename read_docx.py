import zipfile
import xml.etree.ElementTree as ET
import sys

def read_docx(filename):
    try:
        with zipfile.ZipFile(filename) as z:
            xml_content = z.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            texts = [node.text for node in tree.findall('.//w:t', ns) if node.text]
            return ' '.join(texts)
    except Exception as e:
        return str(e)

with open('output.txt', 'w', encoding='utf-8') as out:
    if len(sys.argv) > 1:
        for f in sys.argv[1:]:
            out.write(f"--- {f} ---\n")
            out.write(read_docx(f) + "\n\n")
