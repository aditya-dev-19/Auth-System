# INS Project - Hybrid Cryptographic Authentication System

A Django-based educational authentication system demonstrating both **classical cryptography** (Substitution & Transposition Ciphers) and **modern encryption** (AES-256-GCM & RSA-2048) techniques.

## � Overview

This project implements a unique hybrid cryptographic system that combines:
- **Classical Ciphers**: Substitution (Caesar) and Transposition (Columnar) for educational purposes
- **Modern Encryption**: AES-256-GCM for password security and RSA-2048 for key management
- **Educational Focus**: Demonstrates the evolution of cryptographic techniques

### Cryptographic Techniques Used

| Data Field | Encryption Method | Security Level |
|------------|------------------|----------------|
| **Username** | Substitution Cipher (Caesar) | ⚠️ Educational |
| **Email** | Transposition Cipher (Columnar) | ⚠️ Educational |
| **Password** | AES-256-GCM | ✅ Production-grade |
| **All Keys** | RSA-2048 with OAEP | ✅ Production-grade |

## 🚀 Features

- **User Registration & Login** with encrypted credentials
- **Hybrid Encryption System** combining classical and modern techniques
- **Secure Password Storage** using AES-256-GCM
- **Key Management** with RSA-2048 asymmetric encryption
- **Admin Interface** to view encrypted data
- **Session Management** for authenticated users
- **Comprehensive Documentation** with detailed cryptographic explanations

## 📋 Prerequisites

- **Python**: 3.8 or higher
- **pip**: Python package manager
- **Git**: For cloning the repository (optional)

## 🛠️ Installation & Setup

### Step 1: Clone or Download the Project

```bash
# Option 1: Clone with Git
git clone <repository-url>
cd "INS project"

# Option 2: Download and extract ZIP
# Then navigate to the project directory
cd "INS project"
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

**Required packages:**
- Django==5.0.14
- cryptography==46.0.3

### Step 4: Generate RSA Server Keys

The RSA keys are automatically generated on first run, but you can manually generate them:

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Run Python shell
python manage.py shell

# Generate keys
from core import crypto_utils
crypto_utils.generate_server_keys()
exit()
```

This creates RSA keypair in `core/server_keys/`:
- `private_key.pem` - Server private key (keep secret!)
- `public_key.pem` - Server public key

### Step 5: Run Database Migrations

```bash
# Create database tables
python manage.py migrate
```

This creates the SQLite database (`db.sqlite3`) with the following tables:
- `users` - Stores encrypted user data
- Django admin tables

### Step 6: Create Admin User (Optional)

```bash
# Create superuser for admin panel access
python manage.py createsuperuser

# Follow prompts to set:
# - Username
# - Email
# - Password
```

### Step 7: Run the Development Server

```bash
# Start Django development server
python manage.py runserver
```

The server will start at: **http://127.0.0.1:8000/**

## 🎯 Using the Application

### Available URLs

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/ | Home page |
| http://127.0.0.1:8000/register/ | User registration |
| http://127.0.0.1:8000/login/ | User login |
| http://127.0.0.1:8000/dashboard/ | User dashboard (after login) |
| http://127.0.0.1:8000/logout/ | Logout |
| http://127.0.0.1:8000/admin/ | Admin panel |

### Registration Flow

1. Navigate to http://127.0.0.1:8000/register/
2. Fill in the form:
   - **Username**: Will be encrypted with Substitution Cipher
   - **Email**: Will be encrypted with Transposition Cipher
   - **Password**: Will be encrypted with AES-256-GCM
   - **Confirm Password**: Must match password
3. Click "Register"
4. On success, you'll be redirected to login page

**What happens behind the scenes:**
- Username encrypted with Caesar cipher (random shift 1-25)
- Email encrypted with Columnar Transposition (random 5-digit key)
- Password encrypted with AES-256-GCM (random 256-bit key)
- All keys encrypted with RSA-2048 and stored in database

