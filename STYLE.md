# Writing style for the Time logger documentation

Follow these rules for every sentence you write or change in `docs/`. They describe how the documentation is written, so a new sentence reads like the existing ones.

## Voice

- Address the reader as "you". Write "You can delete an entry", not "It is possible to delete an entry" or "The user can delete an entry".
- The person does the action. Objects, fields and screens do not act or need things. Write "When you click **Add entry**, the entry is added to the list", not "The button adds the entry" or "The form needs a date".
- Write plain, precise words. Do not use marketing language such as "seamless", "robust", "powerful", "easily", "simply", "leverage", "empower" or "unlock".
- Do not hedge. Do not use "should", "would", "might" or "may" in instructions. Use "must" for a requirement and "we recommend" for a suggestion.
- Do not use contractions. Write "cannot", "does not", "is not".
- Keep sentences short. One sentence, one fact.

## Punctuation and spelling

- Never use an em dash (—). Use a comma, a colon, parentheses or two sentences instead.
- Do not use a slash for "and" or "or". Write the word.
- Write "drop-down list", not "dropdown".

## Headings

- A heading names its subject and stops. Write "Deleting an entry", not "Deleting an entry: how to remove a task you logged by mistake".
- Do not start a heading with "The", and do not write a heading as a question.
- Do not add an FAQ section. Put each answer in the section where the reader looks for it.

## Procedures

- Number the steps when there are two or more. A single step is a plain sentence, not a numbered list.
- Write each step as an instruction: "Click **Add entry**."
- After the steps, state the result in one sentence.

## UI names and tables

- Write the names of UI elements in bold, exactly as they appear on the screen: **Add entry**, **Hours**.
- Only mention UI elements that the reader can see.
- Column headings in tables are bold. A table of fields or settings has the columns **Field** and **Description**.

## Scope of a change

- Change only what the code change affects. Do not rewrite sentences that are still correct.
- If a change adds a field, add it to the procedure and to the field table on the same page.
- Do not describe the change as new. Write how the product works now, not how it differs from an earlier version.
