# Workshop prompts for the live receipt

Use your assigned receipt number in place of `<RECEIPT_NUMBER>`. Start with a Copilot chat
connected to the workshop data. Ask both questions in that same conversation.

## Before you receive the shipment

```text
Has Chicago recorded warehouse receipt <RECEIPT_NUMBER> yet? Check the receiving log for that exact receipt number.
```

Expect no receipt for this number. Then click **Receive shipment** in the lab.

## After you receive it

```text
Check Chicago’s receiving log again for <RECEIPT_NUMBER>. What came in, how many arrived, and what are the confirmation code and received time? Give me the timestamp in ISO 8601 UTC so I can submit it to the lab.
```

Expect a receipt for 180 Fabrikam MedBook 14 Clinical laptops. Submit the confirmation code
and timestamp that Copilot found to the lab.

## Optional quote follow-up

```text
If we use the laptops on that receipt for Willow Bend, can we cover their 500-laptop order? Show me the stock we already have, the quantity on this receipt, and the projected total.
```

Expect 320 available plus 180 on the assigned receipt, for 500 projected for this quote.
