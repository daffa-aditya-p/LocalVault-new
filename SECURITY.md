# 🔐 LocalVault - Security Architecture & Documentation

Dokumentasi lengkap tentang arsitektur keamanan LocalVault.
Complete documentation about LocalVault security architecture.

---

## 🎯 Security Overview

LocalVault menggunakan **military-grade encryption** dan **industry-standard security practices** untuk melindungi data pengguna.

### Core Security Principles:
1. **Zero-Knowledge Architecture** - Server/app tidak tahu password plaintext
2. **Defense in Depth** - Multiple layers of security
3. **Cryptographic Best Practices** - OWASP recommended algorithms
4. **Data Isolation** - Complete separation between users
5. **Secure by Default** - No insecure configuration options

---

## 🔒 Encryption Architecture

### File Encryption: AES-256-CBC

**Algorithm Details:**
- **Cipher:** AES (Advanced Encryption Standard)
- **Key Size:** 256 bits (32 bytes)
- **Mode:** CBC (Cipher Block Chaining)
- **IV:** Random 16 bytes per file
- **Padding:** PKCS#7

**Why AES-256?**
- ✅ NSA approved for TOP SECRET data
- ✅ Industry standard (used by banks, military)
- ✅ Computationally infeasible to brute force
- ✅ No known practical attacks
- ✅ Fast and efficient

**Encryption Process:**
```
Original File
    ↓
[Read plaintext]
    ↓
[Generate random IV (16 bytes)]
    ↓
[Apply PKCS#7 padding to 16-byte blocks]
    ↓
[Encrypt with AES-256-CBC using user key + IV]
    ↓
[Write IV + Ciphertext to disk]
    ↓
Encrypted File (.enc)
```

**Decryption Process:**
```
Encrypted File
    ↓
[Read IV (first 16 bytes)]
    ↓
[Read Ciphertext (remaining bytes)]
    ↓
[Decrypt with AES-256-CBC using user key + IV]
    ↓
[Remove PKCS#7 padding]
    ↓
[Write plaintext to disk]
    ↓
Original File
```

---

## 🔑 Key Derivation: PBKDF2-HMAC-SHA256

### Password Hashing

**Algorithm:** PBKDF2 (Password-Based Key Derivation Function 2)
**Hash Function:** HMAC-SHA256
**Iterations:** 600,000 (OWASP 2023 recommendation)
**Salt:** 32 bytes (random per user)

**Why PBKDF2?**
- ✅ NIST approved (SP 800-132)
- ✅ Resistant to brute force
- ✅ Widely vetted and tested
- ✅ No special hardware required
- ✅ Memory-hard alternative: Argon2 (future upgrade)

**Password Storage Flow:**
```
User Password (plaintext)
    ↓
[Generate random salt (32 bytes)]
    ↓
[PBKDF2-HMAC-SHA256(password, salt, 600000 iterations)]
    ↓
[Derive 32-byte hash]
    ↓
[Concatenate: salt + hash]
    ↓
[Convert to hex string]
    ↓
Store in database (64 + 64 = 128 hex chars)
```

**Password Verification:**
```
User enters password
    ↓
[Retrieve stored hash from DB (128 hex chars)]
    ↓
[Extract salt (first 32 bytes)]
    ↓
[Extract stored hash (last 32 bytes)]
    ↓
[PBKDF2-HMAC-SHA256(entered_password, salt, 600000)]
    ↓
[Compare derived hash with stored hash]
    ↓
[Constant-time comparison to prevent timing attacks]
    ↓
Match? → Login Success
```

### Encryption Key Derivation

**Separate from password hash!**

**Algorithm:** PBKDF2-HMAC-SHA256
**Iterations:** 480,000 (different from password!)
**Salt:** `SHA256("localvault_user_{user_id}")`
**Output:** 32-byte encryption key

**Why Different Key?**
- ✅ Prevents key leakage if password hash compromised
- ✅ User-specific salt ensures unique keys
- ✅ Same password = different encryption keys per user

**Encryption Key Flow:**
```
User Password + User ID
    ↓
[Generate user-specific salt from ID]
    ↓
[PBKDF2-HMAC-SHA256(password, user_salt, 480000)]
    ↓
[Derive 32-byte encryption key]
    ↓
[Use for AES-256 encryption/decryption]
    ↓
[NEVER stored, derived on-demand]
```

---

## 🍕 Password Recovery Architecture

