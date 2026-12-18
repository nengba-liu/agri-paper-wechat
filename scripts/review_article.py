"""Record an agent's source review and bind it to the exact files being delivered."""
import argparse
import csv
import hashlib
import tempfile
import json
import zipfile
from pathlib import Path
from audit_html import audit

FORM = '科学审核记录.json'
REPORT = '检查报告.json'
SUMMARY = '科学性审核.md'
EDITORIAL = ('减少防御性写作', '科学限定复核')
CHECKS = ('原文及更正', '补充材料及数据', '对照与统计范围', '数字复算及限制',
          '差异与修订', '图表与图注', '各版成稿及长图') + EDITORIAL
FIELDS = ('claim_id,source_page,source_item,comparator,outcome,unit,population,year,'
          'estimate,uncertainty,n,statistical_test,recomputed,status,caveat').split(',')
STATES = {'已核原文', '已复算', '示例已验算', '已删除'}
REQUIRED = ('article.json', '正文.md', '中文图注.txt', '秀米导入.html',
            '预览_单文件.html', 'evidence.csv', REPORT)

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def manifest(root):
    result = {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or not p.resolve().is_relative_to(root):
            raise ValueError('Unexpected link: '+str(p))
        if p.is_file() and p.parent == root and p.name in (FORM, SUMMARY):
            continue
        if p.is_file():
            result[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result

def evidence(root):
    with (root/'evidence.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError('Empty evidence.csv')
    ids = set()
    for row in rows:
        key = (row.get('claim_id') or '').strip()
        if any(not (row.get(k) or '').strip() for k in FIELDS) or key in ids or None in row:
            raise ValueError('Missing fields or duplicate claim: '+key)
        if row['status'] not in STATES:
            raise ValueError('Unreviewed evidence: '+key)
        ids.add(key)
    if all(r['status']=='已删除' for r in rows):
        raise ValueError('No retained evidence')
    return rows

def prepare(root):
    root = Path(root).resolve()
    if (root/FORM).exists() or (root/SUMMARY).exists():
        raise FileExistsError('Use a new draft for a new review')
    article = read(root/'article.json')
    form = dict(title=article['title'], audience=article['audience'], source='',
                supplement='待核', checks={k:'' for k in CHECKS}, unresolved=[],
                decision='待审核', files=manifest(root))
    save(root/FORM, form)
    return form

def require_text(value):
    if not isinstance(value,str) or value.strip() in ('','待核','待审核','待补','未核','通过','无','TODO','-'):
        raise ValueError('Missing source or review details')

def finalize(root):
    root = Path(root).resolve()
    target = root.parent/(root.name+'.zip')
    if target.exists():
        raise FileExistsError(target)
    form = read(root/FORM)
    files = manifest(root)
    if files != form['files']:
        raise ValueError('Draft changed after review started. Rebuild and review again.')
    for k in REQUIRED:
        if k not in files:
            raise ValueError('Missing '+k)
    article = read(root/'article.json')
    if any(form[k]!=article[k] for k in ('title','audience')):
        raise ValueError('Wrong article or audience')
    for name in [a['path'] for a in article['assets']] + article.get('attachments',[]):
        if Path(name).as_posix() not in files:
            raise ValueError('Missing asset: '+name)
    require_text(form.get('source'))
    if form.get('supplement') not in ('已核对','已确认无补充材料'):
        raise ValueError('Supplement not verified')
    checks = form.get('checks')
    if not isinstance(checks, dict):
        raise ValueError('Missing review checks')
    for k in CHECKS:
        try:
            require_text(checks.get(k))
        except ValueError as exc:
            raise ValueError('缺少具体审校记录：'+k) from exc
    if form.get('unresolved')!=[] or form.get('decision')!='通过':
        raise ValueError('Open issues or no review decision')
    rows = evidence(root)
    report = read(root/REPORT)
    if not report.get('static_pass') or not audit((root/'秀米导入.html').read_text(encoding='utf8'))['static_pass']:
        raise ValueError('HTML audit failed')
    reviewed = {k:v for k,v in form.items() if k!='files'}
    summary = ['# '+article['title']+' · 科学性审核', '', '来源　'+form['source'],
               '', '补充材料　'+form['supplement'], '', '结论　通过。以下记录说明核查范围及限制。']
    for k in CHECKS:
        summary.extend(['', '## '+k, '', form['checks'][k]])
    summary += ['', '## 逐项核对', '']
    for row in rows:
        summary.append('- {claim_id}　{outcome}（{status}）　{source_item}，{recomputed}。{caveat}'.format(**row))
    report.update(scientific_review='通过', review_record=FORM,
                  editorial_review={k:checks[k] for k in EDITORIAL},
                  visual_review=form['checks']['各版成稿及长图'], delivery='已审核')
    # Include the final report in the fingerprint rather than the draft report.
    final_report = (json.dumps(report, ensure_ascii=False, indent=2)+'\n').encode()
    files[REPORT] = hashlib.sha256(final_report).hexdigest()
    reviewed['files'] = files
    summary_text = '\n'.join(summary)+'\n'
    record = json.dumps(reviewed, ensure_ascii=False, indent=2)+'\n'
    # Validate and complete the archive under a temporary name first.
    with tempfile.TemporaryDirectory(dir=root.parent) as temp:
        staged = Path(temp)/target.name
        with zipfile.ZipFile(staged, 'x', zipfile.ZIP_DEFLATED) as z:
            for name,digest in files.items():
                data = final_report if name==REPORT else (root/name).read_bytes()
                if hashlib.sha256(data).hexdigest()!=digest:
                    raise ValueError('Changed during packaging: '+name)
                z.writestr(root.name+'/'+name,data)
            z.writestr(root.name+'/'+SUMMARY,summary_text)
            z.writestr(root.name+'/'+FORM,record)
        with zipfile.ZipFile(staged) as z:
            if z.testzip() is not None:
                raise ValueError('ZIP integrity check failed')
        (root/REPORT).write_bytes(final_report)
        (root/SUMMARY).write_bytes(summary_text.encode())
        (root/FORM).write_bytes(record.encode())
        staged.rename(target)
    return target

if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory',type=Path)
    print(finalize(cli.parse_args().directory))
