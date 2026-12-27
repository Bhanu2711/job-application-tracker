"""Deterministic, fictional example pairs. Never supply a live path."""
import hashlib
import json


def pdf(label):
    body = f'BT /F 15 Tf 40 710 Td (FICTIONAL SAMPLE - {label}) Tj ET\n'.encode()
    objects = [
        b'/Type /Catalog /Pages 2 0 R',
        b'/Type /Pages /Kids [3 0 R] /Count 1',
        b'/Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F 4 0 R >> >> /Contents 5 0 R',
        b'/Type /Font /Subtype /Type1 /BaseFont /Helvetica',
        b'/Length %d >>\nstream\n'%len(body) + body + b'endstream']
    data = b'%PDF-1.4\n'
    rows = b'0000000000 65535 f \n'
    for n, item in enumerate(objects, 1):
        rows += b'%010d 00000 n \n' % len(data)
        data += b'%d 0 obj\n<< '%n + item + (b' >>' if n != 5 else b'') + b'\nendobj\n'
    return data + b'xref\n0 6\n' + rows + b'trailer\n<< /Root 1 0 R /Size 6 >>\nstartxref\n%d\n%%%%EOF\n'%len(data)


def seed(inbox):
    for n, (org, title) in enumerate([('Cloudberry Paperworks', 'Atlas Editor'),
                                        ('Pebble Kite Works', 'Map Designer')], 1):
        stem = title.replace(' ', '-')
        ref = f'{stem}--{n:012x}'
        blob = pdf(title)
        job = dict(job_id=ref, pdf_filename=stem+'.pdf', company=org, role=title,
                   jd=f'{org}\n{title}\n\nPrepare fictional café maps. Review layouts with the team.\n'
                      'Requirements\nClear writing and attention to detail.\n',
                   posting_url='https://example.com/jobs/atlas' if n == 1 else '',
                   careers_url='', pdf_bytes=len(blob), pdf_sha256=hashlib.sha256(blob).hexdigest())
        with (inbox/job['pdf_filename']).open('xb') as out:
            out.write(blob)
        with (inbox/(ref+'-Handoff.txt')).open('x', encoding='utf8') as out:
            json.dump(job, out, ensure_ascii=False)