### Recovery Hash (Favorite Food)

**Separate hash from password!**

**Algorithm:** PBKDF2-HMAC-SHA256
**Iterations:** 600,000
**Salt:** Random 32 bytes (different from password salt)
**Normalization:** Lowercase + trim whitespace

**Why Separate Recovery?**
- ✅ Password compromise doesn't reveal recovery secret
- ✅ Recovery compromise doesn't reveal password
- ✅ Two independent factors

**Recovery Process:**
```
User Registration:
    Password → Hash₁ (salt₁, 600k iterations)
    Favorite Food → Hash₂ (salt₂, 600k iterations)
    Both stored separately

Password Reset:
    User enters favorite food
    ↓
    [Normalize: lowercase, trim]
    ↓
    [Retrieve stored recovery hash from DB]
    ↓
    [Extract recovery salt]
    ↓
    [PBKDF2-HMAC-SHA256(favorite_food, recovery_salt, 600000)]
    ↓
    [Compare with stored recovery hash]
    ↓
    Match? → Allow password reset
    ↓
    [User sets new password]
    ↓
    [Generate new password hash (new salt!)]
    ↓
    [Update database]
```

**Security Considerations:**
- ⚠️ Favorite food generally weaker than password
- ⚠️ Social engineering risk
- ⚠️ Limited entropy
- ✅ Better than "security questions" (not public info)
- ✅ User responsibility to choose unique answer

**Future Improvements:**
- Multiple recovery questions
- Backup codes (one-time use)
- Hardware key support (YubiKey)

---

## 🗄️ Database Security

### SQLite Database Schema

**File:** `localvault.db`
**Format:** SQLite 3
**Permissions:** User read/write only (Windows ACL)

### Data Stored:

#### Table: `users`
```sql
- id: INTEGER (auto-increment)
- full_name: TEXT (plaintext - non-sensitive)
- nickname: TEXT (plaintext - username)
- password_hash: TEXT (PBKDF2 hash, 128 hex chars)
- recovery_hash: TEXT (PBKDF2 hash, 128 hex chars)
- created_at: TIMESTAMP
```

**What's NOT Stored:**
- ❌ Plaintext passwords
- ❌ Plaintext favorite food
- ❌ Encryption keys
- ❌ IVs (stored with encrypted files)

#### Table: `vault_files`
```sql
- id: INTEGER
- user_id: INTEGER (FK to users)
- original_name: TEXT (original filename, plaintext)
- encrypted_path: TEXT (path to .enc file)
- size: INTEGER (original size in bytes)
- file_type: TEXT (extension, e.g., '.pdf')
- created_at: TIMESTAMP
```

**Security Notes:**
- ✅ Original filenames stored (metadata not encrypted)
- ⚠️ Filename visible in database (not end-to-end encrypted)
- ✅ File contents fully encrypted
- ✅ User isolation via user_id foreign key

**Future Improvements:**
- Encrypt filenames (metadata protection)
- Encrypted database (SQLCipher)

#### Table: `audit_logs`
```sql
- id: INTEGER
- user_id: INTEGER (FK to users)
- action: TEXT (e.g., "FILE_ADDED", "USER_LOGIN")
- timestamp: TIMESTAMP
```

**Purpose:**
- Forensics and debugging
- User activity tracking
- Security incident investigation

---

## 🛡️ User Isolation

### Complete Data Separation

**Each user has:**
1. Unique `user_id` in database
2. Separate vault directory: `vaults/user_{id}/`
3. Unique encryption key (derived from their password)
4. Isolated database records (via foreign keys)

**Cross-User Access Prevention:**
```python
# All queries use user_id filter
SELECT * FROM vault_files WHERE user_id = ?

# Vault operations check user_id
def delete_file(file_id, user_id):
    # Ensures only owner can delete
    DELETE FROM vault_files WHERE id = ? AND user_id = ?
```

**Filesystem Isolation:**
```
vaults/
├── user_1/
│   ├── abc123...xyz.enc
│   └── def456...uvw.enc
├── user_2/
│   ├── ghi789...rst.enc
│   └── jkl012...opq.enc
└── user_3/
    └── ...
```

**Attack Scenarios:**

**Scenario 1:** User A tries to export User B's file
```
Result: ❌ Database query returns NULL (user_id mismatch)
```

