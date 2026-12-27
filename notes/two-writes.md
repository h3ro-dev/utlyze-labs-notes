Our website used to create a record for a new visitor, ask the database what it just wrote, set the visit count to one, then ask the database to read that record back a second time.

We knew it was their first visit. We’d just created the visitor.

We moved that number into the first write. We also stopped looking for an open visit for a person whose identity we’d created a moment ago. By the time we finished, the site needed two trips to the database to answer a first visit. It used to need ten.

[Step through the ten calls and see which two we kept.](https://www.utlyze.com/labs/workshop)

## The return trip

A visitor and a visit are two different records. When someone comes back, we look up the visitor and find the session they left open. We update each record. That takes four calls.

A repeat visit used to take less work than a first one. Now it takes twice as much. We still need to know who came back and which session to continue.

Here’s what we saw in our test.

| Request | Before | September change | December check |
| --- | ---: | ---: | ---: |
| New visitor | 10 | 2 | 2 |
| Same visitor, open session | 8 | 4 | 4 |

Each number counts the statements the server waited for before it answered. We kept the visitor’s privacy choice the same both times. If somebody withdraws consent, the server can have more work to do before it answers.

## Where the clock came from

We ran three versions of our server on one computer. Each started with an empty test database. We sent a first request, took the cookie from the reply and sent it right back. The test checked the stored records and made sure the second answer pointed to the same visit.

We tried all six orders of the three versions. The statement counts were the same each time. The database substitute added 60 milliseconds to every call.

That last sentence matters. Multiply eight fewer calls by 60 milliseconds and you get 480 milliseconds. We chose the 60. To tell you how much faster the page felt to visitors, we’d need a separate measurement in their browsers.

[Read the 36 responses and count the operations.](https://github.com/h3ro-dev/utlyze-labs-notes/tree/main/press/2026-12-26-workshop)

## Try it with a group

Give somebody the old sequence and ask them to cross out the calls they don’t need. Then send the same person back to the site. Which calls would they put back?

[Print the four sheets](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Workshop.pdf) or [take the exercises offline](https://github.com/h3ro-dev/utlyze-labs-notes/releases/download/2026.12.26-measured/Utlyze-Labs-Workshop.zip). The second exercise asks [which notes an AI agent should keep](https://huggingface.co/spaces/Cryptojim/which-note). One filter got 19 more answers right overall. Look for the four useful notes it lost along the way.
