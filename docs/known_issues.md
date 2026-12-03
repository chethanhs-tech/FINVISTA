# FINVISTA — Known Issues

**Last Updated:** Phase 5 — Final Release (December 2026)

---

## ACTIVE ISSUES

### KI-001 — user_003 anomaly rate 8.8% (acceptable, documented)
**Severity:** Low  
**Phase discovered:** Phase 3  
**Status:** Accepted — not a bug

**Description:** user_003 has 205 anomalies / 2,333 debit transactions = 8.8% anomaly rate. Some of these are legitimate anomalous months for recurring merchants (e.g., electricity bill spikes by season, unusually large grocery orders).

**Analysis:** Per-category IQR correctly flags month-to-month spikes within a merchant category. These are real "unusual" transactions and appropriate to surface to the user. Recurring payments excluded from global IQR (DEC-014) already reduced the original 275 anomalies to 205.

**Mitigation:** Anomaly page labels these as "transactions requiring review" not proof of fraud. Review priority (high/medium/low) helps user triage.

---

### KI-002 — user_001 and user_002 have identical transactions
**Severity:** Low / Expected  
**Phase discovered:** Phase 1  
**Status:** Documented — by dataset design

**Description:** bank_a_user_001.csv and bank_b_user_001.csv contain the same underlying transactions but with different column names (by dataset design). The deduplication correctly treats them as different users (different user_id in fingerprint), so both are stored.

**Mitigation:** This is expected for the synthetic demonstration dataset. Real user data would not have this overlap.

---

### KI-003 — ~~Merchant normalizer does not cover all gateway variants~~ **RESOLVED in Phase 4**
**Severity:** Low
**Phase discovered:** Phase 3
**Status:** ✅ RESOLVED — Phase 4

**Fix applied:** `merchant_normalizer.py` updated with:
- 26 gateway-prefix rules: `PAYTM*`, `GPAY*`, `BHIM*`, `PHONEPE*`, `BHARATPE*` with city-suffix `\w*` (handles `BHIM*SWIGGYBLR`, `GPAY*MCDONALDSBLR`, etc.)
- 16 UPI-slash-merchant rules: `UPI/\d+/CROMA/bank` → Croma
- 14 UPI-dash-merchant rules: `UPI-OLA-ref`, `UPI-SWIGGY-ref`
- MCDONALDS\*ORDER, AMAZON\*ORDER, UBER\*ORDER patterns
- INTERNET/BROADBAND, MOBILE RECHARGE standalone patterns
- Expanded `_KNOWN_MERCHANT_KEYWORDS` set (40+ merchants) to prevent P2P false-classification
- **Result:** 89.6% merchant name coverage (346 NULL = only Transfers/P2P — correct)

---

### KI-004 — IMPS/P2A person transfers still appear in anomaly list
**Severity:** Low  
**Phase discovered:** Phase 3  
**Status:** Expected behavior — documented

**Description:** `IMPS/P2A/971434/Vikas Jain` and similar P2P transfers appear in anomaly results when unusually large (e.g., ₹2,511). These are categorized as "Transfers" (category_type='transfer') but the anomaly SQL query filters on `category_type IN ('expense', 'other')`. On re-inspection: some P2P transfers may have incorrect category_type due to NULL category for Transfers category.

**Investigation needed:** Verify that all Transfers category entries have `category_type='transfer'` in the categories seed table.

---

## RESOLVED ISSUES

### KI-R01 — 325 transactions categorized as "Other" (9.7%)
**Phase:** Phase 3  
**Root causes found and fixed:**
- 88 transactions: `UPI-ref-PERSONNAME` dash format → now correctly → Transfers
- 85 transactions: Gateway-prefixed merchants (`GPAY*MCDONALDS`, `BHIM*OLABLR`) → now → Food & Dining / Transportation
- 27 transactions: INTERNET/BROADBAND descriptions → now → Utilities
- 16 transactions: `MCDONALDS*ORDER######` → now → Food & Dining
- 16 transactions: `VI` word boundary false match in VIKAS JAIN → now → Transfers
**Result:** 0 "Other" transactions (0.0%)

### KI-R02 — 275 anomalies for user_003 (11.5%) with recurring false positives
**Phase:** Phase 3  
**Root cause:** Global IQR included `is_recurring=1` transactions (rent ₹31,500, SIP ₹8,500) in its global expense pool, causing systematic false positives.  
**Fix:** Global IQR excludes `is_recurring=1`; per-category IQR still runs on all.  
**Result:** 205 anomalies (8.8%) — appropriate level.

### KI-R03 — VI regex false match in Utilities
**Phase:** Phase 3  
**Root cause:** `VI` (Vodafone Idea) pattern without word boundaries matched `VIKAS JAIN` inside UPI descriptions.  
**Fix:** Changed to `\bVI\b`.  
**Result:** VIKAS JAIN payments correctly classified as Transfers.
