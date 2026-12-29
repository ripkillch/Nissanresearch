# 2017 Nissan Frontier D40 & Titan A61 — ECU / CAN / BCM research

Sourced technical research on the engine control, CAN bus and body control electronics of two
2017 Nissan vehicles, written to be usable by someone doing reverse engineering, diagnostics
or module repair.

- **Frontier D40, VQ40DE 4.0L V6** — `docs/2017-frontier-vq40de-ecu.md`, plus the CAN companion
  `docs/2017-frontier-vq40de-can-addresses.md` and `docs/2017-frontier-d40-bcm-connections.md`
- **Titan A61, VK56VD 5.6L V8** (half-ton and Titan XD) — `docs/2017-titan-vk56-ecu.md`, plus the
  CAN companion `docs/2017-titan-vk56-can-protocols.md` and `docs/2017-titan-a61-bcm-connections.md`

## Tooling

`tools/can_diff/` — a stdlib-only Python tool that normalises a CAN capture from SavvyCAN,
candump, PCAN, CARBUS or BUSMASTER to integer identifiers, then characterises it and diffs it
against a reference set. It exists mainly because **the 2017 Frontier reference log writes its
identifiers in decimal while everything else writes hex**, so a naive comparison mismatches
every ID and reports nonsense. See `tools/can_diff/README.md` for usage.

Quick start:

```
python3 tools/can_diff/can_diff.py your_capture.csv --expect frontier
python3 tools/can_diff/can_diff.py your_capture.csv --window 0x284:4-5
python3 tools/can_diff/can_diff.py a.csv --diff b.csv
```

## Corrections on record

The Titan documents were wrong twice about the CAN topology and both errors are left visible in the
text rather than quietly rewritten. The short version: **a gasoline VK56VD Titan has one CAN bus and
no gateway module**; the CAN gateway belongs to the Cummins diesel. The error survived a first
correction because the schematic being read was the diesel diagram. The tell is that the FSM
publishes two CAN specification charts — Chart A for the Cummins (types 1-22, with a `CAN gateway`
row) and Chart B for the VK56VD (types 23-34, with no such row).

The Frontier CAN document carries a similar record: its identifier table was originally read as hex
from a decimal log, and two claims about `0x0284`'s speed fields were published and then withdrawn.
Both are documented in place, with the reasoning, because a reader who remembers an earlier version
should be able to find out why it changed.

The Frontier ECM report also carries a correction: **IPDM E/R and the combination meter both require
NATS registration on replacement**, per the FSM's own maintenance warning, which contradicts an
earlier claim that IPDM was not an immobilizer participant.

## How to read these documents

Every substantive claim is tagged **`[H]`** high, **`[M]`** medium, **`[L]`** low confidence.
"Unverified" means no public source was found and nothing was guessed. Part numbers, connector
terminal numbers and algorithms are stated only where a source states them.

Each report has a numbered source list where every entry says what it supports, and an explicit
gaps section recording what could not be established and why. The negatives are deliberate: a
well-documented "nobody has published this" is treated as a finding, not an omission.

## Platform warning

The 2017 Titan family is **two different trucks** that share a cab and a badge. The half-ton Titan
and the Titan XD share almost no chassis components, and both carry model code **A61** — so the
code does not distinguish them. The XD was also sold with a Cummins diesel whose electronics come
from a different supplier entirely. Titan documents label every finding `[HT]` (half-ton), `[XD]`
or `[BOTH]`.

## Safety and legality

This is reverse-engineering and repair documentation. Nothing here is an instruction for defeating
an immobilizer or for taking a vehicle that is not yours. Where a procedure touches security
material, the legitimate access path is named and physical-access requirements are flagged.

## Internal notes

`internal/` holds working research, the sweep reports and the summary documents.
