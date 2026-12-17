# Unclear labeling cases (test set)

Decisions made while labeling, following the rules in README.md.

| File | Case | Decision | Reason |
|---|---|---|---|
| test_001.jpg | white folder/sheets at the left of the shelf | not boxed | loose sheets / folder are not books |
| test_001.jpg | leaning books | straight box around each whole book, boxes overlap | YOLO uses straight boxes |
| test_016.jpg | diagonal stack of 6 books | one box per book, boxes overlap a lot | all ends visible |
| test_017.jpg | books cut by the top-left edge | boxed only books with ≥30% visible | 30% rule |
| test_018.jpg | extreme close-up, all spines cut by the frame | boxed the visible part of each book | visible-part rule |
| test_019.jpg | very dark photo | boxed the 6 books that are still recognisable | recognisable at 100% zoom |
| test_068.jpg | school copybooks (Қалың дәптер etc.) | boxed | notebooks/copybooks with a cover count |
| test_083.jpg | back cover of a 12-page copybook | boxed | a cover counts; thickness does not matter |
| test_090.jpg | three open books overlapping | one box per book (visible part) | each ≥30% visible |
| test_097.jpg | bottom shelf: only tops of books visible | not boxed | <30% visible |
| test_117.jpg | ~18 books standing face-out | all boxed | books clearly separable |
| test_064.jpg | stack of ~20 thin notebooks | photo removed before freezing | books cannot be separated |
| test_125.jpg | dense messy pile on the bottom shelf | photo removed before freezing | books cannot be separated |