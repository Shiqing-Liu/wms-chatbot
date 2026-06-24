# TSG-001: Troubleshooting — Inbound Discrepancies and Escalation

**Document type:** Troubleshooting Guide
**Functional area:** Goods Receipt
**Applies to:** Warehouse operators and Inbound Supervisors handling
exceptions during receiving

---

## 1. Purpose

This guide covers escalation paths and resolution steps for problems
encountered during Goods Receipt (see SOP-001) that cannot be resolved by the
receiving operator alone.

## 2. Symptom: Carrier seal number does not match delivery note

**Possible causes:**
- The delivery was opened or tampered with in transit.
- A data entry error on the delivery note.
- The carrier replaced the seal during a multi-stop route (common for LTL
  shipments).

**Resolution:**
1. Do not unload any pallets.
2. Take a photo of the seal and the delivery note using the handheld camera
   function (select "Attach Evidence" from the discrepancy menu).
3. Notify the Inbound Supervisor immediately. The Supervisor will contact the
   carrier's dispatch office to confirm whether a seal replacement was
   logged.
4. If the carrier confirms a logged seal replacement, the Supervisor enters
   an override code and unloading may proceed.
5. If unconfirmed, the delivery is held in the truck at the dock and the
   Quality team is notified for inspection before unloading.

## 3. Symptom: System repeatedly shows "Delivery not found" for a valid
delivery note

**Possible causes:**
- The purchase order has not yet been transmitted from the Purchasing system
  (sync delay, typically resolves within 30 minutes).
- The delivery note barcode is for a different warehouse location.
- The purchase order was cancelled or closed before the delivery arrived.

**Resolution:**
1. Wait 15 minutes and re-scan — most cases are sync delays.
2. If still not found, manually search by purchase order number using the
   "Manual Lookup" option on the handheld.
3. If the purchase order is found but shows status "Closed" or "Cancelled",
   do not unload. Escalate to the Inbound Supervisor, who will contact
   Purchasing to confirm whether the order should be reopened or the
   delivery refused.
4. If the purchase order cannot be found at all after manual lookup,
   escalate to the Inbound Supervisor for a manual goods receipt (requires
   supervisor login).

## 4. Symptom: Large number of quantity discrepancies on a single delivery
(more than 3 lines)

**Possible causes:**
- Supplier packing error affecting the whole shipment.
- Incorrect purchase order was used for this delivery (wrong PO attached).

**Resolution:**
1. Continue scanning and recording each discrepancy individually as per
   SOP-001 Section 4 — do not skip lines.
2. After completing the receipt, select **"Flag for Supplier Review"** from
   the summary screen. This generates a discrepancy report that is sent
   automatically to the Purchasing team and the supplier's account manager.
3. If you suspect the wrong purchase order was used entirely (e.g. none of
   the items on the pallet match any expected line), stop and escalate to
   the Inbound Supervisor before continuing — do not record discrepancies
   line-by-line in this case, as it may indicate the delivery belongs to a
   different warehouse.

## 5. Escalation Contacts

| Issue type | Escalate to | Response time |
|---|---|---|
| Seal/tamper concerns | Inbound Supervisor | Immediate |
| Purchase order sync issues | Inbound Supervisor → Purchasing | Within 30 min |
| Suspected wrong delivery | Inbound Supervisor | Immediate |
| Damaged goods over 10% of pallet | Quality Team | Within 1 hour |

## 6. Related Documents

- SOP-001: Goods Receipt — Standard Inbound Delivery
