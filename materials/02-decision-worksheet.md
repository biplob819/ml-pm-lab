# Decision worksheet

*Fill this in during class. For each decision, write your call **before** the poll results appear. My hat: ______*

---

### D0: What should we build first to fill the 200 calls?
Options: churn model · revenue model · both · a simple rule (no order in 60 days)

- My call and why (one line): ____________________________________________
- How we will know it worked (success measure): ______________________________
- **Class decision:** ____________ · Strongest objection: ______________________

---

### D1: Some rows have no customer ID. What do we do with them?
*Predict first: what share of rows have no customer ID?* ______ %

Options: drop them · fill with a guess · treat as one guest account · ask the data owner

- My call and why: ____________________________________________
- Actual share: ______ % · **Class decision:** ____________

---

### D2: What counts as "churned"?
*Predict first: what share of active accounts buy nothing in the next 90 days?* ______ %

Options: no purchase in 30 · 60 · 90 · 180 days

- My call and why: ____________________________________________
- What would make the label wrong for a wholesaler? ______________________________
- **Class decision:** ____________

---

### D3: One new feature lifts the score from 0.75 to 0.89. Ship it?
Options: yes, ship · no, something is wrong · need more tests first

- My call and why: ____________________________________________
- The question to ask of every feature: ______________________________
- **Class decision:** ____________

---

### D4: With 200 calls, which matters more: precision or recall?
*Predict first: will the model beat the "no order in 60 days" rule?* yes / no

- My call and why: ____________________________________________
- When would the other one matter more? ______________________________
- **Class decision:** ____________

---

### D5: Which 200 accounts do we call?
*Predict first: what share of churners' revenue will the 200 most-likely churners cover?* ______ %

Options: most likely to churn · highest revenue at risk · the simple rule · let account managers choose

| List | Churners in top 200 | Share of churner revenue covered |
| --- | --- | --- |
| Most likely to churn | | |
| Highest revenue at risk | | |
| Simple rule, biggest first | | |

- My call and why: ____________________________________________
- Which customers is the model weakest on, and what would we do for them? ______________
- **Class decision:** ____________

---

### D6: Finance wants next quarter's revenue. Which metric decides?
*Before the numbers: what pass mark would finance accept on the total?* ± ______ %

*Predict first: will the ML model beat "repeat last quarter"?* yes / no

| | ML model | Repeat last quarter | Predict zero |
| --- | --- | --- | --- |
| Error on the total | | | n/a |
| Error per account (MAE) | | | |

- My call and why: ____________________________________________
- **Class decision:** ____________ · Which forecast does finance use? ____________

---

### D7: Six months in production. What now?
*Predict first: which model drifts, churn or revenue?* ____________

- My call and why: ____________________________________________
- What would I watch every month, and at what threshold would I act? __________________
- **Class decision:** ____________

---

### At the end
- One decision I would make differently, and what would have to be true: ______________________________________
- One thing I will ask the next time someone shows me a model's score: ______________________________________
