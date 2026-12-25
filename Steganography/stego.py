# Steganography - hide a secret message inside an image, and read it back
#
#   python stego.py hide photo.jpg secret.png "My message"
#   python stego.py reveal secret.png
#
# Add --password to encrypt the message and scatter it across the image.

import argparse
import os
import sys
from getpass import getpass

import numpy as np
from PIL import Image, ImageOps
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"STEG"     # marks an image that holds a message without a password
SALT_SIZE = 16      # random bytes that make every derived key different
NONCE_SIZE = 12     # random bytes that AES-GCM needs for each message


# ---------- Bits ----------

def write_bits(values, positions, data):
    """Put the bits of data in the last bit of the values at these positions."""
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))
    if len(bits) > len(positions):
        raise ValueError("The message is too long for this image.")
    spots = positions[:len(bits)]
    values[spots] = (values[spots] & 0xFE) | bits


def read_bits(values, positions, size):
    """Read back a number of bytes from the last bits at these positions."""
    if size * 8 > len(positions):
        raise ValueError("No message found (or wrong password).")
    return np.packbits(values[positions[:size * 8]] & 1).tobytes()


# ---------- Password ----------

def make_keys(password, salt):
    """Turn a password into two keys: one to encrypt, one to scatter."""
    key = Scrypt(salt=salt, length=64, n=2**15, r=8, p=1).derive(password.encode("utf-8"))
    return key[:32], key[32:]


def scattered_positions(key, start, total):
    """Shuffle the positions in an order that only this key can reproduce."""
    count = total - start
    stream = Cipher(algorithms.AES(key), modes.CTR(bytes(16))).encryptor()
    random_numbers = np.frombuffer(stream.update(bytes(count * 8)), dtype="<u8")
    return start + np.argsort(random_numbers, kind="stable")


def get_positions(key, total, scatter):
    start = SALT_SIZE * 8       # the salt is always stored first, in order
    if scatter:
        return scattered_positions(key, start, total)
    return np.arange(start, total)


# ---------- Hide and reveal ----------

def hide(pixels, message, password=None, scatter=True):
    """Return a copy of the pixels with the message hidden inside."""
    values = pixels.flatten()       # flatten() makes a copy
    data = message.encode("utf-8")

    if password:
        salt = os.urandom(SALT_SIZE)
        nonce = os.urandom(NONCE_SIZE)
        encrypt_key, scatter_key = make_keys(password, salt)
        data = nonce + AESGCM(encrypt_key).encrypt(nonce, data, None)

        write_bits(values, np.arange(len(values)), salt)
        positions = get_positions(scatter_key, len(values), scatter)
        header = b""
    else:
        positions = np.arange(len(values))
        header = MAGIC

    size = len(data).to_bytes(4, "big")     # so reveal() knows where to stop
    write_bits(values, positions, header + size + data)
    return values.reshape(pixels.shape)


def reveal(pixels, password=None, scatter=True):
    """Return the message hidden in the pixels."""
    values = pixels.flatten()

    if password:
        salt = read_bits(values, np.arange(len(values)), SALT_SIZE)
        encrypt_key, scatter_key = make_keys(password, salt)
        positions = get_positions(scatter_key, len(values), scatter)
        size = int.from_bytes(read_bits(values, positions, 4), "big")
        data = read_bits(values, positions[32:], size)
        try:
            data = AESGCM(encrypt_key).decrypt(data[:NONCE_SIZE], data[NONCE_SIZE:], None)
        except (InvalidTag, ValueError):
            raise ValueError("No message found (or wrong password).") from None
    else:
        positions = np.arange(len(values))
        header = read_bits(values, positions, 8)
        if header[:4] != MAGIC:
            raise ValueError("No message found. If it has a password, add --password.")
        size = int.from_bytes(header[4:], "big")
        data = read_bits(values, positions[64:], size)

    return data.decode("utf-8")


# ---------- Images ----------

def load_image(path):
    img = ImageOps.exif_transpose(Image.open(path))     # keep phone photos upright
    return np.array(img.convert("RGB")), img.info.get("icc_profile")


def save_image(path, pixels, profile=None):
    # JPEG would change the pixel values and destroy the message
    if not path.lower().endswith(".png"):
        raise ValueError("The output image must be a .png file.")
    Image.fromarray(pixels).save(path, icc_profile=profile)


# ---------- Command line ----------

def main():
    parser = argparse.ArgumentParser(description="Hide a message inside an image.")
    commands = parser.add_subparsers(dest="command", required=True)

    hide_cmd = commands.add_parser("hide", help="hide a message in an image")
    hide_cmd.add_argument("image", help="the original image")
    hide_cmd.add_argument("output", help="the new image to create (.png)")
    hide_cmd.add_argument("message", nargs="?", help="the message to hide")
    hide_cmd.add_argument("--file", help="hide the content of a text file instead")

    reveal_cmd = commands.add_parser("reveal", help="read the message in an image")
    reveal_cmd.add_argument("image")

    for cmd in (hide_cmd, reveal_cmd):
        cmd.add_argument("--password", action="store_true", help="ask for a password")
        cmd.add_argument("--in-order", action="store_true",
                         help="with --password: do not scatter the bits (easier to detect)")

    args = parser.parse_args()

    try:
        password = None
        if args.password:
            password = getpass("Password: ")
            if not password:
                raise ValueError("The password is empty.")
            if args.command == "hide" and getpass("Repeat it: ") != password:
                raise ValueError("The two passwords are different.")

        pixels, profile = load_image(args.image)

        if args.command == "hide":
            if (args.message is None) == (args.file is None):
                raise ValueError("Give either a message or --file.")
            message = args.message
            if args.file:
                with open(args.file, encoding="utf-8") as f:
                    message = f.read()
            result = hide(pixels, message, password, scatter=not args.in_order)
            save_image(args.output, result, profile)
            print(f"Message hidden in {args.output}")
        else:
            print(reveal(pixels, password, scatter=not args.in_order))

    except (ValueError, OSError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
