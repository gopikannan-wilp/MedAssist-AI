#!/usr/bin/env python3
from __future__ import annotations
import argparse, random, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

SEED = 42
SIZE = 224

def base_image(rng):
    img = Image.new("L", (SIZE, SIZE), rng.randint(18, 34))
    d = ImageDraw.Draw(img)
    for off in range(22, 195, 18):
        d.arc((18, off-12, 206, off+72), 195, 345, fill=rng.randint(65,105), width=2)
    sx = SIZE//2 + rng.randint(-4,4)
    d.rectangle((sx-5,18,sx+5,210), fill=rng.randint(80,115))
    d.ellipse((37,42,107,190), fill=rng.randint(38,58))
    d.ellipse((117,42,187,190), fill=rng.randint(38,58))
    d.ellipse((85,105,145,190), fill=rng.randint(58,82))
    return img.filter(ImageFilter.GaussianBlur(1.2))

def make(label, rng):
    img = base_image(rng)
    d = ImageDraw.Draw(img)
    if label == "normal":
        for _ in range(rng.randint(6,11)):
            x1,y1 = rng.randint(66,158), rng.randint(72,110)
            d.line((x1,y1,x1+rng.randint(-24,24),y1+rng.randint(22,68)), fill=rng.randint(55,78), width=1)
        img = img.filter(ImageFilter.GaussianBlur(0.5))
    else:
        for _ in range(rng.randint(2,5)):
            cx = rng.randint(55,98) if rng.choice([0,1]) == 0 else rng.randint(128,174)
            cy, rx, ry = rng.randint(85,168), rng.randint(10,28), rng.randint(8,24)
            d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry), fill=rng.randint(95,155))
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(2.0,4.5)))
    return img.convert("RGB")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", default="datasets/medical_images")
    p.add_argument("--total-images", type=int, default=1000)
    a = p.parse_args()
    out = Path(a.output_dir)
    if out.exists(): shutil.rmtree(out)
    rng = random.Random(SEED)
    per_class = a.total_images // 2
    splits = {"train": int(per_class*.8), "validation": int(per_class*.1)}
    splits["test"] = per_class - splits["train"] - splits["validation"]
    for split, count in splits.items():
        for label in ("normal","abnormal"):
            folder = out/split/label
            folder.mkdir(parents=True, exist_ok=True)
            for i in range(count):
                make(label, rng).save(folder/f"{label}_{i:04d}.png")
    print(f"Generated {a.total_images} images in {out}")
    for split,count in splits.items():
        print(split, count*2)

if __name__ == "__main__":
    main()
