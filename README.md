# BatchSeal

Anchor medical-device batch-record hashes on Stellar. The record stays local;
only its SHA-256 goes on-chain as a memo-hash, so anyone can re-hash the
record and compare with the ledger entry to verify integrity and timestamp —
zero privacy leakage (the chain holds only hashes).

Built for custom-made devices (e.g. clear aligners, orthotic insoles) where
each batch is one patient-specific unit and records (material lot, equipment,
process parameters, QC result) must be provably unaltered across contract
manufacturing partners.

## Run
```
python3 batchseal.py                 # offline self-test
pip install stellar-sdk              # signing only
STELLAR_SECRET_KEY=<testnet secret> python3 batchseal.py anchor
python3 batchseal.py verify <tx_hash>
```
Never commit secret keys; read them from the environment only.

## Testnet evidence (synthetic demo records, 2026-12-22)
Account: `GA3A3GI7XWI5S3VBHBG6WDA6QRJB3R4AP6OUADRP4OW7DRHM5PDGC5T3`
- DEMO-2026-001 tx `72e167ea2ec9ad60cd3bbad18276eda26bff6682e80babd359d44cc42a762139` — verify match=true
- DEMO-2026-002 tx `f641c6f29bd4a6aea305931c6e1c1f677a3881bfa87ce8941bd55ac634ef3ed3` — verify match=true
- DEMO-2026-003 tx `b1e47c11290adf5a18eec916b60829f2fb60462f9f3ba80f06b567c6feec8aa3` — verify match=true

Full records/hashes: `testnet-evidence.json`. All demo data is synthetic.

## Disclosure
Created with AI assistance (Muse, Meta) under the author's direction;
the author selected, edited, and takes responsibility for the final work.
