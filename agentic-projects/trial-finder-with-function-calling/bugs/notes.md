# Bugs found while building

## 1. A trial that is not in Hyderabad

**What happened:** a search for Hyderabad returned 12 trials. For one of them, NCT07513168, none of the listed cities was Hyderabad, and its title says "Pakistani Adults".

**Why:** the location search matches words across the location details, not only the city.

**Fix:** collect the countries of the sites whose city matches, then skip the trial if India is not among them.

```python
if country not in countries:
    continue
```

**Result:** 12 trials became 11.

## 2. Trials for people without the disease

**What happened:** the question said "I have type 2 diabetes". The agent listed NCT07321886 and NCT07784725, whose titles say "Without Type 2 Diabetes".

**Why:** the search matched the words "type 2 diabetes", and the model repeated "without" and did not notice the conflict.

**Fix:** check the title in Python, and keep trials open to people "with or without" the disease.

```python
if "without " + condition.lower() in text and "with or without" not in text:
    continue
```

**Result:** 11 trials became 9.

## Safety stop

When no trial is found, the program prints a message and ends. The model is not asked to answer from an empty list.
