# Discovery call – Kenari Mobile × Seavoice

**Date:** 15 December 2026
**Format:** Video call, 45 minutes (condensed)
**Note:** Kenari Mobile is a fictional telco. All names and figures are made up.

**Attendees**
- Ehui Chong – Agent Product Manager, Seavoice
- Farah Aziz – Head of Retention, Kenari Mobile
- Daniel Lim – Contact Centre Operations Manager, Kenari Mobile
- Priya Ramasamy – Compliance Lead, Kenari Mobile

---

**Ehui:** Thanks for making time. To start, what problem are you trying to solve?

**Farah:** Every month around 18,000 postpaid contracts reach the end of their term. Our agents call customers the month before to offer a new contract, but we only reach about a third of them. The rest roll onto month-to-month and many port out to a competitor within six months.

**Ehui:** So the main goal is to recontract more of them before the term ends?

**Farah:** Yes. Recontract first. If they're using most of their data every month, upsell them to the next plan up. But keeping the customer matters more than the upsell. I'd rather keep someone on the same plan than lose them by pushing.

**Ehui:** Which plans are we talking about?

**Farah:** Three. Kenari 58 is RM58 a month with 40GB. Kenari 88 is RM88 with 100GB. Kenari 128 is RM128 with unlimited data. All prices include SST. The upsell rule is simple: if their average data use over the last three months is above 80% of their allowance, offer the next plan up.

**Ehui:** What does success look like in numbers?

**Farah:** Our agents convert about 22% of the people they reach. If the bot reaches everyone and converts 15%, we'd be very happy. We'll also watch handover rate and complaints.

**Daniel:** And call length. Our agents average six minutes on these calls. I'd want the bot under four.

**Ehui:** Tell me about the customers.

**Daniel:** Mostly Klang Valley and Penang, all ages. Many switch between English and Malay in the same sentence. Lots of Manglish – "can or not", "so expensive one lah". Some prefer Mandarin or Tamil, but phase one is English and Malay only. Anyone who wants Mandarin or Tamil goes to a human.

**Ehui:** How should the bot sound?

**Farah:** Friendly and local but professional. Not a hard seller – more like a helpful person at one of our stores. Our agents are called Kenari Care, so the bot can be "Aina from Kenari Care". Short sentences. Never read long terms and conditions out loud.

**Ehui:** Walk me through a good call.

**Daniel:** Greet the customer, say it's Aina, a virtual assistant from Kenari Care, and that the call is recorded. Check it's the right person. Tell them their contract ends on a certain date and they're eligible for an offer. Give one offer, not five. If they're interested, confirm the details and tell them we'll send an SMS with a link to accept. The bot never signs them up on the call. If they're not interested, find out why and try one counter-offer. Then close politely.

**Ehui:** How do you verify identity?

**Priya:** Full name plus the last four digits of their IC number. Until that's done the bot can't mention the plan, the price or the contract date. If they fail twice, end the call politely and flag the account.

**Ehui:** What objections do your agents hear most?

**Farah:** Five come up all the time.
1. "Too expensive." We can offer the same plan with a 10% loyalty discount for 12 months.
2. "I'm happy with what I have." Remind them that out of contract they lose their RM10 monthly loyalty rebate. Recontracting on the same plan keeps it.
3. "Another telco gives more data." The bot must never criticise competitors. It can offer our data bonus: an extra 20GB a month for six months.
4. "I'm busy, call me later." Offer a callback time and log it.
5. "Is this a scam?" Very common in Malaysia now. The bot must never ask for passwords, OTPs or bank details. It should tell them they can check by calling the hotline on their bill or looking in the Kenari app.

**Ehui:** What data would the bot have before the call?

**Daniel:** From our CRM: customer name, preferred language, current plan and monthly fee, contract end date, average monthly data use for the last three months, eligible offers, last four digits of their IC, a do-not-call flag and whether they have an open complaint.

**Priya:** If the do-not-call flag is set, the call must not happen at all.

**Ehui:** When should the bot hand over to a human?

**Daniel:** If they ask for a human – straight away, no arguing. If they stay angry or abusive after one attempt to calm them down. If they want to cancel or port out. If they have an open complaint or raise a billing dispute. If they want Mandarin or Tamil. And if they sound vulnerable – for example elderly and confused, or they mention money problems.

**Ehui:** What happens at handover?

**Daniel:** A warm transfer to the retention queue with a short summary: who the customer is, whether they're verified, what was offered and why we're handing over. If the queue is closed, book a callback.

**Ehui:** Priya, any other compliance rules?

**Priya:** A few. Under our internal policy we only call between 9am and 8pm, Monday to Saturday, and never on public holidays. Personal data falls under the PDPA, so the bot only uses the data it needs and never reads the IC number back. Prices are always quoted including SST. No promises outside the offer – for example, the bot can't promise free roaming. If the customer says "don't call me again", the bot confirms it and we set the do-not-call flag. And every call starts with the virtual assistant disclosure and the recording notice.

**Ehui:** Last question. What worries you most?

**Farah:** Two things. The bot sounding pushy and damaging our brand. And the bot inventing an offer we don't have.

**Daniel:** For me it's time to go live. Our last vendor took three months to build one flow, and every script change was a ticket.

**Ehui:** That's really helpful. I'll turn this into a bot spec and send it back for sign-off this week.

---

**Open questions**
- Full offer table for every plan (Farah to send)
- How callbacks get booked in the CRM (Daniel)
- Whether Mandarin is in phase two (Farah)