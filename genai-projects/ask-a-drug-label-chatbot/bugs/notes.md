# Bugs we hit

## Bug 1: Two drugs in the question, only one label read

**Asked:** `which one is for pain, metformin or ibuprofen?`
**Got:** `The label does not say.` with only the metformin source link.

**Why:** `return label` was inside the loop, so the function ended at the first match.

```python
# broken
for label in labels:
    if label["drug_query"] in question.lower():
        return label
return None
```

```python
# fixed
found = []
for label in labels:
    if label["drug_query"] in question.lower():
        found.append(label)
return found
```

The main loop then asks the model about each label in `found`, one at a time.

## Bug 2: Real source, wrong answer

**Asked:** `what is the generic name for advil?`
**Got:** `The generic name for Advil is naproxen.` with the ibuprofen source link.
**Truth:** Advil is ibuprofen. Naproxen is a different drug.

**Why:** the brand name was changed inside `find_labels()`. A change to a variable inside a
function stays inside that function. The right label was found, but the model still got the word
"advil" and guessed.

```python
# fixed: in the while loop, before both steps
question = use_generic_names(question)
print("Model sees:", question)
found = find_labels(question)
```

**After the fix:** `The generic name for ibuprofen is not mentioned in the label text.`

This fixes the name problem, not every guess. A source link shows which label was opened, not that
the answer came from it.
