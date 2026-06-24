# SOP-003: Picking — Wave-Based Order Picking

**Document type:** Standard Operating Procedure
**Functional area:** Picking
**Applies to:** Warehouse operators fulfilling customer orders via wave
picking

---

## 1. Purpose

This procedure describes how operators pick items for customer orders that
have been grouped into a picking wave by the system.

## 2. Prerequisites

- A picking wave must have been released by the Shift Supervisor.
- The operator must be assigned to a pick zone for the current shift.
- The operator's handheld must be set to "Pick Mode".

## 3. Procedure

1. From the handheld, select **"Start Pick Task"**. The system assigns the
   next pick task in the active wave for your zone, optimised for the
   shortest travel path within the zone.
2. The handheld displays:
   - the bin location to travel to,
   - the SKU and description,
   - the quantity to pick,
   - the destination (tote/cart slot number).
3. **Travel to the indicated bin** and **scan the bin location barcode** to
   confirm arrival.
4. **Scan the SKU barcode** on the item. The system verifies this matches the
   expected SKU for the task.
5. **Enter the picked quantity.** If it matches the required quantity, place
   the item(s) into the indicated tote/cart slot and scan the slot barcode to
   confirm placement.
6. The system assigns the next pick task automatically. Repeat steps 3–5
   until the wave is complete.
7. Once all tasks in the wave are complete, place the cart in the **Pack
   Staging** area and scan the cart barcode to hand off to the Goods Issue
   team (see SOP-004).

## 4. Handling Pick Exceptions

### 4.1 Item not found at the indicated bin

1. Select **"Item Not Found"** on the handheld.
2. The system prompts you to confirm: have you checked the bin thoroughly,
   including behind/under other stock?
3. If confirmed not found, the system flags the bin for a **short pick** and
   automatically creates a cycle count task for that bin (see SOP-005).
4. The system reassigns the pick task to the next available bin location for
   that SKU, if one exists. If no alternative bin exists, the order line is
   flagged as a **shortage** and routed to the Inventory Control team.

### 4.2 Quantity available is less than required

1. Pick the available quantity and enter it as the picked quantity.
2. Select **"Partial Pick — Insufficient Stock"** as the reason.
3. The system creates a shortage record for the remaining quantity and
   notifies Inventory Control. The order proceeds to packing with a partial
   line; the customer service team is notified separately by the system.

### 4.3 Damaged item found during picking

1. Do **not** pick the damaged item.
2. Select **"Damaged — Remove from Pick"**.
3. Scan the item to move it to the **Quality Hold** location.
4. The system attempts to source the quantity from an alternative bin, if
   available, following the same logic as Section 4.1.

## 5. Common Errors

| Error message | Meaning | Action |
|---|---|---|
| "Wave not released" | No active wave assigned to your zone | Contact Shift Supervisor to confirm wave release |
| "SKU mismatch" | Scanned item does not match the expected SKU | Do not place item in cart; re-check bin for correct SKU, or report as Item Not Found |
| "Cart slot full" | Destination slot already contains an item | Scan the cart barcode again to refresh slot assignment; if issue persists, request a new cart |

## 6. Related Documents

- SOP-004: Goods Issue — Order Packing and Dispatch
- SOP-005: Cycle Counting and Inventory Adjustment
