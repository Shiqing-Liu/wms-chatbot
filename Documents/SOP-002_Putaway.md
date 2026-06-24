# SOP-002: Putaway — Standard Storage Assignment

**Document type:** Standard Operating Procedure
**Functional area:** Putaway
**Applies to:** Warehouse operators moving received pallets from staging to
storage locations

---

## 1. Purpose

This procedure describes how to move pallets from the staging area into their
assigned storage bins, using system-directed putaway.

## 2. Prerequisites

- The pallet must have completed Goods Receipt (see SOP-001) and be located
  in a staging lane.
- The operator must be assigned a forklift or pallet jack with a mounted
  scanner.

## 3. Procedure

1. **Scan the LPN** of the pallet in the staging lane. The system calculates
   a suggested storage bin based on:
   - the storage type assigned to the SKU's product group,
   - available capacity in bins of that storage type,
   - proximity to the staging lane (to minimise travel distance).
2. The handheld displays the **suggested bin location** (e.g.
   "Bin A-12-03-02") and the storage type (e.g. "Bulk Storage — Pallet").
3. **Transport the pallet** to the indicated bin location.
4. **Scan the bin location barcode** on arrival to confirm you are at the
   correct bin.
5. **Scan the LPN again** to confirm the pallet is being placed in this bin.
6. The system updates the inventory record: the pallet's stock is now
   associated with the new bin location and is available for picking.

## 4. Overriding the Suggested Bin

Operators may override the system's suggested bin only in the following
cases:

- The suggested bin is **physically blocked** (e.g. damaged racking, another
  pallet incorrectly placed there).
- The suggested bin's storage type does not match the pallet's actual
  dimensions (e.g. an oversized pallet suggested for a narrow-aisle bin).

To override:

1. Select **"Override Bin"** on the handheld.
2. Scan the barcode of the alternative bin you are placing the pallet in.
3. Select a reason code from the list (Blocked / Size Mismatch / Other).
4. If "Other" is selected, enter a free-text note. This note is reviewed by
   the Inventory Control team daily.

Do not place a pallet in a bin without scanning it. Unscanned placements
result in **inventory location mismatches**, which require a full cycle
count of the affected bin to resolve (see SOP-005).

## 5. Storage Type Reference

| Storage Type | Used for | Bin naming format |
|---|---|---|
| Bulk Storage — Pallet | Standard full pallets | A-XX-XX-XX |
| Narrow Aisle — Case | Mixed-SKU case picking | B-XX-XX-XX |
| High-Value Cage | Electronics, controlled items | C-XX-XX (caged) |
| Bulk Floor | Oversized / non-conveyable items | F-XX (floor zone) |

## 6. Common Errors

| Error message | Meaning | Action |
|---|---|---|
| "No suitable bin found" | No bin of the required storage type has capacity | Escalate to Inventory Control; pallet may need temporary floor storage |
| "Bin location mismatch" | Scanned bin does not match the suggested or overridden bin | Re-scan the correct bin; if the label is unreadable, request a reprint |
| "Pallet already putaway" | This LPN has already been assigned a storage location | Check physical location matches system; do not re-scan |

## 7. Related Documents

- SOP-001: Goods Receipt — Standard Inbound Delivery
- SOP-005: Cycle Counting and Inventory Adjustment