### Login Flow

1. Navigate to http://127.0.0.1:8000/login/
2. Enter your username and password
3. Click "Login"
4. On success, redirected to dashboard

**What happens behind the scenes:**
- System decrypts all usernames to find match
- Decrypts password and verifies
- Decrypts email for display
- Creates session for authenticated user

### Admin Panel

1. Navigate to http://127.0.0.1:8000/admin/
2. Login with superuser credentials
3. View encrypted user data in database

**What you'll see:**
- All data stored in encrypted form (Base64 encoded)
- Encrypted fields: username, email, password, and all keys
- Timestamps: date_joined, last_login

## 📁 Project Structure

```
INS project/
├── core/                          # Main application
│   ├── migrations/                # Database migrations
│   │   ├── 0001_initial.py       # Initial user model
│   │   ├── 0002_user_transposition_key_encrypted.py
│   │   └── 0003_remove_user_aes_key_encrypted_and_more.py
│   ├── server_keys/              # RSA keypair (auto-generated)
│   │   ├── private_key.pem       # Server private key
│   │   └── public_key.pem        # Server public key
│   ├── admin.py                  # Admin interface configuration
│   ├── apps.py                   # App configuration
│   ├── crypto_utils.py           # Cryptographic functions
│   ├── models.py                 # User model with encrypted fields
│   └── views.py                  # Registration, login, dashboard views
├── ins_project/                  # Django project settings
│   ├── settings.py               # Project configuration
│   ├── urls.py                   # URL routing
│   └── wsgi.py                   # WSGI configuration
├── static/                       # Static files
│   ├── css/
│   │   └── style.css            # Application styling
│   └── js/
│       └── main.js              # JavaScript functionality
├── templates/                    # HTML templates
│   ├── base.html                # Base template
│   ├── home.html                # Landing page
│   ├── register.html            # Registration form
│   ├── login.html               # Login form
│   └── dashboard.html           # User dashboard
├── venv/                        # Virtual environment (create this)
├── db.sqlite3                   # SQLite database (auto-generated)
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── explanation.md               # Detailed cryptographic explanation
└── README.md                    # This file
```

## 🔐 Cryptographic Implementation

### 1. Substitution Cipher (Caesar)
**Used for:** Username encryption

```python
# Example
username = "john_doe"
shift = 7
encrypted = "qvou_kvl"  # Each letter shifted by 7 positions
```

**Security:** ⚠️ Educational only - vulnerable to frequency analysis

### 2. Transposition Cipher (Columnar)
**Used for:** Email encryption

```python
# Example
email = "john@example.com"
key = "31425"
# Characters rearranged based on column order
encrypted = "ha. jelmnmc oxe @po "
```

**Security:** ⚠️ Educational only - vulnerable to anagramming

### 3. AES-256-GCM
**Used for:** Password encryption

```python
# Example
password = "SecurePass123"
aes_key = [32 random bytes]
nonce = [12 random bytes]
# Encrypted with AES-256 in GCM mode
encrypted = [nonce + ciphertext + auth_tag]
```

**Security:** ✅ Production-grade - industry standard

### 4. RSA-2048 with OAEP
**Used for:** Encrypting all keys

```python
# Example
substitution_key = "7"
transposition_key = "31425"
password_aes_key = [32 bytes]
# All encrypted with server's RSA public key
```

**Security:** ✅ Production-grade - secure key management

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Django | 5.0.14 | Web framework |
| cryptography | 46.0.3 | AES, RSA, SHA-256 implementations |

Install all dependencies:
```bash
pip install -r requirements.txt
```

## 🧪 Testing the Implementation

### Test Cryptographic Functions

```bash
# Run test script
source venv/bin/activate
python test_new_encryption.py
```

**Tests include:**
- Substitution cipher encryption/decryption
- Transposition cipher encryption/decryption
- AES-256-GCM password encryption
- RSA key encryption
- Full registration/login flow simulation

