"""
Recompute detection metrics from SAVED files only (no model is run).

Ground truth: one .txt per image, lines "class x_center y_center width height" (YOLO, 0..1)
Predictions:  one .txt per image, lines "class x_center y_center width height score"

Metrics (one class: book):
  - AP@0.5  (= mAP@0.5 with one class): area under the precision-recall curve,
    101-point interpolation (same method as Ultralytics / COCO)
  - precision and recall at one confidence threshold (chosen on validation)

A prediction is a true positive (TP) if its IoU with a not-yet-matched ground-truth box is >= 0.5.
Predictions are matched from the highest score down; each ground-truth box can be matched once.

Usage (from the repo folder):
    python src/recompute_map.py --gt data/test/labels --pred results/predictions/img960_seed0 --conf 0.25
"""
import argparse
from pathlib import Path
import numpy as np


def read_boxes(path, with_score=False):
    """Read a YOLO .txt file -> array (N,4) xywh or (N,5) xywh+score. Missing file = no boxes."""
    rows = []
    path = Path(path)
    if path.exists():
        for line in path.read_text().splitlines():
            parts = line.split()
            if parts:
                rows.append([float(v) for v in parts[1:6 if with_score else 5]])
    return np.array(rows, dtype=float).reshape(-1, 5 if with_score else 4)


def xywh_to_xyxy(b):
    return np.stack([b[:, 0] - b[:, 2] / 2, b[:, 1] - b[:, 3] / 2,
                     b[:, 0] + b[:, 2] / 2, b[:, 1] + b[:, 3] / 2], axis=1)


def iou_one_to_many(box, boxes):
    """IoU of one xyxy box with many xyxy boxes."""
    x1 = np.maximum(box[0], boxes[:, 0]); y1 = np.maximum(box[1], boxes[:, 1])
    x2 = np.minimum(box[2], boxes[:, 2]); y2 = np.minimum(box[3], boxes[:, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area = (box[2] - box[0]) * (box[3] - box[1])
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    return inter / (area + areas - inter + 1e-12)


def match_image(gt, pred, iou_thr=0.5):
    """Return (scores, is_tp, matched_gt_index_or_-1) for every prediction of one image."""
    if len(pred) == 0:
        return np.zeros(0), np.zeros(0, bool), np.zeros(0, int)
    order = np.argsort(-pred[:, 4])
    pred = pred[order]
    gt_xyxy, pred_xyxy = xywh_to_xyxy(gt), xywh_to_xyxy(pred[:, :4])
    used = np.zeros(len(gt), bool)
    is_tp, matched = np.zeros(len(pred), bool), -np.ones(len(pred), int)
    for i in range(len(pred)):
        if len(gt) == 0:
            break
        ious = iou_one_to_many(pred_xyxy[i], gt_xyxy)
        ious[used] = -1                       # a GT box can be matched only once
        j = int(np.argmax(ious))
        if ious[j] >= iou_thr:
            used[j], is_tp[i], matched[i] = True, True, j
    # return in the original order of the file
    back = np.empty_like(order); back[order] = np.arange(len(order))
    return pred[back, 4], is_tp[back], matched[back]


def evaluate(gt_dir, pred_dir, conf=0.25, iou_thr=0.5):
    """Evaluate all images that have a ground-truth file in gt_dir."""
    scores, tps, n_gt = [], [], 0
    per_image = {}
    for gt_file in sorted(Path(gt_dir).glob("*.txt")):
        gt = read_boxes(gt_file)
        pred = read_boxes(Path(pred_dir) / gt_file.name, with_score=True)
        s, tp, m = match_image(gt, pred, iou_thr)
        scores.append(s); tps.append(tp); n_gt += len(gt)
        keep = s >= conf
        per_image[gt_file.stem] = {"n_gt": len(gt), "tp": int(tp[keep].sum()),
                                   "fp": int((~tp[keep]).sum()),
                                   "fn": len(gt) - int(tp[keep].sum())}
    scores, tps = np.concatenate(scores), np.concatenate(tps)
    ap = average_precision(scores, tps, n_gt)
    keep = scores >= conf
    tp, fp = int(tps[keep].sum()), int((~tps[keep]).sum())
    return {"mAP50": ap,
            "precision": tp / max(tp + fp, 1),
            "recall": tp / max(n_gt, 1),
            "TP": tp, "FP": fp, "FN": n_gt - tp, "n_gt": n_gt,
            "conf": conf, "per_image": per_image}


def average_precision(scores, tps, n_gt):
    """Area under the precision-recall curve (101-point interpolation)."""
    if n_gt == 0:
        return float("nan")
    order = np.argsort(-scores)
    tp_cum = np.cumsum(tps[order])
    fp_cum = np.cumsum(~tps[order])
    recall = tp_cum / n_gt
    precision = tp_cum / np.maximum(tp_cum + fp_cum, 1e-12)
    mrec = np.concatenate([[0.0], recall, [1.0]])
    mpre = np.concatenate([[1.0], precision, [0.0]])
    mpre = np.flip(np.maximum.accumulate(np.flip(mpre)))   # make precision non-increasing
    x = np.linspace(0, 1, 101)
    return float(np.trapezoid(np.interp(x, mrec, mpre), x)) if hasattr(np, "trapezoid") \
        else float(np.trapz(np.interp(x, mrec, mpre), x))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Recompute mAP@0.5 from saved predictions")
    ap.add_argument("--gt", required=True, help="folder with ground-truth .txt files")
    ap.add_argument("--pred", required=True, help="folder with prediction .txt files (with scores)")
    ap.add_argument("--conf", type=float, default=0.25, help="confidence threshold for precision/recall")
    ap.add_argument("--iou", type=float, default=0.5)
    a = ap.parse_args()
    r = evaluate(a.gt, a.pred, a.conf, a.iou)
    print(f"images: {len(r['per_image'])}   ground-truth boxes: {r['n_gt']}")
    print(f"mAP@0.5:               {r['mAP50']:.4f}")
    print(f"precision @conf={a.conf}: {r['precision']:.4f}")
    print(f"recall    @conf={a.conf}: {r['recall']:.4f}")
    print(f"TP={r['TP']}  FP={r['FP']}  FN={r['FN']}")
