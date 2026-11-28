# Testing KaziLens

1. Start the backend, then open http://localhost:8000/api/status. Expect `"llm": true` and `"live_search": true`. If either is false, check `backend/.env` (no quotes or spaces around keys) and restart.
2. Start the frontend and run each case below. Answer the questions from what the advert says.

| # | Advert text | Expect |
|---|---|---|
| 1 | "Earn KES 3,000 daily liking videos. Pay 500 to activate your account. Withdraw from USD 100." | Stop and verify |
| 2 | "Refer 5 friends and earn 2,000 each. Register with USD 2. Minimum withdrawal USD 100." | Stop and verify |
| 3 | "Send your M-Pesa PIN to confirm your job." | Stop and verify (credentials) |
| 4 | "Data entry job, KES 25,000 a month, contract provided, no fees, interview at our Nairobi office." | Not enough information or No red flags |
| 5 | "Overseas job in Dubai, pay agency fee KES 80,000." | Be careful or Stop; guidance should list NEA |
| 6 | Paste any advert containing a real phone number | Number must not appear in the AI explanation |

Check that the results page shows "Check it yourself" links and that "More detail" lists AI facts and sources.
Run `pytest -q` in `backend/`. Add the real cases you collect to this file as your evaluation set.
