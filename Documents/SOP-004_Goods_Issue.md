# SOP-004: Goods Issue — Order Packing and Dispatch

**Document type:** Standard Operating Procedure
**Functional area:** Goods Issue
**Applies to:** Warehouse operators packing and dispatching completed orders

---

## 1. Purpose

This procedure describes how to pack picked orders, verify contents, and post
the goods issue to dispatch the order from the warehouse.

## 2. Prerequisites

- The order's cart must have arrived in the Pack Staging area with all pick
  tasks completed (see SOP-003).
- The operator must be logged into a pack station with an active scanner and
  label printer.

## 3. Procedure

1. **Scan the cart barcode** at the pack station. The system displays the
   full order: all SKUs, quantities, and any flagged shortages or partial
   lines.
2. **Scan each item** as it is removed from the cart and placed into the
   shipping carton. The system checks off each item against the order list.
3. If the order contains a **partial line** (see SOP-003 Section 4.2), the
   system displays a warning banner: "Order contains partial line — verify
   customer notification status before dispatch." Confirm the banner is
   visible before proceeding; do not dismiss without reading.
4. Once all available items are scanned, select **"Pack Complete"**.
5. The system generates a **shipping label** and a **packing slip**. Print
   both and affix the shipping label to the carton, and insert the packing
   slip inside.
6. **Weigh the carton** on the integrated scale. Enter the weight if not
   captured automatically. The system compares the weight against an expected
   weight range based on order contents; if outside the expected range, a
   discrepancy warning is shown (see Section 4).
7. Move the carton to the **Outbound Lane** corresponding to the carrier
   shown on the shipping label.
8. Select **"Post Goods Issue"**. The system updates inventory (stock is
   deducted), closes the order, and generates the dispatch confirmation.

## 4. Handling Weight Discrepancies

If the scanned weight falls outside the expected range:

- **Weight too low:** possible missing item. Select "Recheck Carton" — do not
  post goods issue. Re-open the carton, re-scan all items, and re-weigh.
- **Weight too high:** possible extra/incorrect item included, or incorrect
  carton size used. Select "Recheck Carton" and verify contents against the
  packing slip.
- If after rechecking the weight is still outside range but contents are
  verified correct, select **"Override — Verified Correct"** and enter your
  operator ID. This is logged for the Quality team's weekly review.

## 5. Common Errors

| Error message | Meaning | Action |
|---|---|---|
| "Cart not found" | Scanned cart barcode does not match an active order | Confirm this is the correct cart for your pack station; check with Picking team if barcode is damaged |
| "Item already scanned" | This item barcode was scanned twice for the same order | Remove the duplicate scan; verify only one physical unit was placed in the carton |
| "Carrier lane mismatch" | Carton placed in a lane for a different carrier than the shipping label | Move carton to the correct lane shown on the label before posting goods issue |

## 6. Related Documents

- SOP-003: Picking — Wave-Based Order Picking
- SOP-006: Configuration — Carrier and Shipping Lane Setup
