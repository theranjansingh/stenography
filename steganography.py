from PIL import Image

class SteganographyCore:
    """Base class for steganography methods"""

    @staticmethod
    def simple_encrypt(text, key):
        """Simple XOR encryption"""
        if not key:
            return text
        encrypted = ''
        for i, char in enumerate(text):
            encrypted += chr(ord(char) ^ ord(key[i % len(key)]))
        return encrypted

    @staticmethod
    def simple_decrypt(text, key):
        """Simple XOR decryption (symmetric)"""
        return SteganographyCore.simple_encrypt(text, key)


class LSBSteganography(SteganographyCore):
    """Least Significant Bit Steganography"""

    @staticmethod
    def embed(image_path, message, key=None):
        if isinstance(image_path, str):
            img = Image.open(image_path).convert('RGBA')
        else:
            img = image_path.convert('RGBA')

        message_to_hide = SteganographyCore.simple_encrypt(message, key)
        message_bytes = message_to_hide.encode('utf-8')
        message_length = len(message_bytes)

        pixels = img.width * img.height
        capacity_bits = pixels * 4
        needed_bits = (4 + message_length) * 8

        if needed_bits > capacity_bits:
            raise ValueError(f"Message too large! Max: {capacity_bits // 8 - 4} bytes")

        data_to_embed = message_length.to_bytes(4, byteorder='big') + message_bytes
        bits = ''.join(f"{byte:08b}" for byte in data_to_embed)

        pixels_data = list(img.getdata())
        new_pixels = []
        bit_index = 0

        for pixel in pixels_data:
            r, g, b, a = pixel
            channels = [r, g, b, a]
            for i in range(4):
                if bit_index < len(bits):
                    channels[i] = (channels[i] & ~1) | int(bits[bit_index])
                    bit_index += 1
            new_pixels.append(tuple(channels))

        img.putdata(new_pixels)
        return img

    @staticmethod
    def extract(image_path, key=None):
        if isinstance(image_path, str):
            img = Image.open(image_path).convert('RGBA')
        else:
            img = image_path.convert('RGBA')

        pixels_data = list(img.getdata())
        bits = []

        for pixel in pixels_data:
            for channel in pixel[:4]:
                bits.append(str(channel & 1))

        length_bytes = int(''.join(bits[:32]), 2).to_bytes(4, byteorder='big')
        message_length = int.from_bytes(length_bytes, byteorder='big')

        message_bits = bits[32:32 + message_length * 8]
        message_bytes = bytes(int(''.join(message_bits[i:i + 8]), 2) for i in range(0, len(message_bits), 8))

        try:
            message = message_bytes.decode('utf-8')
            return SteganographyCore.simple_decrypt(message, key)
        except Exception:
            return ''


class DCTSteganography(SteganographyCore):
    """DCT (Discrete Cosine Transform) Steganography"""

    @staticmethod
    def embed(image_path, message, key=None):
        raise NotImplementedError('DCT embedding is not available in this version.')

    @staticmethod
    def extract(image_path, key=None):
        raise NotImplementedError('DCT extraction is not available in this version.')


class DWTSteganography(SteganographyCore):
    """DWT (Discrete Wavelet Transform) Steganography"""

    @staticmethod
    def embed(image_path, message, key=None):
        raise NotImplementedError('DWT embedding is not available in this version.')

    @staticmethod
    def extract(image_path, key=None):
        raise NotImplementedError('DWT extraction is not available in this version.')


def get_steganography_method(method='lsb'):
    methods = {
        'lsb': LSBSteganography,
        'dct': DCTSteganography,
        'dwt': DWTSteganography,
    }
    return methods.get(method.lower(), LSBSteganography)
