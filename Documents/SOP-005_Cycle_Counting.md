# SOP-005: Cycle Counting and Inventory Adjustment

**Document type:** Standard Operating Procedure
**Functional area:** Inventory Management
**Applies to:** Warehouse operators performing scheduled and ad-hoc cycle
counts

---

## 1. Purpose

This procedure describes how to perform a cycle count of a storage bin and
how the system handles the resulting inventory adjustment.

## 2. When Cycle Counts Are Triggered

Cycle counts can be created in three ways:

1. **Scheduled counts** — the system generates a daily list of bins to count
   based on a rotating schedule (each bin is counted at least every 90 days).
2. **System-generated counts** — automatically created when:
   - a "short pick" occurs during Picking (see SOP-003 Section 4.1),
   - an unscanned putaway override is logged (see SOP-002 Section 4),
   - a bin's recorded quantity reaches zero unexpectedly.
3. **Ad-hoc counts** — requested manually by a Supervisor, e.g. after a
   reported discrepancy.

## 3. Procedure

1. From the handheld main menu, select **"Cycle Count Tasks"**. The system
   displays your assigned bins for today, ordered by priority (system-
   generated counts appear first).
2. **Travel to the bin** and **scan the bin location barcode** to open the
   count task.
3. The handheld shows the system's **expected contents**: SKU(s) and
   quantity currently recorded for this bin.

   > **Note:** Do not let the expected quantity influence your count. Count
   > what is physically present first, then enter it.

4. **Physically count** all items in the bin.
5. **Scan each distinct SKU** present in the bin and enter the counted
   quantity for each.
6. If the bin is **empty**, select "Bin Empty — Confirm" instead of scanning
   an SKU.
7. Submit the count. The system compares your count to the expected
   quantity:
   - **Match:** the count task closes automatically, no further action.
   - **Mismatch:** see Section 4.

## 4. Handling Count Mismatches

| Mismatch size | System behaviour | Operator action |
|---|---|---|
| Within tolerance (±2% of expected quantity, minimum ±1 unit) | Auto-adjusted; logged for weekly review | None — proceed to next task |
| Outside tolerance, single SKU | Flagged for **Recount** | A second operator must recount the same bin within the shift |
| Outside tolerance, multiple SKUs or wrong SKU found entirely | Flagged for **Supervisor Review** | Do not proceed with adjustment; notify Inventory Control Supervisor |

### 4.1 Recount Process

1. The recount task appears in the queue marked "Recount — Priority".
2. A **different operator** than the original counter must perform it
   (the system enforces this and will reject submission by the same user ID).
3. If the recount matches the original count (not the system's expected
   value), the inventory is adjusted to match the count, and a discrepancy
   report is generated automatically for Inventory Control.
4. If the recount also differs from the first count, the bin is escalated
   directly to Supervisor Review — three-way discrepancy.

### 4.2 Wrong SKU Found in Bin

If a SKU is found that the system does not expect in this bin at all:

1. Do **not** move the item out of the bin.
2. Select **"Unexpected SKU"** and scan the item's barcode.
3. The system searches for which bin this SKU *should* be in, based on its
   last known location.
4. Record both: the unexpected SKU found here, and the expected SKU's actual
   count (if present). Submit as a "Multiple SKU Mismatch" — this routes
   automatically to Supervisor Review per the table above.

## 5. Common Errors

| Error message | Meaning | Action |
|---|---|---|
| "Count task expired" | The count was not completed within its allowed window (4 hours) | Task is automatically returned to the queue; restart from step 2 |
| "Recount by same operator not allowed" | You are trying to recount a bin you originally counted | Assign the recount to a different operator |
| "SKU not in catalogue" | Scanned barcode does not match any known SKU | Do not guess — select "Unknown Item" and notify Supervisor; item may need to be added to the catalogue |

## 6. Related Documents

- SOP-002: Putaway — Standard Storage Assignment
- SOP-003: Picking — Wave-Based Order Picking
