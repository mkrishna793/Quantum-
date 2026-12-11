# Quantum compilation solutions

Completed three-track submissions and standalone compiled circuits for the Google Quantum AI Verifiable Quantum Circuit Compilation competition.

| Solution | Recorded local score vs Google | Build |
|---|---:|---|
| `trium-bt` | 32.73528× | Balanced-ternary chemistry gate factoring and native compaction |
| `trium-joint` | 32.73372× | Chemistry factorization and unrestricted XOR loader rebuild |
| `trium-refitted` | 32.20301× | Chemistry factorization refit with unrestricted XOR loader |
| `trium-dqi-routing` | 33.63181× | DQI scratch routing with the earlier chemistry loader |
| `trium-dqi-decoder` | 33.58069× | DQI decoder with the earlier chemistry loader |
| `trium-dqi-candidate` | 30.17448× | Earlier DQI build |
| `depth-optimized` | See circuit archive | Earlier depth-optimized build |

The latest Trium build passed official Kickmix verification and 950,820 additional chemistry dirty-input checks. The earlier chemistry loader used by the routing and decoder portfolios has a separate limitation on arbitrary initial word values. Those two scores remain the recorded official-verifier results. The portfolio target is 40×.

## Restore a submission

With Python 3.11 or newer, run from the cloned repository:

```sh
python3 restore_solution.py --list
python3 restore_solution.py trium-bt
```

The helper writes `restored/trium-bt.zip` and its matching receipt. The latest solution is restored byte for byte. Historical archives share identical circuit members with other builds. Their members are verified by SHA-256, and the helper records the rebuilt ZIP hash in its receipt.

`circuits/` contains the standalone compact fusion circuit and the Trium DQI multiplier and classical-output circuits. `receipts/` contains the original verification receipts. Some portfolios use upstream circuits alongside local changes. Attribution is in [CREDITS.json](CREDITS.json).
