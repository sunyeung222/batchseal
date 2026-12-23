"""BatchSeal: anchor medical-device batch-record hashes on Stellar.

Record stays local; only its SHA-256 goes on-chain as a memo-hash, so anyone
can re-hash the record and compare with the ledger entry to verify integrity
and timestamp. Stdlib only for hashing/verification/Horizon reads; signing
uses stellar-sdk if installed (optional), otherwise prints instructions.
Never put secret keys in this file or the repo — read from env.
"""
import hashlib, json, os, sys, urllib.request

HORIZON = os.environ.get("STELLAR_HORIZON", "https://horizon-testnet.stellar.org")

def canonical(record: dict) -> bytes:
    return json.dumps(record, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode()

def record_hash(record: dict) -> str:
    return hashlib.sha256(canonical(record)).hexdigest()

def horizon_get(path):
    with urllib.request.urlopen(HORIZON + path, timeout=20) as r:
        return json.loads(r.read())

def fetch_tx_memo(tx_hash: str):
    tx = horizon_get(f"/transactions/{tx_hash}")
    return tx.get("memo_type"), tx.get("memo"), tx.get("created_at")

def verify(record: dict, tx_hash: str) -> dict:
    memo_type, memo, created = fetch_tx_memo(tx_hash)
    h = record_hash(record)
    # Horizon returns memo-hash as base64 of the 32 raw bytes
    import base64
    onchain = base64.b64decode(memo).hex() if memo_type == "hash" and memo else None
    return {"record_hash": h, "onchain_hash": onchain,
            "match": onchain == h, "anchored_at": created}

def anchor(record: dict):
    """Build+submit a memo-hash self-payment. Requires stellar-sdk + env key."""
    secret = os.environ.get("STELLAR_SECRET_KEY")
    if not secret:
        raise SystemExit("Set STELLAR_SECRET_KEY (testnet) in env; never commit it.")
    try:
        from stellar_sdk import Asset, HashMemo, Keypair, Network, Server, TransactionBuilder
    except ImportError:
        raise SystemExit("pip install stellar-sdk  (signing dependency, optional)")
    kp = Keypair.from_secret(secret)
    server = Server(HORIZON)
    acct = server.load_account(kp.public_key)
    tx = (TransactionBuilder(acct, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
          .append_payment_op(kp.public_key, Asset.native(), "0.0000001")
          .add_memo(HashMemo(bytes.fromhex(record_hash(record))))
          .set_timeout(60).build())
    tx.sign(kp)
    resp = server.submit_transaction(tx)
    return resp["hash"]

SAMPLE = {"batch_id": "DEMO-2026-001", "product": "clear aligner (synthetic demo)",
          "material_lot": "TPU-DEMO-01", "process": "thermoforming",
          "qc": {"thickness_mm": 0.75, "result": "pass"}, "synthetic": True}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "anchor":
        print(anchor(SAMPLE))
    elif len(sys.argv) > 2 and sys.argv[1] == "verify":
        print(json.dumps(verify(SAMPLE, sys.argv[2]), indent=2))
    else:  # offline self-test
        h1 = record_hash(SAMPLE)
        assert h1 == record_hash(dict(reversed(list(SAMPLE.items())))), "canonical unstable"
        tampered = json.loads(json.dumps(SAMPLE)); tampered["qc"]["thickness_mm"] = 0.50
        assert record_hash(tampered) != h1, "tamper not detected"
        print("SELFTEST PASS sample_hash=" + h1)
