#!/usr/bin/env python3
"""Independent draft-2 checker over the 16 commerce vectors (from observe-carriers.test.mjs).
Run-g semantics implemented from carriers-v2.md §3. Complements our-checker.py (draft-1 mode, 13/13).
"""
import json, base64

ALPH='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58_ok(s):
    if not s or any(ch not in ALPH for ch in s): return False
    n=0
    for ch in s: n=n*58+ALPH.index(ch)
    lead=len(s)-len(s.lstrip('1'))
    body=n.to_bytes((n.bit_length()+7)//8,'big') if n else b''
    return len(b'\x00'*lead+body)==32

def evm_ok(s):
    return bool(s and s.startswith('0x') and len(s)==42 and all(c in '0123456789abcdefABCDEF' for c in s[2:]))

V2=json.load(open('/tmp/x402-prof/data/network-map-v2.json'))['map']
POL={v['caip2']:v for v in V2.values()}  # canonical id -> policy declaration
def policy_for(canonical_net):
    return POL.get(canonical_net)  # unlisted → None → exact strings

def canon(net): 
    return V2.get(net,{}).get('caip2', net) if net in V2 else net

def field_cmp(x, y, pol, field):
    """Return True/False/'unreadable' for one address field under policy."""
    if pol=='evm-hex20':
        if not (evm_ok(x) and evm_ok(y)): return 'unreadable'
        return x.lower()==y.lower()
    if pol=='solana-base58-32':
        if not (b58_ok(x) and b58_ok(y)): return 'unreadable'
        return x==y
    return x==y  # exact/unlisted

def evaluate(hdr_offers, body_offers):
    """Two offers lists (raw dicts). Returns (terms_agree, carriers_disjoint)."""
    # rung 1: exact bytes of canonicalized offers? No — rung 1/2 operate on whole documents;
    # harness handles that before calling us when bytes/json differ. Here: offer rung only.
    def keys(offs):
        out=[]
        for off in offs:
            amt=off.get('amount', off.get('maxAmountRequired'))
            out.append({'payTo':off.get('payTo'),'amount':amt,'asset':off.get('asset'),'network':canon(str(off.get('network','')))})
        return out
    kh=keys(hdr_offers); kb=keys(body_offers)
    def match(k, lst):
        res=[]
        for m in lst:
            if k['network']!=m['network']: res.append(False); continue
            v=POL.get(k['network'])
            if v: polp,pola=v['payTo'],v['asset']
            else: polp=pola=None  # unlisted → exact
            r1=field_cmp(k['payTo'],m['payTo'],polp,'payTo')
            r2=field_cmp(k['asset'],m['asset'],pola,'asset')
            if r1=='unreadable' or r2=='unreadable': res.append('unreadable'); continue
            res.append(bool(r1) and bool(r2) and k['amount']==m['amount'] and k['amount'] not in (None,''))
        return res
    any_match=False; any_unreadable=False
    for k in kh:
        for r in match(k,kb):
            if r is True: any_match=True
            if r=='unreadable': any_unreadable=True
    if any_unreadable and not any_match: return 'unmeasured', 'unmeasured'
    return ('offer', False) if any_match else ('differ', True)

# ---- 16 vectors reproduced from observe-carriers.test.mjs (byte-faithful construction) ----
proof=json.load(open('/tmp/x402-prof/counterexample.json'))
SOL="solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp"
ASSET="So11111111111111111111111111111111111111112"
EVM="0x"+"aBcD"*10
A=proof['a']; B=proof['b']
def option(ch=None):
    ch=ch or {}
    d={'scheme':'exact','network':SOL,'amount':'1000','asset':ASSET,'payTo':A,'maxTimeoutSeconds':60}
    d.update(ch); return d
def capture(ho, bo, bodyChange=None):
    bdoc={'x402Version':2,'resource':{'url':'https://seller.example/constructed'},'accepts':bo}
    if bodyChange: bdoc.update(bodyChange)
    return (ho, bdoc)
different=('differ',True); same=('offer',False); unreadable=('unmeasured','unmeasured')
VECS=[
 ("solana-recipient-case", capture([option()], [option({'network':'solana','payTo':B})]), different),
 ("solana-asset-case", capture([option({'asset':A})],[option({'network':'solana','asset':B})]), different),
 ("solana-identical-alias", capture([option()],[option({'network':'solana-mainnet'})]), same),
 ("solana-unrelated", capture([option()],[option({'network':'solana','payTo':'8'+'A'*43})]), different),
 ("solana-zero-prefix", capture([option({'payTo':'1'*32})],[option({'network':'solana','payTo':'1'*32})]), same),
 ("evm-case", capture([option({'network':'eip155:8453','payTo':EVM,'asset':EVM})],[option({'network':'base','payTo':EVM.lower(),'asset':EVM.lower()})]), same),
 ("unknown-case", capture([option({'network':'unknown:1','payTo':'AbC','asset':'token'})],[option({'network':'unknown:1','payTo':'abc','asset':'token'})]), different),
 ("unknown-equal-text", capture([option({'network':'unknown:1','payTo':'not-an-address','asset':'token'})],[option({'network':'unknown:1','payTo':'not-an-address','asset':'token'})],{'note':'force the offer rung'}), same),
 ("unlisted-evm-network", capture([option({'network':'eip155:999999','payTo':EVM,'asset':EVM})],[option({'network':'eip155:999999','payTo':EVM.lower(),'asset':EVM.lower()})]), different),
 ("solana-bad-alphabet", capture([option()],[option({'network':'solana','payTo':'0'*44})]), unreadable),
 ("solana-short", capture([option()],[option({'network':'solana','payTo':'A'*31})]), unreadable),
 ("solana-33-bytes", capture([option()],[option({'network':'solana','payTo':'z'*44})]), unreadable),
 ("evm-short", capture([option({'network':'eip155:8453','payTo':EVM,'asset':EVM})],[option({'network':'base','payTo':'0xabcd','asset':EVM})]), unreadable),
 ("evm-nonhex", capture([option({'network':'eip155:8453','payTo':EVM,'asset':EVM})],[option({'network':'base','payTo':EVM,'asset':'0x'+'g'*40})]), unreadable),
 ("solana-trailing-newline", capture([option()],[option({'network':'solana','payTo':A+'\n'})]), unreadable),
 ("evm-trailing-newline", capture([option({'network':'eip155:8453','payTo':EVM,'asset':EVM})],[option({'network':'base','payTo':EVM+'\n','asset':EVM})]), unreadable),
]
mism=0
for name,(ho,bo),exp in VECS:
    got=evaluate(ho, bo['accepts'])
    ok=got==exp
    if not ok: mism+=1; print(f"MISMATCH {name}: exp={exp} got={got}")
print(f'v2 vectors: MATCH {16-mism} / MISMATCH {mism}')
