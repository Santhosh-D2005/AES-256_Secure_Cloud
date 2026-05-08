# Forward Secure Public Key Encryption with AES-256

A secure Cloud Storage and File Sharing system built with Django and MySQL, featuring high-grade **AES-256 bit encryption** and a multi-layered access control mechanism.

## 🛡️ Security Architecture
This project implements a 5-layer security model to ensure maximum data privacy:

1.  **User Authentication:** Standard secure login for every user.
2.  **AES-256 Encryption:** Every file uploaded is encrypted using **Advanced Encryption Standard (256-bit)** in CBC mode before being saved to the cloud disk.
3.  **Admin Gatekeeper:** Users must request and receive a unique **Security Token** from the admin to browse available files.
4.  **Owner Approval:** Even with a token, a user cannot access a file without the explicit **Acceptance** of the file owner.
5.  **Dual-Key Verification:** To decrypt and view a file, the requester must provide both the **AES File Key** and a generated **Secret Key** sent via secure email.

## 🚀 Installation & Setup

### Prerequisites
*   Python 3.10.x
*   MySQL 8.0 (Command Line Client or Workbench)

### 1. Database Configuration
Open your MySQL Command Line Client and create the database:
`sql
CREATE DATABASE IF NOT EXISTS forward_secure_public_key_encry;
`

### 2. Running the Project
Navigate to the project folder and use the dedicated virtual environment:
`powershell
cd C:\AES-256
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
`

## 📂 Project Workflow

### For Users:
1.  **Register/Login:** Create a profile with an image.
2.  **Upload:** Upload files (optimized for text-based data). Files are automatically encrypted using AES-256.
3.  **Token Request:** Request a browsing token from the Admin.
4.  **Search & Request:** Once the token is verified, search for files uploaded by others and send a "Request."
5.  **Verify & Decrypt:** Once the owner accepts, check your email for the keys. Go to "Requested Files," click **Verify**, enter the keys, and view the decrypted content.

### For Admin (Cloud Server):
1.  **URL:** /mainapp/cloud-server (User: dmin / Pass: dmin)
2.  **Token Management:** Approve or Reject security tokens for users.
3.  **File Management:** Monitor all files uploaded to the secure cloud.

## 🛠️ Tech Stack
*   **Backend:** Django 4.2
*   **Database:** MySQL 8.0
*   **Security:** Cryptography (Hazmat primitives for AES-256)
*   **Frontend:** Bootstrap, HTML5, CSS3, JavaScript

---
*Developed with Advanced AES-256 Security Standards.*
