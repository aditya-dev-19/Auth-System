from django.db import models
from django.utils import timezone


class User(models.Model):
    """
    User model with encrypted fields
    - Username: Substitution Cipher (Caesar) encrypted
    - Email: Transposition Cipher encrypted
    - Password: AES-256-GCM encrypted
    - Substitution Key: RSA-2048 encrypted (used to decrypt username)
    - Transposition Key: RSA-2048 encrypted (used to decrypt email)
    - Password AES Key: RSA-2048 encrypted (used to decrypt password)
    """
    username_encrypted = models.TextField(unique=True)
    email_encrypted = models.TextField()
    password_encrypted = models.TextField()
    substitution_key_encrypted = models.TextField(null=True, blank=True)
    transposition_key_encrypted = models.TextField(null=True, blank=True)
    password_aes_key_encrypted = models.TextField(null=True, blank=True)
    
    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Temporary storage for decrypted data (not saved to DB)
    _decrypted_username = None
    _decrypted_email = None
    
    def set_decrypted_data(self, username, email):
        """Cache decrypted data for the session"""
        self._decrypted_username = username
        self._decrypted_email = email
    
    def __str__(self):
        return f"User(id={self.id})"
    
    class Meta:
        db_table = 'users'