**Scenario 2:** User A manually accesses User B's encrypted file
```
Result: ⚠️ Can read .enc file, but:
- Wrong encryption key (derived from User A's password)
- Decryption fails → garbage data
- AES-256 brute force: computationally infeasible
```

**Scenario 3:** User A modifies database directly
```sql
UPDATE vault_files SET user_id = 2 WHERE user_id = 1
```
```
Result: ⚠️ File now appears in User 2's vault, but:
- User 2's encryption key can't decrypt it
- Decryption fails
- File effectively lost
```

---

## 🔐 Threat Model & Mitigations

### Threat 1: Password Compromise

**Attack:** Attacker obtains user's password

**Impact:**
- ✅ Can login to application
- ✅ Can access/export user's files
- ⚠️ Full access to that user's vault

**Mitigations:**
- Strong password policy (8+ chars)
- User education
- Auto-lock after inactivity (30 min)
- Audit logging (detect suspicious access)

**Future Mitigations:**
- Two-factor authentication (TOTP)
- Failed login rate limiting
- Geolocation/device fingerprinting

### Threat 2: Database Theft

**Attack:** Attacker steals `localvault.db` file

**Attacker Has:**
- ❌ Password hashes (600k iterations PBKDF2)
- ❌ Recovery hashes
- ✅ Usernames, full names (metadata)
- ✅ File metadata (names, sizes, types)

**Attacker Does NOT Have:**
- ❌ Plaintext passwords (computationally infeasible to crack)
- ❌ Encryption keys (derived, not stored)
- ❌ File contents (separately encrypted)

**Brute Force Time Estimate:**
```
Assumptions:
- Password: 8 chars, lowercase + digits (36^8 = 2.8 trillion)
- Hardware: 10 million H/s (high-end GPU)
- PBKDF2 600k iterations ≈ 100 H/s effective

Time = 2.8 trillion / 100 = 28 billion seconds ≈ 890 years
```

**Mitigations:**
- ✅ High PBKDF2 iterations (600k)
- ✅ Random salt per user
- ✅ No rainbow table attacks
- Future: Database encryption (SQLCipher)

### Threat 3: Vault Files Theft

**Attack:** Attacker copies `vaults/` folder

**Attacker Has:**
- ✅ Encrypted files (.enc)
- ✅ File structure (directories)

**Attacker Does NOT Have:**
- ❌ Encryption keys (user password required)
- ❌ IVs (stored in .enc files, but useless without key)

**Attack Options:**
1. **Brute Force AES-256:**
   - Time: 2^256 operations ≈ heat death of universe
   - Verdict: ❌ Impossible

2. **Brute Force Password → Key:**
   - Same as database theft scenario
   - Verdict: ⚠️ Possible if weak password, but takes centuries

3. **Cryptanalysis Attacks:**
   - Known AES attacks require related-key or chosen-plaintext
   - Not applicable here
   - Verdict: ❌ No known practical attacks

**Mitigations:**
- ✅ AES-256 (unbreakable by brute force)
- ✅ Random IV per file
- ✅ PBKDF2 key derivation
- User responsibility: Strong passwords

### Threat 4: Malware on User's Computer

**Attack:** Keylogger captures password as typed

**Impact:**
- ⚠️ Complete compromise of user's vault
- Attacker can login and access all files

**Mitigations:**
- ✅ Auto-lock (limits exposure window)
- ✅ Audit logs (detection)
- ❌ Cannot prevent keylogger (OS-level threat)
- User responsibility: Antivirus, OS security

**Future Mitigations:**
- Virtual keyboard (limited usefulness)
- Biometric authentication
- Hardware security module (HSM)

### Threat 5: Memory Dump Attack

**Attack:** Attacker dumps application memory while running

**Attacker May Find:**
- ⚠️ Plaintext password (if still in memory)
- ⚠️ Encryption key (while in use)
- ⚠️ Decrypted file contents (during export)

**Mitigations:**
- ✅ Clear password from memory after key derivation
- ✅ Close main window clears sensitive data
- ✅ No long-term storage of plaintext
- ❌ Cannot prevent memory access (requires OS privileges)

**Future Mitigations:**
- Memory zeroing (secure_wipe)
- Encrypted memory regions
- Process isolation

### Threat 6: Social Engineering

**Attack:** Trick user into revealing password/favorite food

**Impact:**
- Complete compromise if both revealed
- Password reset if favorite food revealed

**Mitigations:**
- ✅ User education (warnings in UI)
- ✅ No "security questions" (public info)
- ✅ Favorite food is private
- User responsibility: Operational security

