"""Build a local CJK compatibility face for V8's hard-coded PDF header family.

Uses the first face of the project's openly licensed WenQuanYi TTC. Glyphs,
metrics and copyright/license names remain unchanged. Only font naming and
container checksums change. This is not the proprietary Helvetica typeface.
"""
import hashlib
import json
from pathlib import Path
import struct
from xml.sax.saxutils import escape


def local(dependencies, relative):
    result = (dependencies / relative).resolve()
    if not result.is_relative_to(dependencies):
        raise ValueError('Font path must remain inside project dependencies')
    return result


def configure(fontconfig, dependencies):
    directory = local(Path(dependencies).resolve(), 'export-font')
    text = fontconfig.read_text(encoding='utf-8')
    text = text.replace('</fontconfig>', '<dir>' + escape(str(directory)) + '</dir></fontconfig>')
    fontconfig.write_text(text, encoding='utf-8')


def checksum(data):
    padded = bytes(data) + b'\0' * (-len(data) % 4)
    return sum(struct.unpack('>' + str(len(padded)//4) + 'I', padded)) & 0xffffffff


def tables(data):
    offset = struct.unpack_from('>I', data, 12)[0] if data[:4] == b'ttcf' else 0
    count = struct.unpack_from('>H', data, offset+4)[0]
    result = {}
    for index in range(count):
        tag, _, start, size = struct.unpack_from('>4sIII', data, offset+12+index*16)
        if start + size > len(data):
            raise ValueError('Truncated font table')
        result[tag] = data[start:start+size]
    return result


def build(source):
    original = tables(source)
    replacements = dict(original)
    name = original[b'name']
    fmt, count, offset = struct.unpack_from('>HHH', name)
    if fmt != 0:
        raise ValueError('Unsupported name-table format')
    records, strings = [], bytearray()
    values = {1:'Helvetica', 3:'StarUMLExportCJK-' + hashlib.sha256(source).hexdigest()[:12],
              4:'StarUML Export CJK (WenQuanYi compatibility)', 6:'StarUMLExportCJK',
              16:'Helvetica', 18:'StarUML Export CJK (WenQuanYi compatibility)'}
    for index in range(count):
        platform, encoding, language, identity, size, start = struct.unpack_from('>6H', name, 6+index*12)
        raw = name[offset+start:offset+start+size]
        if identity in values:
            raw = values[identity].encode('utf-16-be' if platform in (0,3) else 'mac_roman')
        records.append(struct.pack('>6H',platform,encoding,language,identity,len(raw),len(strings)))
        strings.extend(raw)
    replacements[b'name'] = struct.pack('>HHH',0,count,6+count*12) + b''.join(records) + strings
    head = bytearray(original[b'head'])
    head[8:12] = b'\0'*4
    replacements[b'head'] = bytes(head)
    count = len(replacements)
    power = 2**(count.bit_length()-1)
    prefix = struct.pack('>IHHHH',0x00010000,count,power*16,power.bit_length()-1,count*16-power*16)
    position = 12 + count*16
    directory, body, head_offset = bytearray(), bytearray(), None
    for tag, data in sorted(replacements.items()):
        directory.extend(struct.pack('>4sIII',tag,checksum(data),position,len(data)))
        if tag == b'head':
            head_offset = position
        padded = data + b'\0'*(-len(data)%4)
        body.extend(padded)
        position += len(padded)
    result = bytearray(prefix + directory + body)
    struct.pack_into('>I',result,head_offset+8,(0xb1b0afba-checksum(result)) & 0xffffffff)
    if checksum(result) != 0xb1b0afba:
        raise ValueError('Font checksum failed')
    verified = tables(result)
    if any(verified[tag] != value for tag,value in original.items() if tag not in (b'name',b'head')):
        raise ValueError('Glyph/metric tables changed')
    return bytes(result)


def prepare(dependencies):
    dependencies = Path(dependencies).resolve()
    source = local(dependencies, 'root/usr/share/fonts/truetype/wqy/wqy-microhei.ttc')
    target = local(dependencies, 'export-font')
    copyright_path = local(dependencies, 'root/usr/share/doc/fonts-wqy-microhei/copyright')
    copyright_text = copyright_path.read_bytes()
    if b'Apache-2.0 or GPL-3+ with Font exception' not in copyright_text:
        raise ValueError('Font license differs from the reviewed package')
    license_path = Path('/usr/share/common-licenses/Apache-2.0')
    license_text = license_path.read_bytes()
    if b'Apache License' not in license_text or b'Version 2.0' not in license_text:
        raise ValueError('Ubuntu Apache-2.0 license text is missing')
    result = build(source.read_bytes())
    target.mkdir(exist_ok=True)
    font = local(dependencies, 'export-font/StarUMLExportCJK.ttf')
    if font.exists() and font.read_bytes() != result:
        raise ValueError('Existing export compatibility font differs')
    if not font.exists():
        font.write_bytes(result)
    local(dependencies, 'export-font/COPYRIGHT').write_bytes(copyright_text)
    local(dependencies, 'export-font/LICENSE-Apache-2.0').write_bytes(license_text)
    local(dependencies, 'export-font/NOTICE.txt').write_text('Derived from WenQuanYi Micro Hei under Apache-2.0. Glyphs and metrics are unmodified. '
        'Naming/container changed for StarUML V8 PDF header compatibility. Internal family alias Helvetica resolves '
        'a legacy exporter request; this file is NOT the proprietary Helvetica typeface. Original fonts remain unchanged.\n', encoding='utf-8')
    record = {'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
              'generatedSha256':hashlib.sha256(result).hexdigest(),'bytes':len(result),
              'changedTables':['name','head.checkSumAdjustment'],'glyphAndMetricTablesUnchanged':True,
              'license':'Apache-2.0', 'files':{name:hashlib.sha256((target/name).read_bytes()).hexdigest()
                  for name in ('StarUMLExportCJK.ttf','COPYRIGHT','LICENSE-Apache-2.0','NOTICE.txt')}}
    local(dependencies, 'export-font/manifest.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    return target


def verify(dependencies):
    dependencies = Path(dependencies).resolve()
    record = json.loads(local(dependencies, 'export-font/manifest.json').read_text(encoding='utf-8'))
    if set(record['files']) != {'StarUMLExportCJK.ttf','COPYRIGHT','LICENSE-Apache-2.0','NOTICE.txt'}:
        raise ValueError('Compatibility font manifest differs')
    for name, expected in record['files'].items():
        if hashlib.sha256(local(dependencies, 'export-font/' + name).read_bytes()).hexdigest() != expected:
            raise ValueError('Compatibility font or license changed: ' + name)
    source = local(dependencies, 'root/usr/share/fonts/truetype/wqy/wqy-microhei.ttc')
    if hashlib.sha256(source.read_bytes()).hexdigest() != record['sourceSha256']:
        raise ValueError('Source font changed')
    return record


if __name__ == '__main__':
    import sys
    print(prepare(Path(sys.argv[1])))
