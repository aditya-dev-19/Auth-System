"""
Simplified encryption utilities for user data
- AES-256-GCM for username and email
- RSA-2048 for password and AES key
"""
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
import os
import base64


# Server RSA keypair storage
SERVER_KEYS_DIR = os.path.join(os.path.dirname(__file__), 'server_keys')
PRIVATE_KEY_PATH = os.path.join(SERVER_KEYS_DIR, 'private_key.pem')
PUBLIC_KEY_PATH = os.path.join(SERVER_KEYS_DIR, 'public_key.pem')


def generate_server_keys():
    """
    Generate and save server RSA keypair (only run once)
    """
    os.makedirs(SERVER_KEYS_DIR, exist_ok=True)
    
    # Generate RSA-2048 keypair
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # Save private key
    with open(PRIVATE_KEY_PATH, 'wb') as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Save public key
    public_key = private_key.public_key()
    with open(PUBLIC_KEY_PATH, 'wb') as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))
    
    print("✅ Server RSA keypair generated successfully!")


def load_server_keys():
    """
    Load server RSA keypair
    Returns: (private_key, public_key)
    """
    # Generate keys if they don't exist
    if not os.path.exists(PRIVATE_KEY_PATH) or not os.path.exists(PUBLIC_KEY_PATH):
        generate_server_keys()
    
    # Load private key
    with open(PRIVATE_KEY_PATH, 'rb') as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None,
            backend=default_backend()
        )
    
    # Load public key
    with open(PUBLIC_KEY_PATH, 'rb') as f:
        public_key = serialization.load_pem_public_key(
            f.read(),
            backend=default_backend()
        )
    
    return private_key, public_key


def generate_aes_key():
    """
    Generate a random 256-bit AES key
    Returns: bytes (32 bytes)
    """
    return AESGCM.generate_key(bit_length=256)


def aes_encrypt(plaintext, key):
    """
    Encrypt data using AES-256-GCM
    Args:
        plaintext: str - Data to encrypt
        key: bytes - 32-byte AES key
    Returns: str - Base64 encoded (nonce + ciphertext + tag)
    """
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # 96-bit nonce
    
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
    
    # Combine nonce + ciphertext and encode as base64
    encrypted_data = nonce + ciphertext
    return base64.b64encode(encrypted_data).decode('utf-8')


def aes_decrypt(encrypted_data, key):
    """
    Decrypt data using AES-256-GCM
    Args:
        encrypted_data: str - Base64 encoded (nonce + ciphertext + tag)
        key: bytes - 32-byte AES key
    Returns: str - Decrypted plaintext
    """
    aesgcm = AESGCM(key)
    
    # Decode from base64
    encrypted_bytes = base64.b64decode(encrypted_data)
    
    # Extract nonce and ciphertext
    nonce = encrypted_bytes[:12]
    ciphertext = encrypted_bytes[12:]
    
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode('utf-8')