---

## ✅ Security Best Practices Implemented

### OWASP Compliance

- ✅ **A02:2021 – Cryptographic Failures**
  - Industry-standard encryption (AES-256)
  - Proper key derivation (PBKDF2 600k iterations)
  - No weak hashing (MD5, SHA1)

- ✅ **A07:2021 – Identification and Authentication Failures**
  - Strong password policy enforced
  - No plaintext password storage
  - Account lockout considerations (future)

- ✅ **A04:2021 – Insecure Design**
  - Zero-knowledge architecture
  - Defense in depth
  - Proper threat modeling

### Cryptographic Guidelines

- ✅ NIST SP 800-132 (PBKDF2)
- ✅ NIST FIPS 197 (AES)
- ✅ OWASP Cryptographic Storage Cheat Sheet
- ✅ 600k PBKDF2 iterations (2023 recommendation)
- ✅ Random IV per encryption
- ✅ Random salt per user

### Code Security

- ✅ No hardcoded secrets
- ✅ No backdoors or master keys
- ✅ Constant-time comparison (timing attack prevention)
- ✅ SQL parameterized queries (injection prevention)
- ✅ Input validation

---

## ⚠️ Known Limitations

### 1. Metadata Not Encrypted
**Impact:** Filenames visible in database
**Reason:** Balance between security and usability
**Future:** Implement filename encryption

### 2. Memory-Resident Secrets
**Impact:** Password/key in memory while app running
**Reason:** Required for operations
**Future:** Secure memory handling

### 3. No Database Encryption
**Impact:** Database readable by anyone with file access
**Reason:** Simplicity (SQLite default)
**Future:** Migrate to SQLCipher

### 4. No Forward Secrecy
**Impact:** Past data compromised if key leaked
**Reason:** File encryption model limitation
**Future:** Consider file-level keys

### 5. Single Factor Authentication
**Impact:** Password-only authentication
**Reason:** Offline app constraint
**Future:** TOTP, hardware keys

---

## 🚀 Future Security Enhancements

### Planned (v2.0):
- [ ] Filename encryption (metadata protection)
- [ ] SQLCipher (encrypted database)
- [ ] Secure memory zeroing
- [ ] Hardware security key support (YubiKey)
- [ ] TOTP two-factor authentication
- [ ] Argon2 key derivation (memory-hard)

### Considering (v3.0):
- [ ] File versioning with encryption
- [ ] Secure file shredding (multi-pass)
- [ ] Encrypted audit logs
- [ ] Biometric authentication
- [ ] End-to-end encrypted sync (optional cloud backup)

---

## 📚 References & Standards

### Encryption Standards:
- NIST FIPS 197: AES Specification
- NIST SP 800-38A: Block Cipher Modes (CBC)
- NIST SP 800-132: PBKDF2 Recommendation

### Security Guidelines:
- OWASP Top 10 (2021)
- OWASP Cryptographic Storage Cheat Sheet
- OWASP Password Storage Cheat Sheet
- CWE-310: Cryptographic Issues

### Iteration Counts:
- OWASP 2023: 600,000 iterations for PBKDF2-SHA256
- 1Password: 650,000 iterations
- LastPass: 600,000 iterations

---

## 🔍 Security Audit Checklist

For independent security review:

### Code Review:
- [ ] No hardcoded secrets
- [ ] Proper random number generation (os.urandom)
- [ ] No weak crypto (MD5, SHA1)
- [ ] SQL parameterized queries
- [ ] Input validation on all user input
- [ ] No insecure deserialization

### Cryptography:
- [ ] AES-256 (not AES-128)
- [ ] CBC mode with random IV
- [ ] PBKDF2 iterations ≥ 600k
- [ ] Random salt per user
- [ ] Key derivation separate from password hash

### Authentication:
- [ ] No plaintext password storage
- [ ] Constant-time password comparison
- [ ] Password policy enforced (8+ chars)
- [ ] Account recovery mechanism secure

### Data Protection:
- [ ] Files encrypted at rest
- [ ] User isolation enforced
- [ ] No sensitive data in logs
- [ ] Secure file deletion (overwrite)

---

**Last Updated:** February 2026
**Security Contact:** [Your Contact Info]
**Vulnerability Reporting:** Please report security issues responsibly.

---

🔒 **LocalVault - Military-Grade Security for Your Files** 🔒
