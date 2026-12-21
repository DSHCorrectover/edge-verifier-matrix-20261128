#!/usr/bin/env python3
"""Independent draft-1/draft-2 carrier-rung reducer (v2, after first-round gap analysis).
Rungs per spec: exact document bytes -> JSON value equality -> offer-key comparison
with per-network address policy. Scope: security-core rung semantics.
"""
import json, base64

ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58len(s):
    try:
        n=0
        for ch in s: n=n*58+ALPH.index(ch)
        lead=len(s)-len(s.lstrip('1'))
        body=n.to_bytes((n.bit_length()+7)//8,'big') if n else b''
        return len(b'\x00'*lead+body)
    except Exception: return -1

def evm_ok(s):
    return bool(s and s.startswith('0x') and len(s)==42 and all(c in '0123456789abcdefABCDEF' for c in s[2:]))

def load_map(path):
    m=json.load(open(path))
    assert m['version']=='network-map/v1'
    return {k:v['caip2'] for k,v in m['map'].items()}

MAP=load_map('/tmp/x402-prof/data/network-map-v1.json')
def canon_net(net): return MAP.get(net, net)

def raw_doc(o, source):
    src=o.get(source) or {}
    if not src.get('observed') or src.get('value') is None: return None
    v=src['value']
    if source=='header':
        try: return base64.b64decode(v, validate=True).decode('utf-8')
        except Exception: return None
    return v

def parse(doc):
    try: d=json.loads(doc)
    except Exception: return None
    acc=d.get('accepts')
    return acc if isinstance(acc,list) else None

def offer_key(off):
    amt = off.get('amount', off.get('maxAmountRequired'))  # v2 name, then v1 name
    return {'payTo':off.get('payTo'), 'amount':amt, 'asset':off.get('asset'),
            'network':canon_net(str(off.get('network','')))}

MODE='draft1'  # draft1: ascii-lower payTo/asset unconditionally (historical run semantics); draft2: per-network policy

def key_cmp(a, b):
    """Returns True/False/'unreadable'."""
    if a['network']!=b['network']: return False
    if any(a.get(k) in (None,'') for k in ('payTo','amount','asset')): return 'unreadable'
    if any(b.get(k) in (None,'') for k in ('payTo','amount','asset')): return 'unreadable'
    if MODE=='draft1':
        r1=a['payTo'].lower()==b['payTo'].lower()
        r2=a['asset'].lower()==b['asset'].lower()
    else:
        pol = 'evm' if a['network'].startswith('eip155:') else ('sol' if a['network'].startswith('solana:') else 'exact')
        def cmp(x,y):
            if pol=='evm':
                if not (evm_ok(x) and evm_ok(y)): return 'unreadable'
                return x.lower()==y.lower()
            return x==y  # solana-base58-32 and exact: case-sensitive
        r1=cmp(a['payTo'],b['payTo']); r2=cmp(a['asset'],b['asset'])
        if r1=='unreadable' or r2=='unreadable': return 'unreadable'
    if a['amount']!=b['amount']: return False
    return bool(r1) and bool(r2)

def match_set(kh, kb):
    """Return (all_h_matched, all_b_matched) under key_cmp."""
    h_ok=all(any(key_cmp(k,b)==True for b in kb) for k in kh)
    b_ok=all(any(key_cmp(b,k)==True for k in kh) for b in kb)
    return h_ok, b_ok

def classify(kh, kb):
    """carrier_mismatch from key lists."""
    h_ok, b_ok = match_set(kh, kb)
    common=any(key_cmp(k,b)==True for k in kh for b in kb)
    if not common: return 'disjoint'
    # label = which side holds MORE keys (header ⊇ body => header_superset)
    if len(kh)>len(kb) and b_ok: return 'header_superset'
    if len(kb)>len(kh) and h_ok: return 'header_subset'
    if not h_ok and not b_ok: return 'partial_overlap'
    return None  # equal sets

def evaluate(o):
    hraw=raw_doc(o,'header'); braw=raw_doc(o,'body')
    h=parse(hraw) if hraw else None
    b=parse(braw) if braw else None
    res={'terms_agree':None,'carrier_mismatch':None,'carriers_disjoint':None}
    have_h=h is not None and len(h)>0
    have_b=b is not None and len(b)>0
    if not have_h and not have_b:
        res['terms_agree']='none_or_unreadable'; return res
    if have_h != have_b:
        res['terms_agree']='one_sided'; return res
    # rung 1: exact document bytes
    if hraw==braw:
        res['terms_agree']='bytes'; res['carrier_mismatch']=None; res['carriers_disjoint']=False
        return res
    # rung 2: JSON value equality (whole documents)
    try:
        if json.loads(hraw)==json.loads(braw):
            res['terms_agree']='json'; res['carrier_mismatch']=None; res['carriers_disjoint']=False
            return res
    except Exception: pass
    # rung 3: offer-key comparison
    kh=[offer_key(x) for x in h]; kb=[offer_key(x) for x in b]
    h_ok, b_ok = match_set(kh, kb)
    common=h_ok and b_ok  # offer verdict requires EQUAL key sets (bidirectional)
    res['carriers_disjoint']= not (h_ok or b_ok or any(key_cmp(k,y)==True for k in kh for y in kb))
    res['carrier_mismatch']= classify(kh,kb)
    res['terms_agree']= 'offer' if common else 'differ'
    return res

if __name__=='__main__':
    obs=json.load(open('/tmp/x402-prof/data/observations.json'))
    match=mismatch=skip=0; details=[]
    for o in obs:
        e=o['expect']
        if e['terms_agree'] in ('bytes','json','offer','differ'):
            r=evaluate(o)
            ok=(r['terms_agree']==e['terms_agree'] and
                r['carrier_mismatch']==e['carrier_mismatch'] and
                r['carriers_disjoint']==e['carriers_disjoint'])
            if ok: match+=1
            else:
                mismatch+=1
                details.append((o['name'], f"exp={e['terms_agree']}/{e['carrier_mismatch']}/{e['carriers_disjoint']}", f"got={r['terms_agree']}/{r['carrier_mismatch']}/{r['carriers_disjoint']}"))
        else: skip+=1
    print(f'MATCH {match} / MISMATCH {mismatch} / out-of-scope {skip}')
    for d in details: print(' MISMATCH', d)
