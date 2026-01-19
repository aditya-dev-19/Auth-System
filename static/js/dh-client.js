/**
 * Client-side Diffie-Hellman implementation for INS Project
 * Uses Web Crypto API for key generation
 */

class DHClient {
    constructor() {
        this.parameters = null;
        this.serverPublicKey = null;
        this.clientPrivateKey = null;
        this.clientPublicKey = null;
        this.sharedSecret = null;
        this.sessionId = null;
    }

    /**
     * Initialize DH exchange with server
     */
    async initialize() {
        try {
            // Request DH parameters from server
            const response = await fetch('/api/dh-init/', {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            if (!response.ok) {
                throw new Error('Failed to initialize DH exchange');
            }

            const data = await response.json();

            // Store server's public key and session ID
            this.serverPublicKey = data.server_public_key;
            this.sessionId = data.session_id;

            // Generate client keypair using Web Crypto API
            await this.generateClientKeypair();

            return true;
        } catch (error) {
            console.error('DH initialization error:', error);
            return false;
        }
    }

    /**
     * Generate client's DH keypair using Web Crypto API
     */
    async generateClientKeypair() {
        try {
            // Generate ECDH keypair (Web Crypto API equivalent)
            const keyPair = await window.crypto.subtle.generateKey(
                {
                    name: "ECDH",
                    namedCurve: "P-256"
                },
                true,
                ["deriveKey", "deriveBits"]
            );

            this.clientPrivateKey = keyPair.privateKey;
            this.clientPublicKey = keyPair.publicKey;

            // Export public key to send to server
            const exportedPublicKey = await window.crypto.subtle.exportKey(
                "spki",
                this.clientPublicKey
            );

            // Convert to base64
            this.clientPublicKeyBase64 = this.arrayBufferToBase64(exportedPublicKey);

            return true;
        } catch (error) {
            console.error('Client keypair generation error:', error);
            return false;
        }
    }

    /**
     * Get client's public key in base64 format
     */
    getClientPublicKey() {
        return this.clientPublicKeyBase64;
    }

    /**
     * Utility: Convert ArrayBuffer to Base64
     */
    arrayBufferToBase64(buffer) {
        const bytes = new Uint8Array(buffer);
        let binary = '';
        for (let i = 0; i < bytes.byteLength; i++) {
            binary += String.fromCharCode(bytes[i]);
        }
        return window.btoa(binary);
    }

    /**
     * Utility: Convert Base64 to ArrayBuffer
     */
    base64ToArrayBuffer(base64) {
        const binary = window.atob(base64);
        const bytes = new Uint8Array(binary.length);
        for (let i = 0; i < binary.length; i++) {
            bytes[i] = binary.charCodeAt(i);
        }
        return bytes.buffer;
    }
}

// Global DH client instance
let dhClient = null;

/**
 * Initialize DH exchange when page loads
 */
async function initializeDH() {
    dhClient = new DHClient();
    const success = await dhClient.initialize();

    if (success) {
        console.log('✅ Diffie-Hellman key exchange initialized');
        return true;
    } else {
        console.error('❌ Failed to initialize DH exchange');
        return false;
    }
}

/**
 * Add DH public key to form before submission
 */
function addDHKeyToForm(formElement) {
    if (!dhClient || !dhClient.clientPublicKeyBase64) {
        console.error('DH client not initialized');
        return false;
    }

    // Check if input already exists
    let dhInput = formElement.querySelector('input[name="client_public_key"]');

    if (!dhInput) {
        // Create hidden input for client public key
        dhInput = document.createElement('input');
        dhInput.type = 'hidden';
        dhInput.name = 'client_public_key';
        formElement.appendChild(dhInput);
    }

    // Set the value
    dhInput.value = dhClient.getClientPublicKey();

    return true;
}