### Manual Testing

1. **Register a new user**
   - Use registration form
   - Check database to see encrypted data

2. **Login with the user**
   - Verify successful authentication
   - Check dashboard displays correct data

3. **View in Admin Panel**
   - Login to admin
   - View encrypted fields in database

## 🔧 Development

### Running Migrations

```bash
# Create new migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### Creating Superuser

```bash
python manage.py createsuperuser
```

### Running Tests

```bash
# Run Django tests
python manage.py test

# Run custom encryption tests
python test_new_encryption.py
```

### Accessing Django Shell

```bash
python manage.py shell

# Example: Test crypto functions
>>> from core import crypto_utils
>>> key = crypto_utils.generate_substitution_key()
>>> encrypted = crypto_utils.substitution_encrypt("hello", key)
>>> decrypted = crypto_utils.substitution_decrypt(encrypted, key)
>>> print(decrypted)
hello
```

## 📚 Documentation

- **`explanation.md`** - Comprehensive cryptographic process explanation
  - Detailed breakdown of all encryption techniques
  - Step-by-step registration and login flows
  - Security architecture and considerations

- **`walkthrough.md`** (in artifacts) - Implementation walkthrough
  - Changes made to the codebase
  - Testing results
  - Architecture diagrams

## 🎓 Educational Value

This project demonstrates:

1. **Evolution of Cryptography**
   - Classical ciphers (Substitution, Transposition)
   - Modern encryption (AES, RSA)

2. **Symmetric vs Asymmetric Encryption**
   - AES (symmetric) - fast, same key for encrypt/decrypt
   - RSA (asymmetric) - secure key exchange, different keys

3. **Hybrid Cryptosystems**
   - Combining multiple encryption techniques
   - Key management strategies

4. **Practical Implementation**
   - Real-world Django application
   - Database integration
   - Session management

## ⚠️ Security Notes

> **Important:** This project is designed for **educational purposes** to demonstrate cryptographic concepts.

**For Production Use:**
- ❌ Do NOT use Substitution or Transposition ciphers for real data
- ✅ The AES-256-GCM password encryption IS production-grade
- ✅ The RSA-2048 key management IS production-grade
- 💡 Consider using password hashing (bcrypt, argon2) instead of encryption for passwords
- 💡 Use HTTPS in production to protect data in transit

## � Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'django'`
**Solution:** Activate virtual environment
```bash
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### Issue: `django.db.utils.OperationalError: no such table`
**Solution:** Run migrations
```bash
python manage.py migrate
```

### Issue: RSA keys not found
**Solution:** Generate server keys
```bash
python manage.py shell
>>> from core import crypto_utils
>>> crypto_utils.generate_server_keys()
>>> exit()
```

### Issue: Port already in use
**Solution:** Kill existing process or use different port
```bash
# Use different port
python manage.py runserver 8001

# Or kill existing process (Linux/Mac)
lsof -ti:8000 | xargs kill -9
```

## 📝 License

This project is created for educational purposes as part of an Information and Network Security (INS) course.

## 🤝 Contributing

This is an educational project. Feel free to:
- Fork and experiment
- Add new cryptographic techniques
- Improve the UI/UX
- Add more comprehensive tests
- Enhance documentation

## 📧 Support

For questions or issues:
1. Check the `explanation.md` file for detailed cryptographic explanations
2. Review the code comments in `crypto_utils.py`
3. Test with the provided test scripts

## 🎯 Learning Objectives

After working with this project, you should understand:
- ✅ How classical ciphers work (Substitution, Transposition)
- ✅ Modern symmetric encryption (AES-256-GCM)
- ✅ Modern asymmetric encryption (RSA-2048)
- ✅ Key management in hybrid cryptosystems
- ✅ Practical implementation in web applications
- ✅ Security considerations and trade-offs

---

**Built with ❤️ for learning cryptography and secure application development**
