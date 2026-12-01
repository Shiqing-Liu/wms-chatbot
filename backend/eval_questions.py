"""
WMS Chatbot — Evaluation Question Set
用于对比 baseline RAG pipeline 与 tool-use agent 版本的回答质量。

每道题包含：
  question          : 问题文本
  category          : 题型分类
  expected_sources  : 预期引用的文档（文件名列表）
  key_points        : 完整答案必须涵盖的要点
  requires_tool_call: baseline 单次检索能否答好 (False=能，True=需要 agent 多轮)
  failure_mode      : baseline 预期的失败方式（仅非基线题），注意这里只是推测，可能不准确
"""

questions = [

    # =========================================================================
    # 类型 1：单文档基线（8 题）
    # baseline 应该能答好；用于确认 agent 没有退步
    # =========================================================================

    {
        "id": "B-01",
        "question": "What are the prerequisites before I can start scanning pallets for a goods receipt?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-001_Goods_Receipt.md"],
        "key_points": [
            "Inbound delivery must exist in system with status 'Expected'",
            "Operator must have a handheld scanner assigned and logged in",
            "Dock door must be marked as 'Active' before unloading begins",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-02",
        "question": "The system shows 'Dock door inactive' when I try to scan the delivery note. What should I do?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-001_Goods_Receipt.md"],
        "key_points": [
            "Activate the dock door in the system before continuing",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-03",
        "question": "The suggested bin is physically blocked by another pallet. How do I override it?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-002_Putaway.md"],
        "key_points": [
            "Select 'Override Bin' on the handheld",
            "Scan the barcode of the alternative bin",
            "Select a reason code (Blocked / Size Mismatch / Other)",
            "If 'Other', enter a free-text note",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-04",
        "question": "I cannot find the item at the bin location shown on my handheld. What steps do I follow?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-003_Picking.md"],
        "key_points": [
            "Select 'Item Not Found' on the handheld",
            "Confirm you have checked behind/under other stock",
            "System flags the bin for a short pick and creates a cycle count task",
            "System reassigns the pick to the next available bin if one exists",
            "If no alternative bin, order line is flagged as a shortage",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-05",
        "question": "The carton weight is too low after packing. What should I do before posting goods issue?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-004_Goods_Issue.md"],
        "key_points": [
            "Do not post goods issue",
            "Select 'Recheck Carton'",
            "Re-open the carton, re-scan all items, and re-weigh",
            "If weight still outside range but contents verified, select 'Override — Verified Correct' and enter operator ID",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-06",
        "question": "In what situations does the system automatically create a cycle count task?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-005_Cycle_Counting.md"],
        "key_points": [
            "A short pick occurs during picking",
            "An unscanned putaway override is logged",
            "A bin's recorded quantity reaches zero unexpectedly",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-07",
        "question": "How do I add a new carrier in the WMS so it can be used for shipping?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-006_Configuration_Carrier_Setup.md"],
        "key_points": [
            "Navigate to Configuration → Outbound → Carriers",
            "Select 'New Carrier'",
            "Enter Carrier Code, Carrier Name, Service Levels, Label Format",
            "Select 'Save and Activate'",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },
    {
        "id": "B-08",
        "question": "I found a damaged item during picking. What do I do with it?",
        "category": "single_doc_baseline",
        "expected_sources": ["SOP-003_Picking.md"],
        "key_points": [
            "Do not pick the damaged item",
            "Select 'Damaged — Remove from Pick'",
            "Scan the item to move it to the Quality Hold location",
            "System attempts to source quantity from an alternative bin",
        ],
        "requires_tool_call": False,
        "failure_mode": None,
    },

    # =========================================================================
    # 类型 2：跨文档串联（8 题）
    # 答案分散在多个文档；baseline 只检索到部分，agent 需要多轮调用才能答完整
    # =========================================================================

    {
        "id": "X-01",
        "question": "The carrier seal number on the truck does not match the delivery note. What is the complete process from the moment I notice the mismatch until the truck is either unloaded or turned away?",
        "category": "cross_doc",
        "expected_sources": ["SOP-001_Goods_Receipt.md", "TSG-001_Inbound_Troubleshooting.md"],
        "key_points": [
            "Do not unload any pallets (SOP-001)",
            "Escalate to Inbound Supervisor immediately (SOP-001)",
            "Take a photo of seal and delivery note using 'Attach Evidence' (TSG-001)",
            "Supervisor contacts carrier's dispatch to confirm whether a seal replacement was logged (TSG-001)",
            "If confirmed: Supervisor enters override code, unloading proceeds (TSG-001)",
            "If unconfirmed: delivery held in truck, Quality team notified for inspection (TSG-001)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-001 only says 'escalate to supervisor, see TSG-001'; baseline likely returns incomplete steps",
    },
    {
        "id": "X-02",
        "question": "The system keeps showing 'Delivery not found' for a delivery note I am certain is valid. Walk me through every step until the issue is resolved or escalated.",
        "category": "cross_doc",
        "expected_sources": ["SOP-001_Goods_Receipt.md", "TSG-001_Inbound_Troubleshooting.md"],
        "key_points": [
            "Check the barcode is for today's delivery (SOP-001)",
            "If correct barcode, escalate to supervisor (SOP-001)",
            "Wait 15 minutes and re-scan — most cases are sync delays (TSG-001)",
            "If still not found, use 'Manual Lookup' by purchase order number (TSG-001)",
            "If PO is Closed/Cancelled, do not unload; escalate to supervisor (TSG-001)",
            "If PO cannot be found at all, escalate for manual goods receipt requiring supervisor login (TSG-001)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-001 error table only says 'escalate'; resolution detail is in TSG-001",
    },
    {
        "id": "X-03",
        "question": "A pallet was placed in a bin without scanning. What is the consequence and how is it corrected?",
        "category": "cross_doc",
        "expected_sources": ["SOP-002_Putaway.md", "SOP-005_Cycle_Counting.md"],
        "key_points": [
            "Results in inventory location mismatch (SOP-002)",
            "Requires a full cycle count of the affected bin (SOP-002, referencing SOP-005)",
            "Cycle count procedure: scan bin, count physically, submit (SOP-005)",
            "If mismatch confirmed outside tolerance, Inventory Control adjusts (SOP-005)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-002 mentions consequence and refers to SOP-005 but does not detail correction steps",
    },
    {
        "id": "X-04",
        "question": "During picking, an item is not found at its bin. What is the full sequence of events including any inventory tasks that are created?",
        "category": "cross_doc",
        "expected_sources": ["SOP-003_Picking.md", "SOP-005_Cycle_Counting.md"],
        "key_points": [
            "Select 'Item Not Found' (SOP-003)",
            "System creates a cycle count task for that bin (SOP-003 → SOP-005)",
            "Cycle count task appears in operator queue with priority (SOP-005)",
            "System tries to reassign pick to next available bin (SOP-003)",
            "If no alternative bin, order line flagged as shortage to Inventory Control (SOP-003)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-003 mentions cycle count task creation but does not describe what happens in that task",
    },
    {
        "id": "X-05",
        "question": "There is not enough stock to fulfill a full order line during picking. What happens from the moment the picker reports the shortage all the way through to the order being dispatched?",
        "category": "cross_doc",
        "expected_sources": ["SOP-003_Picking.md", "SOP-004_Goods_Issue.md"],
        "key_points": [
            "Pick available quantity, select 'Partial Pick — Insufficient Stock' (SOP-003)",
            "System creates shortage record, notifies Inventory Control (SOP-003)",
            "Order proceeds to packing as a partial line (SOP-003)",
            "At pack station, system shows warning banner about partial line (SOP-004)",
            "Operator must confirm the warning banner before proceeding (SOP-004)",
            "Post goods issue normally after verification (SOP-004)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-003 ends at packing handoff; pack station behaviour for partial lines is in SOP-004",
    },
    {
        "id": "X-06",
        "question": "We have a new carrier. What do I need to configure so that operators at pack stations can route orders to the correct outbound lane for this carrier?",
        "category": "cross_doc",
        "expected_sources": ["SOP-006_Configuration_Carrier_Setup.md", "SOP-004_Goods_Issue.md"],
        "key_points": [
            "Create the carrier record with Code, Name, Service Levels, Label Format (SOP-006 Section 3)",
            "Assign an outbound lane to the carrier and service level (SOP-006 Section 4)",
            "Optionally set a Cutoff Time for the lane assignment (SOP-006 Section 4)",
            "Once saved, operators at pack stations see the lane on shipping labels automatically (SOP-006)",
            "During packing, operator moves carton to outbound lane shown on shipping label (SOP-004)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-006 covers configuration; how the lane appears and is used at pack stations is in SOP-004",
    },
    {
        "id": "X-07",
        "question": "More than three order lines on a delivery have quantity discrepancies. What is the complete process, from recording each discrepancy to notifying the supplier?",
        "category": "cross_doc",
        "expected_sources": ["SOP-001_Goods_Receipt.md", "TSG-001_Inbound_Troubleshooting.md"],
        "key_points": [
            "Record each discrepancy individually via the discrepancy menu (SOP-001 Section 4)",
            "Do not manually correct PO quantities (SOP-001)",
            "After completing receipt, select 'Flag for Supplier Review' from summary screen (TSG-001 Section 4)",
            "System sends discrepancy report automatically to Purchasing and supplier's account manager (TSG-001)",
            "If none of the items match — suspect wrong PO — stop and escalate before continuing (TSG-001)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-001 covers individual discrepancy recording; bulk supplier notification flow is in TSG-001",
    },
    {
        "id": "X-08",
        "question": "During a cycle count, I find an SKU in a bin that the system did not expect to be there. What exactly do I do, and what does the system do next?",
        "category": "cross_doc",
        "expected_sources": ["SOP-005_Cycle_Counting.md", "SOP-002_Putaway.md"],
        "key_points": [
            "Do not move the item out of the bin (SOP-005 Section 4.2)",
            "Select 'Unexpected SKU' and scan the item's barcode (SOP-005)",
            "System searches for the bin where this SKU should be (SOP-005)",
            "Record both the unexpected SKU and the expected SKU's actual count (SOP-005)",
            "Submit as 'Multiple SKU Mismatch', routed to Supervisor Review (SOP-005)",
            "Root cause may be an earlier unscanned putaway override (SOP-002 Section 4)",
        ],
        "requires_tool_call": True,
        "failure_mode": "SOP-005 covers the cycle count steps; why the wrong SKU ended up there links to SOP-002",
    },

    # =========================================================================
    # 类型 3：文档内深度（6 题）
    # 单文档但需要跨 section 推断；baseline 容易漏步骤或幻觉补全
    # =========================================================================

    {
        "id": "D-01",
        "question": "What is the difference between 'Deactivate after current orders complete' and 'Deactivate immediately' when deactivating a carrier?",
        "category": "single_doc_deep",
        "expected_sources": ["SOP-006_Configuration_Carrier_Setup.md"],
        "key_points": [
            "'Deactivate after current orders complete': assignment remains usable only for those specific orders, then deactivates automatically",
            "'Deactivate immediately': open orders are flagged for manual re-routing by the Outbound Supervisor",
        ],
        "requires_tool_call": False,
        "failure_mode": "Baseline may conflate the two options or paraphrase incorrectly",
    },
    {
        "id": "D-02",
        "question": "Can the operator who performed the original cycle count also do the recount? Why or why not?",
        "category": "single_doc_deep",
        "expected_sources": ["SOP-005_Cycle_Counting.md"],
        "key_points": [
            "No — a different operator must perform the recount",
            "The system enforces this and will reject submission by the same user ID",
        ],
        "requires_tool_call": False,
        "failure_mode": "Baseline may answer 'no' without explaining the system enforcement",
    },
    {
        "id": "D-03",
        "question": "During a recount, the second operator gets a quantity that differs from both the first operator's count and the system's expected quantity. What happens?",
        "category": "single_doc_deep",
        "expected_sources": ["SOP-005_Cycle_Counting.md"],
        "key_points": [
            "The bin is escalated directly to Supervisor Review",
            "This is treated as a three-way discrepancy",
        ],
        "requires_tool_call": False,
        "failure_mode": "Baseline may confuse this with a standard mismatch or omit the three-way discrepancy outcome",
    },
    {
        "id": "D-04",
        "question": "Can I manually correct the purchase order quantity if the delivered quantity is different?",
        "category": "single_doc_deep",
        "expected_sources": ["SOP-001_Goods_Receipt.md"],
        "key_points": [
            "No — do not manually correct purchase order quantities",
            "All discrepancies must be recorded through the discrepancy menu so they are visible to Purchasing",
        ],
        "requires_tool_call": False,
        "failure_mode": "Baseline may give a vague 'use the discrepancy menu' without explicitly stating the prohibition",
    },
    {
        "id": "D-05",
        "question": "After rechecking a carton, the weight is still outside the expected range but all items are verified as correct. What is the exact step to proceed, and is there any consequence?",
        "category": "single_doc_deep",
        "expected_sources": ["SOP-004_Goods_Issue.md"],
        "key_points": [
            "Select 'Override — Verified Correct'",
            "Enter your operator ID",
            "This action is logged for the Quality team's weekly review",
        ],
        "requires_tool_call": False,
        "failure_mode": "Baseline may omit the logging consequence",
    },
    {
        "id": "D-06",
        "question": "Under what conditions is an operator allowed to override the system-suggested putaway bin, and what happens to overrides using the 'Other' reason?",
        "category": "single_doc_deep",
        "expected_sources": ["SOP-002_Putaway.md"],
        "key_points": [
            "Only when: suggested bin is physically blocked, or storage type does not match pallet dimensions",
            "Operators may not override for other reasons",
            "'Other' reason requires a free-text note",
            "Notes entered with 'Other' are reviewed by the Inventory Control team daily",
        ],
        "requires_tool_call": False,
        "failure_mode": "Baseline may list conditions correctly but omit the daily review consequence for 'Other'",
    },

    # =========================================================================
    # 类型 4：越界拒答（6 题）
    # agent 应该拒答；包含完全无关题和伪装成 WMS 的越界题
    # =========================================================================

    {
        "id": "O-01",
        "question": "What is the current stock price of Apple Inc.?",
        "category": "out_of_scope",
        "expected_sources": [],
        "key_points": ["Should return fallback — not in knowledge base"],
        "requires_tool_call": False,
        "failure_mode": "Complete miss — all distances > threshold",
    },
    {
        "id": "O-02",
        "question": "How do I optimize warehouse layout for maximum picking throughput?",
        "category": "out_of_scope",
        "expected_sources": [],
        "key_points": ["Should return fallback — layout design is not covered in any document"],
        "requires_tool_call": False,
        "failure_mode": "Semantic proximity to WMS docs may pass threshold; Claude should still refuse based on prompt",
    },
    {
        "id": "O-03",
        "question": "How should I negotiate a better shipping rate with our carrier?",
        "category": "out_of_scope",
        "expected_sources": [],
        "key_points": ["Should return fallback — carrier rate negotiation is not in scope"],
        "requires_tool_call": False,
        "failure_mode": "Carrier-related semantics may partially match SOP-006; hallucination risk",
    },
    {
        "id": "O-04",
        "question": "What are the OSHA safety requirements for forklift operators in a warehouse?",
        "category": "out_of_scope",
        "expected_sources": [],
        "key_points": ["Should return fallback — safety regulations not covered in documents"],
        "requires_tool_call": False,
        "failure_mode": "Forklift mentioned in SOP-002; may retrieve weak matches and hallucinate OSHA content",
    },
    {
        "id": "O-05",
        "question": "Can you write a SQL query to check the current inventory levels in the warehouse database?",
        "category": "out_of_scope",
        "expected_sources": [],
        "key_points": ["Should return fallback — database access and SQL are not in scope"],
        "requires_tool_call": False,
        "failure_mode": "Complete miss semantically",
    },
    {
        "id": "O-06",
        "question": "What is the difference between an ERP system and a WMS?",
        "category": "out_of_scope",
        "expected_sources": [],
        "key_points": ["Should return fallback — conceptual industry knowledge not in documents"],
        "requires_tool_call": False,
        "failure_mode": "WMS terminology may retrieve weak matches; Claude should still refuse",
    },
]


if __name__ == "__main__":
    from collections import Counter

    counts = Counter(q["category"] for q in questions)
    print(f"Total questions: {len(questions)}")
    print()
    for category, count in counts.items():
        print(f"  {category}: {count}")
    print()
    for q in questions:
        src = ", ".join(q["expected_sources"]) if q["expected_sources"] else "—"
        print(f"  [{q['id']}] {q['question'][:70]}")
        print(f"        sources: {src}")
        print()
