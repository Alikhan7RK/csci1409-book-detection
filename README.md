# csci1409-book-detection
CSCI1409 Final Project (Option B): fine-tuned YOLO book detector tested on my own phone photos

## Labeling rules — class `book` (id 0)

### What counts as a book
| Counts ✅ | Does not count ❌ |
|---|---|
| Hardcover and paperback books | Loose sheets of paper |
| Textbooks, dictionaries | Folders, binders, files |
| Notebooks / copybooks with a cover | Phones, tablets, e-readers |
| Open books | Pictures of books (posters, screens, covers printed on bags) |

Reason: a notebook and a book look the same to a camera, so I cannot reliably separate them in a photo.

### How to draw a box
1. **Tight box** around the *visible* part of the book only. Do not guess where hidden parts are.
2. **Open book** → one box around both pages and the cover.
3. **Book in a hand** → box the book only, not the hand. No faces in the photo.
4. **Stack of books** → one box per book, if its top and bottom edges are visible.
   If you cannot see where one book ends, box only the books you can separate,
   and write the file name in `unclear_cases.md`.

### When to skip a book (no box)
- Less than **30%** of the book is visible.
- It is so small or blurry that you cannot recognise it as a book at 100% zoom.

### Empty photos (no target object)
- **15–20 photos with no book anywhere**, including the background and the image edges.
- Places: corridors, canteen, empty desks, stairs.
- They have an empty label file. They test **false boxes**.

### Unclear cases
Decide using the rules above. If a rule does not cover the case:
choose, write the file name + decision + reason in `unclear_cases.md`,
and use the same decision for all similar cases.

### Examples
| Image | What is labeled | Why |
|---|---|---|
| `examples/desk.jpg` | 4 books, 1 notebook | all > 30% visible |
| `examples/stack.jpg` | 3 of 5 books | 2 thin books cannot be separated |
| `examples/empty_corridor.jpg` | nothing | empty photo |