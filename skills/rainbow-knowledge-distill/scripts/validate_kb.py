"""Validate local lecture evidence links without running source content."""
from pathlib import Path, PureWindowsPath
import argparse, json, math

def validate(root):
    root = Path(root).resolve()
    errors = []
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    def local(rel):
        require(isinstance(rel, str) and bool(rel), 'missing relative path')
        require(not Path(rel).is_absolute() and not PureWindowsPath(rel).drive and not PureWindowsPath(rel).root,
                f'absolute path is not portable: {rel}')
        p = (root / rel).resolve()
        if not p.is_relative_to(root) or not p.is_file():
            raise ValueError(f'not a local file: {rel}')
        return p
    try:
        idx = json.loads(local('index.json').read_text(encoding='utf-8'))
        require(type(idx['schema_version']) is int and idx['schema_version'] == 1, 'unsupported schema_version')
        require(isinstance(idx['lectures'], list), 'lectures must be a list')
        lecture_ids = set()
        for entry in idx['lectures']:
            lid = entry['id']
            require(isinstance(lid, str) and lid and lid not in lecture_ids, f'duplicate/empty lecture {lid}')
            lecture_ids.add(lid)
            m = json.loads(local(entry['meta']).read_text(encoding='utf-8'))
            require(m['id'] == lid, f'meta/index identity mismatch: {lid}')
            require(all(isinstance(m.get(k), str) and m[k].strip() for k in ('speaker', 'title', 'coverage')), f'incomplete metadata: {lid}')
            require(isinstance(m['evidence'], list) and isinstance(m['claims'], list), f'evidence/claims must be lists: {lid}')
            ids = set()
            for e in m['evidence']:
                require(isinstance(e['id'], str) and e['id'] and e['id'] not in ids, f'duplicate/empty evidence {e["id"]}')
                ids.add(e['id']); local(e['path'])
                require(e['kind'] in ('audio', 'photo', 'document'), f'invalid evidence kind: {lid}')
                if e['kind'] == 'audio':
                    a,b,d = (e[k] for k in ('start','end','duration'))
                    require(all(type(x) in (int,float) and math.isfinite(x) for x in (a,b,d)), f'nonfinite/non-numeric audio time: {lid}')
                    require(0 <= a < b <= d + 0.01, f'invalid audio range {e["id"]}')
            claim_ids = set()
            for c in m['claims']:
                require(isinstance(c['id'], str) and c['id'] and c['id'] not in claim_ids, f'duplicate/empty claim {c["id"]}')
                claim_ids.add(c['id'])
                require(isinstance(c['text'], str) and c['text'].strip() and c['status'] in ('source_claim','editor_interpretation','proposed','unresolved'), f'invalid claim: {c["id"]}')
                require(isinstance(c['evidence_ids'], list) and set(c['evidence_ids']) <= ids, f'missing evidence {c["id"]}')
                if c['status'] == 'source_claim':
                    require(bool(c['evidence_ids']), f'unsupported source claim {c["id"]}')
        require(bool(lecture_ids), 'no lectures')
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        errors.append(str(exc) or type(exc).__name__)
    return errors

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('root'); args=p.parse_args()
    issues=validate(args.root)
    print(json.dumps({'ok':not issues,'errors':issues},ensure_ascii=False))
    raise SystemExit(bool(issues))
