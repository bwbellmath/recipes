# LISP Format Documentation

## Overview

The LISP format represents recipes as S-expressions (symbolic expressions), making them:
- Easy to parse and manipulate programmatically
- Human-readable with proper indentation
- Naturally hierarchical (matching the tree structure of recipes)
- Composable (recipes can reference other recipes)

## Basic Structure

```lisp
(recipe "Recipe Name"
  :portions NUMBER
  :metadata (...)
  STEPS...)
```

## Core Elements

### Recipe

The top-level element that contains everything:

```lisp
(recipe "Pad Thai"
  :portions 8
  :category "Main Course"
  :cuisine "Thai"
  :difficulty "Medium"

  ; Recipe steps go here
  ...)
```

**Attributes:**
- `:portions` - Number of servings (required)
- `:category` - Recipe category (optional)
- `:cuisine` - Cuisine type (optional)
- `:difficulty` - Difficulty level (optional)
- `:prep-time` - Preparation time in minutes (optional)
- `:cook-time` - Cooking time in minutes (optional)
- `:source` - Source URL or reference (optional)

### Ingredient

A leaf node representing a raw ingredient:

```lisp
(ingredient "Flour"
  :amount 2.0
  :unit "cup"
  :grams 240
  :notes "All-purpose or bread flour")
```

**Attributes:**
- `:amount` - Numeric amount (required)
- `:unit` - Unit of measurement (required)
- `:grams` - Weight in grams for conversion (optional)
- `:notes` - Additional notes (optional)
- `:substitute` - Possible substitutes (optional)

### Step

An internal node representing a processing operation:

```lisp
(step "Mix together"
  :temperature "room temp"
  :duration "2 minutes"
  :equipment "bowl"

  ; Inputs (ingredients or other steps)
  (ingredient "Flour" :amount 2 :unit "cup")
  (ingredient "Salt" :amount 1 :unit "tsp"))
```

**Attributes:**
- `:temperature` - Temperature setting (optional)
- `:duration` - How long this step takes (optional)
- `:equipment` - Required equipment (optional)
- `:technique` - Cooking technique name (optional)
- `:notes` - Additional instructions (optional)

## Complete Example: Korean Pie Crust

```lisp
(recipe "Korean Pie Crust"
  :portions 2
  :category "Pastry"
  :prep-time 15
  :cook-time 65

  (step "Bake at 200C for 60-65 minutes"
    :temperature "200C"
    :duration "60-65 minutes"
    :equipment "oven"

    (step "Add Water till comes together"
      :technique "mixing"
      :notes "Add water gradually until dough forms"

      (step "Food Process till Sandy"
        :equipment "food processor"
        :notes "Process until mixture resembles sand"

        (ingredient "Pastry Flour" :amount 200 :unit "g")
        (ingredient "Salt" :amount 3 :unit "g")
        (ingredient "Sugar" :amount 30 :unit "g")
        (ingredient "Butter (Cold)" :amount 130 :unit "g"
          :notes "Cut into cubes"))

      (ingredient "Water (Cold)" :amount 35 :unit "g"))))
```

## Complete Example: Pad Thai

```lisp
(recipe "Pad Thai"
  :portions 8
  :category "Main Course"
  :cuisine "Thai"
  :difficulty "Medium"
  :prep-time 30
  :cook-time 15

  (step "Toss noodles in wok until sauce is absorbed"
    :equipment "wok"
    :heat "high"
    :duration "5-7 minutes"
    :notes "For softer noodles, add 2-4 tablespoons of water with sauce"

    (step "Soft-scramble eggs with aromatics"
      :heat "medium-high"

      (step "Fry aromatics until fragrant"
        :heat "medium-high"
        :duration "2-3 minutes"
        :notes "Garlic should be browning"

        (ingredient "Vegetable Oil (Canola)" :amount 4 :unit "tbsp")
        (ingredient "Garlic (Diced)" :amount 4 :unit "tbsp")
        (ingredient "Shallots (Sliced)" :amount 4 :unit "cloves")
        (ingredient "Green Onions/Chinese Chives" :amount 4 :unit "whole"))

      (ingredient "Thai Chiles" :amount 3 :unit "whole"
        :notes "Wait 1 minute after adding")
      (ingredient "Eggs (Beaten)" :amount 3 :unit "whole"))

    (step "Prepare sauce"
      :technique "simmering"
      :notes "Simmer until palm sugar is completely dissolved"

      (ingredient "Tamarind Paste" :amount 4 :unit "tbsp")
      (ingredient "Palm Sugar" :amount 6 :unit "tbsp")
      (ingredient "Fish Sauce" :amount 4 :unit "tbsp")
      (ingredient "Thai Chile Garlic Paste" :amount 3 :unit "tbsp"
        :brand "Sate King"))

    (step "Soak noodles"
      :duration "30 minutes"
      :notes "Drain and set aside before using"

      (ingredient "Dried Rice Noodles" :amount 6 :unit "oz")
      (ingredient "Warm Water" :amount 8 :unit "cup"))

    (ingredient "Bean Sprouts" :amount 2 :unit "cup")
    (ingredient "Protein" :amount 6 :unit "oz"
      :notes "Shrimp, chicken, or tofu")))
```

## Advanced Features

### Recipe References

Recipes can reference other recipes as sub-components:

```lisp
(recipe "Moon Cookie Sandwich"
  :portions 32

  (step "Sandwich with frosting"
    (recipe-ref "Moon Cookies (Oma)")
    (recipe-ref "Moon Cookie Frosting (Oma)")))
```

