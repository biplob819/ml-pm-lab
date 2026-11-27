# Pre-read: who should Customer Success call?

*Hands-on ML lab, Module 3. About 10 minutes to read before class.*

## The situation

A wholesaler sells to other businesses and bills them each time they buy, much like usage-based SaaS billing. It has thousands of business accounts. **Customer Success can make 200 calls a month.** Some accounts are about to stop buying, and a call might keep them.

**The question for tomorrow: which 200 accounts should we call?**

We will build two models live with Claude Code:
- a **churn classifier**: will this account stop buying in the next 90 days?
- a **revenue regressor**: how much will it spend in the next 90 days?

Then we combine them to choose the calls.

**Data:** UCI Online Retail II, a real UK online wholesaler, December 2009 to December 2011, about a million line items. Amounts are in pounds.

## Your role: you make the product decisions

The build is a **graph of steps**. Some steps are code that Claude Code writes. Others are **product decisions** that you make, such as how we define "churned" and which list we call. Claude Code literally cannot start the next build step until the decision above it is recorded. You will see it refuse.

At each decision:
1. you see the evidence;
2. you vote in a poll;
3. you argue your case in one line in chat;
4. the instructor, as product manager, makes the call out loud and records it, with the strongest objection and who raised it.

### Pick a hat before class

Keep it all session and start every chat message with it.

| Hat | You care about |
| --- | --- |
| **[CS]** Customer Success lead | Your team's time. Wasted calls hurt. |
| **[FIN]** Finance lead | Revenue protected, and a forecast you can plan on. |
| **[DATA]** Data and risk owner | Data quality, information leaking from the future, fairness across customer groups. |
| **[PM]** Product lead | The decision itself, and the trade-off between all of the above. |

## Six terms you will need

- **Baseline:** a simple rule, such as "no order in 60 days means churn". Every model must beat one, or it is not worth running.
- **Label:** the definition of the answer the model learns, such as "churned = no purchase in N days". Change the label and you change the model.
- **Leakage:** a feature that uses information you would not have on the day you predict. It makes a model look brilliant in testing and fail in real life.
- **AUC:** the chance that the model ranks a random churner above a random non-churner. 0.5 is a coin toss; 1.0 is perfect.
- **Precision and recall:**
  - Precision: of the accounts we call, how many were really leaving (wasted calls).
  - Recall: of all the accounts leaving, how many we reached (missed customers).
- **MAE and error on the total:**
  - MAE: the typical miss per account, in pounds.
  - Error on the total: how far off the sum is, which is what finance plans on.

## Bring

- Your hat.
- The decision worksheet (`02-decision-worksheet.md`), printed or open.
- One question you would ask before trusting a model's prediction about your own customers.
