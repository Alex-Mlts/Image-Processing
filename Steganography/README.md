# Steganography

Hide a secret message inside an image, read it back, and try to detect it.

## How it works

Each pixel has a red, a green and a blue value from 0 to 255. The program replaces the last bit of these values with the bits of the message. A value changes by 1 at most, which the eye cannot see.

With a password, the message is encrypted (AES-GCM, with a key derived by Scrypt), and its bits are scattered across the image in an order that depends on the password.

## Installation

You need Python 3.

```bash
pip install -r requirements.txt
```

## Usage

Hide a message, then read it back:

```bash
python stego.py hide photo.jpg secret.png "Καλημέρα, ça va?"
python stego.py reveal secret.png
```

With a password:

```bash
python stego.py hide photo.jpg secret.png "My message" --password
python stego.py reveal secret.png --password
```

Hide a whole text file:

```bash
python stego.py hide photo.jpg secret.png --file notes.txt
```

Look for hidden data:

```bash
python detect.py secret.png
```

## Detection

`detect.py` uses sample pairs analysis (Dumitrescu, Wu and Wang, 2003). It compares neighbouring pixels to estimate how much of the image carries hidden data, and shows the last bits of the image.

| Situation | Result |
|---|---|
| Large message, in order | Detected, and the chart shows where it is |
| Large message, scattered | Detected, but not where it is |
| Short message | Not detected: it looks like the normal noise of a photo |

To compare the first two, hide a long text with `--password --in-order`, then with `--password` only.

## Limits

- The image must stay a PNG. Converting it to JPEG, resizing it, or sending it through an app that compresses photos destroys the message.
- Never publish the original photo next to the modified one: comparing them reveals the change.
- This is a learning project, not a tool for protecting sensitive information.
