# SOP-006: Configuration — Carrier and Shipping Lane Setup

**Document type:** Standard Operating Procedure
**Functional area:** Configuration
**Applies to:** Warehouse System Administrators configuring outbound carrier
and lane assignments

---

## 1. Purpose

This procedure describes how to configure a new carrier and assign outbound
lanes for that carrier in the WMS, so that Goods Issue (see SOP-004) can
correctly route packed orders.

## 2. Prerequisites

- The operator must have **Administrator** role access to the Configuration
  module.
- Carrier account details (carrier code, service levels, label format) must
  be provided by the Logistics/Transport team before configuration begins.

## 3. Procedure: Adding a New Carrier

1. Navigate to **Configuration → Outbound → Carriers**.
2. Select **"New Carrier"**.
3. Enter the following required fields:
   - **Carrier Code** — short unique identifier (e.g. `DHL-EXP`). Once saved,
     this code cannot be changed; only deactivated and re-created.
   - **Carrier Name** — display name shown to operators.
   - **Service Levels** — add one or more service levels (e.g. "Standard",
     "Express"). Each service level can later be mapped to different shipping
     lanes.
   - **Label Format** — select from the supported label templates (ZPL or
     PDF). This determines how shipping labels print at pack stations.
4. Select **"Save and Activate"**. The carrier is now available for lane
   assignment.

## 4. Procedure: Assigning Outbound Lanes

1. Navigate to **Configuration → Outbound → Lane Assignments**.
2. Select **"New Assignment"**.
3. Choose the **Carrier** and **Service Level** created in Section 3.
4. Choose an available **Physical Lane** from the dropdown. Lanes already
   assigned to another carrier/service level combination are shown greyed
   out.
5. Optionally, set a **Cutoff Time**. After this time, orders for this
   carrier/service level are automatically routed to the next day's wave
   instead of the current day's outbound lane.
6. Select **"Save"**. The assignment becomes active immediately — operators
   at pack stations will now see this lane on shipping labels for matching
   orders.

## 5. Deactivating a Carrier or Lane Assignment

Deactivation should be used instead of deletion in almost all cases, to
preserve historical order data.

1. Navigate to the carrier or lane assignment record.
2. Select **"Deactivate"**.
3. The system checks for any **open orders** currently assigned to this
   carrier/lane. If open orders exist:
   - The system displays a warning listing the affected order IDs.
   - You may choose **"Deactivate after current orders complete"** (the
     assignment remains usable only for those specific orders, then
     deactivates automatically), or
   - **"Deactivate immediately"** (open orders are flagged for manual
     re-routing by the Outbound Supervisor).
4. Confirm deactivation. A deactivated carrier/lane no longer appears in new
   lane assignment dropdowns but remains visible in historical reports.

## 6. Common Errors

| Error message | Meaning | Action |
|---|---|---|
| "Carrier code already exists" | The code entered is already in use (including deactivated carriers) | Choose a different code, or reactivate the existing carrier record instead |
| "Lane already assigned" | The selected physical lane is already mapped to another active carrier/service level | Choose a different lane, or deactivate the existing assignment first (Section 5) |
| "Cannot deactivate — open orders exist" appears even after choosing immediate deactivation | A small number of orders entered the system during the deactivation process | Re-run deactivation; if the message persists, escalate to System Administrator on duty |

## 7. Related Documents

- SOP-004: Goods Issue — Order Packing and Dispatch
