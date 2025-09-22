import io
import base64
from PIL import Image, ImageOps, ExifTags
import cv2
import numpy as np
from typing import Optional, Tuple, Dict, Any
from loguru import logger
import hashlib


class ImageProcessor:
    """
    Process and prepare images for food recognition
    Handles various image formats and preprocessing
    """

    def __init__(self, settings):
        self.settings = settings
        self.target_size = (settings.image_resize_width, settings.image_resize_height)

    async def process_image(self, image_data: bytes) -> Image.Image:
        """
        Process raw image data

        Args:
            image_data: Raw image bytes

        Returns:
            Processed PIL Image
        """
        try:
            # Load image
            image = Image.open(io.BytesIO(image_data))

            # Handle EXIF orientation
            image = self._handle_exif_orientation(image)

            # Convert to RGB if necessary
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')

            # Apply preprocessing
            image = self._preprocess_image(image)

            return image

        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            raise

    def _handle_exif_orientation(self, image: Image.Image) -> Image.Image:
        """Handle EXIF orientation tags"""
        try:
            # Get EXIF data
            exif = image._getexif()

            if exif:
                # Find orientation tag
                for orientation in ExifTags.TAGS.keys():
                    if ExifTags.TAGS[orientation] == 'Orientation':
                        break

                if orientation in exif:
                    if exif[orientation] == 3:
                        image = image.rotate(180, expand=True)
                    elif exif[orientation] == 6:
                        image = image.rotate(270, expand=True)
                    elif exif[orientation] == 8:
                        image = image.rotate(90, expand=True)

        except (AttributeError, KeyError, IndexError):
            # No EXIF data or orientation tag
            pass

        return image

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Apply preprocessing to improve recognition"""

        # Resize while maintaining aspect ratio
        image = self._smart_resize(image)

        # Enhance image quality
        image = self._enhance_image(image)

        return image

    def _smart_resize(self, image: Image.Image) -> Image.Image:
        """Resize image intelligently maintaining aspect ratio"""

        # Calculate aspect ratio
        aspect = image.width / image.height
        target_aspect = self.target_size[0] / self.target_size[1]

        if aspect > target_aspect:
            # Image is wider than target
            new_width = self.target_size[0]
            new_height = int(new_width / aspect)
        else:
            # Image is taller than target
            new_height = self.target_size[1]
            new_width = int(new_height * aspect)

        # Resize
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Pad to target size if needed
        if new_width != self.target_size[0] or new_height != self.target_size[1]:
            # Create new image with target size
            new_image = Image.new('RGB', self.target_size, (255, 255, 255))

            # Paste resized image centered
            x = (self.target_size[0] - new_width) // 2
            y = (self.target_size[1] - new_height) // 2
            new_image.paste(image, (x, y))

            return new_image

        return image

    def _enhance_image(self, image: Image.Image) -> Image.Image:
        """Enhance image for better recognition"""

        # Convert to numpy array
        img_array = np.array(image)

        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        if len(img_array.shape) == 2:
            # Grayscale
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            img_array = clahe.apply(img_array)
        else:
            # Color - apply to L channel in LAB
            lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)

            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)

            lab = cv2.merge([l, a, b])
            img_array = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

        # Denoise
        img_array = cv2.fastNlMeansDenoisingColored(img_array, None, 10, 10, 7, 21)

        # Sharpen
        kernel = np.array([[-1, -1, -1],
                          [-1, 9, -1],
                          [-1, -1, -1]])
        img_array = cv2.filter2D(img_array, -1, kernel)

        # Convert back to PIL
        return Image.fromarray(img_array)

    def extract_food_regions(self, image: Image.Image) -> list[Dict[str, Any]]:
        """
        Extract potential food regions using object detection

        Args:
            image: PIL Image

        Returns:
            List of regions with bounding boxes
        """
        regions = []

        # Convert to numpy array
        img_array = np.array(image)

        # Convert to HSV for better segmentation
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)

        # Food typically has certain color ranges
        # Define multiple color ranges for different food types
        color_ranges = [
            # Warm colors (meat, bread)
            ((0, 30, 30), (20, 255, 255)),
            # Greens (vegetables)
            ((40, 30, 30), (80, 255, 255)),
            # Browns/tans (cooked food)
            ((10, 30, 30), (30, 255, 255)),
        ]

        for lower, upper in color_ranges:
            mask = cv2.inRange(hsv, np.array(lower), np.array(upper))

            # Morphological operations
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for contour in contours:
                area = cv2.contourArea(contour)

                # Filter small regions
                if area > 1000:
                    x, y, w, h = cv2.boundingRect(contour)
                    regions.append({
                        "bbox": {"x": x, "y": y, "width": w, "height": h},
                        "area": area,
                        "confidence": min(area / (image.width * image.height), 1.0)
                    })

        # Sort by area and return top regions
        regions.sort(key=lambda r: r["area"], reverse=True)
        return regions[:5]

    def apply_augmentations(self, image: Image.Image) -> list[Image.Image]:
        """
        Apply various augmentations for robust testing

        Args:
            image: Original PIL Image

        Returns:
            List of augmented images
        """
        augmented = [image]  # Include original

        # Rotation augmentations
        for angle in [-10, 10]:
            rotated = image.rotate(angle, fillcolor=(255, 255, 255))
            augmented.append(rotated)

        # Brightness augmentations
        for factor in [0.8, 1.2]:
            enhanced = ImageOps.autocontrast(image, cutoff=factor)
            augmented.append(enhanced)

        # Flip augmentation
        flipped = ImageOps.mirror(image)
        augmented.append(flipped)

        # Crop augmentation (center crop)
        width, height = image.size
        crop_size = min(width, height) * 0.8
        left = (width - crop_size) / 2
        top = (height - crop_size) / 2
        right = (width + crop_size) / 2
        bottom = (height + crop_size) / 2
        cropped = image.crop((left, top, right, bottom))
        cropped = cropped.resize(self.target_size, Image.Resampling.LANCZOS)
        augmented.append(cropped)

        return augmented

    def create_thumbnail(self, image: Image.Image, size: Tuple[int, int] = (256, 256)) -> Image.Image:
        """Create thumbnail for quick preview"""
        thumbnail = image.copy()
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
        return thumbnail

    def image_to_base64(self, image: Image.Image) -> str:
        """Convert PIL Image to base64 string"""
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG", quality=85)
        return base64.b64encode(buffered.getvalue()).decode()

    def base64_to_image(self, base64_str: str) -> Image.Image:
        """Convert base64 string to PIL Image"""
        image_data = base64.b64decode(base64_str)
        return Image.open(io.BytesIO(image_data))

    def calculate_image_hash(self, image: Image.Image) -> str:
        """Calculate perceptual hash of image for duplicate detection"""
        # Resize to 8x8
        small = image.resize((8, 8), Image.Resampling.LANCZOS)

        # Convert to grayscale
        small = small.convert('L')

        # Get pixels
        pixels = list(small.getdata())

        # Calculate average
        avg = sum(pixels) / len(pixels)

        # Create hash
        bits = ''.join(['1' if pixel > avg else '0' for pixel in pixels])

        # Convert to hex
        return hex(int(bits, 2))[2:].zfill(16)

    def detect_plate(self, image: Image.Image) -> Optional[Dict[str, Any]]:
        """
        Detect if image contains a plate/dish

        Returns:
            Plate detection info or None
        """
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

        # Detect circles (plates are often circular)
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=100,
            param1=50,
            param2=30,
            minRadius=50,
            maxRadius=300
        )

        if circles is not None:
            circles = np.uint16(np.around(circles))
            largest_circle = circles[0][0]  # Get first (largest) circle

            return {
                "detected": True,
                "shape": "circular",
                "center": {"x": int(largest_circle[0]), "y": int(largest_circle[1])},
                "radius": int(largest_circle[2]),
                "confidence": 0.8
            }

        # Try to detect rectangular plates
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)

            # Check if contour is large enough
            if area > (image.width * image.height * 0.1):
                perimeter = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.04 * perimeter, True)

                # Check if shape is roughly rectangular
                if len(approx) == 4:
                    x, y, w, h = cv2.boundingRect(contour)
                    return {
                        "detected": True,
                        "shape": "rectangular",
                        "bbox": {"x": x, "y": y, "width": w, "height": h},
                        "confidence": 0.7
                    }

        return None

    def extract_metadata(self, image_data: bytes) -> Dict[str, Any]:
        """Extract metadata from image"""
        image = Image.open(io.BytesIO(image_data))
        metadata = {
            "format": image.format,
            "mode": image.mode,
            "size": {"width": image.width, "height": image.height},
            "size_bytes": len(image_data)
        }

        # Extract EXIF data if available
        try:
            exif = image._getexif()
            if exif:
                exif_data = {}
                for tag, value in exif.items():
                    if tag in ExifTags.TAGS:
                        tag_name = ExifTags.TAGS[tag]
                        if tag_name in ['DateTime', 'Make', 'Model', 'GPSInfo']:
                            exif_data[tag_name] = str(value)
                metadata["exif"] = exif_data
        except:
            pass

        return metadata