def rsa_encrypt(plaintext, public_key):
    """
    Encrypt data using RSA-2048
    Args:
        plaintext: str or bytes - Data to encrypt
        public_key: RSA public key object
    Returns: str - Base64 encoded ciphertext
    """
    if isinstance(plaintext, str):
        plaintext = plaintext.encode('utf-8')
    
    ciphertext = public_key.encrypt(
        plaintext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    return base64.b64encode(ciphertext).decode('utf-8')


def rsa_decrypt(encrypted_data, private_key):
    """
    Decrypt data using RSA-2048
    Args:
        encrypted_data: str - Base64 encoded ciphertext
        private_key: RSA private key object
    Returns: bytes - Decrypted plaintext
    """
    ciphertext = base64.b64decode(encrypted_data)
    
    plaintext = private_key.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    return plaintext


def generate_transposition_key():
    """
    Generate a random transposition key for columnar transposition
    Returns: str - A random permutation of digits (e.g., "31425")
    """
    import random
    # Generate a key of length 5 (can be adjusted)
    key_length = 5
    digits = list(range(1, key_length + 1))
    random.shuffle(digits)
    return ''.join(map(str, digits))


def transposition_encrypt(plaintext, key):
    """
    Encrypt data using Columnar Transposition Cipher
    Args:
        plaintext: str - Data to encrypt
        key: str - Numeric key (e.g., "31425")
    Returns: str - Base64 encoded ciphertext
    """
    # Convert key to list of integers
    key_order = [int(k) for k in key]
    num_cols = len(key_order)
    
    # Pad plaintext to fit into columns evenly
    num_rows = (len(plaintext) + num_cols - 1) // num_cols
    padded_length = num_rows * num_cols
    plaintext_padded = plaintext.ljust(padded_length, ' ')
    
    # Create grid
    grid = []
    for i in range(num_rows):
        row = []
        for j in range(num_cols):
            idx = i * num_cols + j
            row.append(plaintext_padded[idx])
        grid.append(row)
    
    # Read columns in key order
    ciphertext = ''
    for col_num in key_order:
        col_idx = col_num - 1  # Convert to 0-indexed
        for row in grid:
            ciphertext += row[col_idx]
    
    # Encode as base64 for safe storage
    return base64.b64encode(ciphertext.encode('utf-8')).decode('utf-8')


def transposition_decrypt(ciphertext, key):
    """
    Decrypt data using Columnar Transposition Cipher
    Args:
        ciphertext: str - Base64 encoded ciphertext
        key: str - Numeric key (e.g., "31425")
    Returns: str - Decrypted plaintext (stripped of padding)
    """
    # Decode from base64
    ciphertext_decoded = base64.b64decode(ciphertext).decode('utf-8')
    
    # Convert key to list of integers
    key_order = [int(k) for k in key]
    num_cols = len(key_order)
    num_rows = len(ciphertext_decoded) // num_cols
    
    # Create empty grid
    grid = [['' for _ in range(num_cols)] for _ in range(num_rows)]
    
    # Fill grid by reading columns in key order
    idx = 0
    for col_num in key_order:
        col_idx = col_num - 1  # Convert to 0-indexed
        for row in range(num_rows):
            grid[row][col_idx] = ciphertext_decoded[idx]
            idx += 1
    
    # Read grid row by row
    plaintext = ''
    for row in grid:
        plaintext += ''.join(row)
    
    # Remove padding spaces
    return plaintext.rstrip()


def generate_substitution_key():
    """
    Generate a random shift value for Caesar cipher
    Returns: int - A random shift value between 1 and 25
    """
    import random
    return random.randint(1, 25)


def substitution_encrypt(plaintext, shift):
    """
    Encrypt data using Caesar Cipher (Substitution Cipher)
    Args:
        plaintext: str - Data to encrypt
        shift: int - Shift value (1-25)
    Returns: str - Base64 encoded ciphertext
    """
    ciphertext = ''
    
    for char in plaintext:
        if char.isalpha():
            # Determine if uppercase or lowercase
            ascii_offset = ord('A') if char.isupper() else ord('a')
            # Shift the character
            shifted = (ord(char) - ascii_offset + shift) % 26
            ciphertext += chr(shifted + ascii_offset)
        else:
            # Keep non-alphabetic characters unchanged
            ciphertext += char
    
    # Encode as base64 for safe storage
    return base64.b64encode(ciphertext.encode('utf-8')).decode('utf-8')


def substitution_decrypt(ciphertext, shift):
    """
    Decrypt data using Caesar Cipher (Substitution Cipher)
    Args:
        ciphertext: str - Base64 encoded ciphertext
        shift: int - Shift value (1-25)
    Returns: str - Decrypted plaintext
    """
    # Decode from base64
    ciphertext_decoded = base64.b64decode(ciphertext).decode('utf-8')
    
    plaintext = ''
    
    for char in ciphertext_decoded:
        if char.isalpha():
            # Determine if uppercase or lowercase
            ascii_offset = ord('A') if char.isupper() else ord('a')
            # Reverse the shift
            shifted = (ord(char) - ascii_offset - shift) % 26
            plaintext += chr(shifted + ascii_offset)
        else:
            # Keep non-alphabetic characters unchanged
            plaintext += char
    
    return plaintext