### Parallel Steps

Steps that can be done simultaneously:

```lisp
(parallel
  (step "Chop vegetables" ...)
  (step "Marinate protein" ...))
```

### Conditional Steps

Steps that depend on conditions:

```lisp
(conditional
  :if "using-fresh-noodles"
  (step "Skip soaking" ...)
  :else
  (step "Soak dried noodles for 30 minutes" ...))
```

### Timing Annotations

Mark critical timing points:

```lisp
(step "Add eggs to wok"
  :timing :after-previous
  :wait "1 minute"
  ...)
```

## Conversion Rules

### From Table Format

1. **Recipe Name** → `(recipe "Name" ...)`
2. **Portion** → `:portions N`
3. **Ingredient Row** → `(ingredient "Name" :amount X :unit "U")`
4. **Merged Cell** → `(step "Operation" ...)`
5. **Nested Merges** → Nested `(step ...)` expressions

### From JSON Tree

```json
{
  "name": "Recipe",
  "portion": 4,
  "ingredients": [...],
  "steps": [...]
}
```

Becomes:

```lisp
(recipe "Recipe"
  :portions 4
  ...)
```

Each step's `inputs` list determines nesting level.

### To Table Format

1. Count nesting depth → number of step columns
2. Flatten ingredients → rows
3. Map step nesting → merged cells
4. Preserve order → column sequence

## Utility Functions (Planned)

### Scale Recipe

```lisp
(scale-recipe "Pad Thai" :to-portions 16)
```

### Substitute Ingredient

```lisp
(substitute "Pad Thai"
  :replace "Tamarind Paste"
  :with "Lime Juice + Brown Sugar"
  :ratio 0.5)
```

### Generate Shopping List

```lisp
(shopping-list
  (recipe-ref "Pad Thai")
  (recipe-ref "Spring Rolls")
  :servings-per-recipe 8)
```

### Merge Recipes

```lisp
(combine-steps
  (recipe-ref "Pie Crust")
  (recipe-ref "Apple Filling")
  :result "Apple Pie")
```

## Comments

Standard LISP comments:

```lisp
; Single-line comment

(recipe "My Recipe"
  ; This is a note about the recipe
  :portions 4

  (step "Mix"
    (ingredient "Flour" :amount 2 :unit "cup"))) ; End-of-line comment
```

## Multi-line Strings

For longer notes:

```lisp
(recipe "Complex Recipe"
  :notes "This recipe requires careful attention to timing.
          Make sure to prepare all ingredients before starting.
          The sauce can be made up to 3 days in advance."
  ...)
```

## Best Practices

### Naming

- Use descriptive step names: "Mix dry ingredients" not "Mix"
- Be specific: "Bake at 350F for 20 minutes" not "Bake"
- Use consistent terminology

### Structure

- Indent nested elements by 2 spaces
- Align colons in attribute lists
- Group related ingredients in the same step
- Order steps chronologically

### Documentation

- Add `:notes` for important details
- Include `:technique` for cooking methods
- Specify `:equipment` when it matters
- Document `:substitute` options

### Attributes

- Required: `:amount`, `:unit` for ingredients
- Recommended: `:temperature`, `:duration` for cooking steps
- Optional: Everything else
- Custom: Add your own attributes as needed

## File Extension

Use `.lisp` or `.rcp` (for "recipe") as file extensions:
- `korean_pie_crust.lisp`
- `pad_thai.rcp`

## Parser Implementation (Planned)

The LISP parser will:
1. Read S-expressions
2. Build the recipe tree structure
3. Validate required attributes
4. Convert to internal JSON representation
5. Support macro expansion for common patterns

## Macro System (Future)

Define reusable patterns:

```lisp
(defmacro boil (ingredient amount unit &key duration)
  `(step ,(format "Boil ~a" ingredient)
     :duration ,duration
     (ingredient "Water" :amount 4 :unit "cup")
     (ingredient ,ingredient :amount ,amount :unit ,unit)))

; Usage:
(boil "Pasta" 8 "oz" :duration "8-10 minutes")
```

## Integration with Other Tools

### Org-mode (Emacs)

```org
* Korean Pie Crust
:PROPERTIES:
:PORTIONS: 2
:CATEGORY: Pastry
:END:

#+BEGIN_SRC lisp
(recipe "Korean Pie Crust" ...)
#+END_SRC
```

### Version Control

LISP format is plain text, perfect for:
- Git diffs showing recipe changes
- Merge conflicts resolution
- Collaborative recipe development

### Code Generation

Generate recipe variations:

```python
recipe = parse_lisp("pad_thai.lisp")
vegan_version = substitute_all(recipe, VEGAN_SUBS)
write_lisp(vegan_version, "pad_thai_vegan.lisp")
```

## Why LISP?

1. **Homoiconic**: Code is data, data is code - easy to manipulate
2. **Parentheses**: Explicitly show nesting structure
3. **Extensible**: Easy to add new features via macros
4. **Parseable**: Standard LISP parsers work out of the box
5. **Composable**: Recipes can reference and build on each other
6. **Historical**: Lisp is one of the oldest and most stable languages

## Future Enhancements

- Recipe composition algebra
- Constraint solving for ingredient substitutions
- Automatic timing scheduling
- Nutrition calculation from ingredient database
- Natural language generation from LISP recipes
- Interactive recipe IDE with REPL
