# SOP-001: Goods Receipt — Standard Inbound Delivery

**Document type:** Standard Operating Procedure
**Functional area:** Goods Receipt
**Applies to:** Warehouse operators receiving inbound deliveries via the dock door

---

## 1. Purpose

This procedure describes the steps for receiving goods from an inbound
delivery, verifying the shipment against the purchase order, and posting the
goods receipt in the WMS.

## 2. Prerequisites

- The inbound delivery must already exist in the system with status "Expected".
- The operator must have a handheld scanner assigned and logged into their
  user account.
- The dock door must be marked as "Active" in the system before unloading
  begins.

## 3. Procedure

1. **Scan the delivery note barcode** at the dock door terminal. The system
   displays the expected delivery details: supplier, purchase order number,
   and expected line items.
2. **Verify the carrier seal number** against the number printed on the
   delivery note. If the seal number does not match, do not proceed — escalate
   to the Inbound Supervisor immediately (see TSG-001 for escalation steps).
3. **Unload pallets one at a time.** For each pallet:
   - Scan the pallet's LPN (License Plate Number) label.
   - The system displays the expected SKU and quantity for that LPN.
   - Visually confirm the SKU matches the label.
   - Enter the actual received quantity. If it matches the expected
     quantity, the system shows a green confirmation. If it does not match,
     the system shows a quantity discrepancy warning (see Section 4).
4. **Move the pallet to the designated staging lane** indicated on the
   handheld screen (e.g. "Staging Lane B3").
5. Repeat steps 3–4 for all pallets on the delivery.
6. Once all pallets are scanned, select **"Complete Goods Receipt"** on the
   handheld. The system posts the goods receipt and updates inventory.
7. Print the goods receipt confirmation slip and attach it to the physical
   delivery note for filing.

## 4. Handling Quantity Discrepancies

If the scanned quantity does not match the expected quantity:

- **Received quantity is lower:** select "Under-delivery" from the discrepancy
  menu. Enter the actual quantity. The system creates a short-shipment
  notification for the Purchasing team automatically.
- **Received quantity is higher:** select "Over-delivery". Enter the actual
  quantity. The pallet is still staged normally; Purchasing will review the
  surplus.
- **Damaged goods:** select "Damage" and enter the damaged quantity
  separately from the good quantity. Damaged units are routed to the Quality
  Hold area, not the staging lane.

Do not manually correct purchase order quantities. All discrepancies must be
recorded through the discrepancy menu so they are visible to Purchasing.

## 5. Common Errors

| Error message | Meaning | Action |
|---|---|---|
| "Delivery not found" | The delivery note barcode does not match any expected delivery | Check the barcode is for today's delivery; if correct, escalate to supervisor |
| "LPN already received" | This pallet was already scanned under this delivery | Do not scan again; check if a duplicate label was printed |
| "Dock door inactive" | The dock door has not been activated for receiving | Activate the dock door in the system before continuing |

## 6. Related Documents

- SOP-002: Putaway — Standard Storage Assignment
- TSG-001: Troubleshooting — Inbound Discrepancies and Escalation
