from django.shortcuts import render, redirect
from django.contrib import messages
from core.models import User
from core import crypto_utils
from django.utils import timezone
import base64


def home(request):
    """Home page view"""
    return render(request, 'home.html')


def register(request):
    """
    Registration with encryption:
    1. Generate substitution key for username
    2. Encrypt username with substitution cipher
    3. Generate transposition key for email
    4. Encrypt email with transposition cipher
    5. Generate AES key for password
    6. Encrypt password with AES
    7. Encrypt all keys with RSA
    8. Store all encrypted data
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validation
        if not all([username, email, password, confirm_password]):
            messages.error(request, 'All fields are required.')
            return render(request, 'register.html')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'register.html')
        
        try:
            # Load server RSA keys
            rsa_private_key, rsa_public_key = crypto_utils.load_server_keys()
            
            # STEP 1: Generate substitution key for username
            substitution_key = crypto_utils.generate_substitution_key()
            
            # STEP 2: Encrypt username with substitution cipher
            username_enc = crypto_utils.substitution_encrypt(username, substitution_key)
            
            # STEP 3: Generate transposition key for email
            transposition_key = crypto_utils.generate_transposition_key()
            
            # STEP 4: Encrypt email with transposition cipher
            email_enc = crypto_utils.transposition_encrypt(email, transposition_key)
            
            # STEP 5: Generate AES key for password
            password_aes_key = crypto_utils.generate_aes_key()
            
            # STEP 6: Encrypt password with AES
            password_enc = crypto_utils.aes_encrypt(password, password_aes_key)
            
            # STEP 7: Encrypt substitution key with RSA
            substitution_key_enc = crypto_utils.rsa_encrypt(str(substitution_key), rsa_public_key)
            
            # STEP 8: Encrypt transposition key with RSA
            transposition_key_enc = crypto_utils.rsa_encrypt(transposition_key, rsa_public_key)
            
            # STEP 9: Encrypt password AES key with RSA
            password_aes_key_enc = crypto_utils.rsa_encrypt(password_aes_key, rsa_public_key)
            
            # STEP 10: Save to database
            user = User(
                username_encrypted=username_enc,
                email_encrypted=email_enc,
                password_encrypted=password_enc,
                substitution_key_encrypted=substitution_key_enc,
                transposition_key_encrypted=transposition_key_enc,
                password_aes_key_encrypted=password_aes_key_enc
            )
            user.save()
            
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
            
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'register.html')
    
    return render(request, 'register.html')


def user_login(request):
    """
    Login with decryption:
    1. Load RSA private key
    2. Fetch all users
    3. For each user, decrypt substitution key and username
    4. Find matching username
    5. Decrypt password AES key and password
    6. Verify password
    7. Decrypt transposition key and email
    8. Create session
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not all([username, password]):
            messages.error(request, 'Please provide both username and password.')
            return render(request, 'login.html')
        
        try:
            # Load server RSA private key
            rsa_private_key, rsa_public_key = crypto_utils.load_server_keys()
            
            # Fetch all users from database
            all_users = User.objects.all()
            
            user_found = None
            decrypted_email = None
            
            # Search for user by decrypting usernames
            for user in all_users:
                try:
                    # Decrypt substitution key
                    substitution_key = int(crypto_utils.rsa_decrypt(user.substitution_key_encrypted, rsa_private_key).decode('utf-8'))
                    
                    # Decrypt username with substitution cipher
                    decrypted_username = crypto_utils.substitution_decrypt(user.username_encrypted, substitution_key)
                    
                    # Check if username matches
                    if decrypted_username == username:
                        user_found = user
                        
                        # Decrypt password AES key
                        password_aes_key = crypto_utils.rsa_decrypt(user.password_aes_key_encrypted, rsa_private_key)
                        
                        # Decrypt stored password with AES
                        stored_password = crypto_utils.aes_decrypt(user.password_encrypted, password_aes_key)
                        
                        # Compare passwords
                        if stored_password == password:
                            # Decrypt transposition key
                            transposition_key = crypto_utils.rsa_decrypt(user.transposition_key_encrypted, rsa_private_key).decode('utf-8')
                            
                            # Decrypt email with transposition cipher
                            decrypted_email = crypto_utils.transposition_decrypt(user.email_encrypted, transposition_key)
                            
                            # Cache decrypted data
                            user.set_decrypted_data(username, decrypted_email)
                            
                            # Update last login
                            user.last_login = timezone.now()
                            user.save()
                            
                            # Create session
                            request.session['user_id'] = user.id
                            request.session['username'] = username
                            request.session['email'] = decrypted_email
                            
                            messages.success(request, f'Welcome back, {username}!')
                            return redirect('dashboard')
                        else:
                            messages.error(request, 'Invalid username or password.')
                            return render(request, 'login.html')
                except:
                    continue
            
            if not user_found:
                messages.error(request, 'Invalid username or password.')
                return render(request, 'login.html')
                
        except Exception as e:
            messages.error(request, f'Login failed: {str(e)}')
            return render(request, 'login.html')
    
    return render(request, 'login.html')


def dashboard(request):
    """Dashboard - display decrypted user data"""
    if 'user_id' not in request.session:
        messages.error(request, 'Please login first.')
        return redirect('login')
    
    context = {
        'username': request.session.get('username'),
        'email': request.session.get('email')
    }
    return render(request, 'dashboard.html', context)


def user_logout(request):
    """Logout user"""
    request.session.flush()
    messages.success(request, 'You have been logged out.')
    return redirect('login')
