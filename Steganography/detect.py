# Steganalysis - look for signs of a message hidden in the last bits of an image
#
#   python detect.py secret.png
#   python detect.py secret.png --save report.png
#
# Method: sample pairs analysis (Dumitrescu, Wu and Wang, 2003)

import argparse
import sys

import matplotlib.pyplot as plt
import numpy as np

from stego import load_image

BANDS = 20          # the image is also tested in 20 bands, from top to bottom
THRESHOLD = 0.15    # clean photos can reach about 0.10, so stay above that


def last_bits(pixels):
    """Show only the last bit of each value: 0 becomes black, 1 becomes full colour."""
    return (pixels & 1) * 255


def estimate_hidden(pixels):
    """Estimate how much of the image carries hidden data (0 = none, 1 = all).

    Neighbouring pixels in a photo are similar, and small differences between
    them follow a regular pattern. Changing last bits disturbs that pattern,
    and the size of the disturbance tells us how many bits were replaced.
    """
    left = pixels[:, :-1].astype(int)
    right = pixels[:, 1:].astype(int)
    even = right % 2 == 0

    # In a clean photo these two groups have about the same size
    x = np.sum((even & (left < right)) | (~even & (left > right)))
    y = np.sum((even & (left > right)) | (~even & (left < right)))
    # Pairs that are equal, or that differ only by their last bit
    same = np.sum(left // 2 == right // 2)
    if same == 0:
        return 0.0

    # The share of flipped bits is the smaller solution of a*p^2 + b*p + c = 0
    a = 2.0 * same
    b = 2.0 * (2 * x - left.size)
    c = float(y - x)
    root = np.sqrt(max(b * b - 4 * a * c, 0))
    flipped = (-b - root) / (2 * a)

    # Hidden bits match the original half of the time, so only half get flipped
    return float(np.clip(2 * flipped, 0, 1))


def main():
    parser = argparse.ArgumentParser(description="Look for a message hidden in an image.")
    parser.add_argument("image")
    parser.add_argument("--save", help="save the report as an image instead of showing it")
    args = parser.parse_args()

    try:
        pixels, _ = load_image(args.image)
    except OSError as error:
        sys.exit(f"Error: {error}")

    total = estimate_hidden(pixels)
    bands = [estimate_hidden(band) for band in np.array_split(pixels, BANDS)]

    print(f"Estimated share of the image carrying hidden data: {total:.0%}")
    if total > THRESHOLD:
        print("Hidden data is likely.")
    else:
        print("Nothing clear. A clean photo can score up to about 10%, "
              "so a short message would not show.")

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
    axes[0].imshow(pixels)
    axes[0].set_title("Image")
    axes[1].imshow(last_bits(pixels), interpolation="nearest")
    axes[1].set_title("Last bits")
    for ax in axes[:2]:
        ax.axis("off")

    width = 100 / BANDS
    axes[2].bar(np.arange(BANDS) * width, np.array(bands) * 100, width=width * 0.9, align="edge")
    axes[2].axhline(THRESHOLD * 100, color="red", linestyle="--", label="Suspicious above this")
    axes[2].set_title(f"Estimated hidden data: {total:.0%} of the image")
    axes[2].set_xlabel("Position in the image (%), top to bottom")
    axes[2].set_ylabel("Hidden data (%)")
    axes[2].set_ylim(0, 105)
    axes[2].legend()
    plt.tight_layout()

    if args.save:
        plt.savefig(args.save, dpi=100)
    else:
        plt.show()


if __name__ == "__main__":
    main()
