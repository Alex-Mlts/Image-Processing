# Image processing

Small Python projects that transform images using classic computer vision. Each folder is a separate project with its own README.

## Projects

| Project | What it does | Main technique | Built with |
|---|---|---|---|
| [Cartoonify](Cartoonify/) | Turns a photo into a cartoon | Edge detection and k-means colour reduction | OpenCV |
| [Mosaic-SLIC](Mosaic-SLIC/) | Turns a photo into a mosaic | SLIC superpixels | scikit-image |

## Example

Made with [Cartoonify](Cartoonify/):

| Original | Cartoon |
|---|---|
| ![Original photo of a cat](Cartoonify/Images/Start%20-%20Finish/Cat%20original.PNG) | ![The same photo as a cartoon](Cartoonify/Images/Start%20-%20Finish/Cat%20edited.PNG) |

## Getting started

You need Python 3.

```bash
git clone https://github.com/Alex-Mlts/Image-Processing.git
cd Image-Processing
```

### Cartoonify

```bash
cd Cartoonify
pip install numpy matplotlib opencv-python
python Cartoonify.py
```

Before running it, open `Cartoonify.py` and set `filename` to the image you want to use, for example `"Images/Original/cat.jpg"`.

### Mosaic-SLIC

```bash
cd Mosaic-SLIC
pip install numpy matplotlib scikit-image scipy
python app.py
```

A window opens where you choose an image. The original is then shown next to four mosaics, from 100 to 500 superpixels.

## License

The code is released under the [MIT License](https://opensource.org/license/mit). 
The license does not cover the example photos, which belong to their respective owners.

The projects were made for the lesson ΕΥ631 (Ψηφιακή Επεξεργασία Εικόνας) - University of Thessaly, Dept. of Computer Science & Telecommunications (https://dit.uth.gr/)
