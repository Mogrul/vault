# Vault

**A lightweight command-line tool to encrypt and decrypt folders using AES-256-GCM and Argon2id.**

Vault is a simple Python utility designed to protect your files with password-based encryption. It uses authenticated encryption to protect file confidentiality and integrity, with Argon2id to derive encryption keys from your password.

## Features

- **AES-256-GCM:** Authenticated encryption to protect file confidentiality and integrity.
- **Argon2id:** Password-based key derivation resistant to brute-force attacks.
- **Folder encryption:** Encrypt entire folders and their contents.
- **Folder decryption:** Restore encrypted folders using the original password.
- **Password protection:** Passwords are requested at runtime rather than stored in plaintext.
- **Cross-platform:** Designed for Windows, Linux, and macOS.
- **Standalone executable:** Prebuilt Windows x64 executable available for download.
- **Destroy Original Content**: The original unencrypted content will be destroyed while encrypting, re-writing the content of the file and deleting it.

## Download

Prebuilt Windows executables are available on the [GitHub Releases](https://github.com/mogrul/vault/releases/latest) page.

**Windows x64**

Download the latest release:

```text
vault-<version>-windows-x64.exe
```

No Python installation is required when using the standalone executable.

## Requirements

For running from source:

- Python 3.15 or later
- [uv](https://docs.astral.sh/uv/)

## Installation

### Windows (Standalone)

1. Visit the [GitHub Releases](https://github.com/mogrul/vault/releases/latest) page.
2. Download the latest Windows x64 executable.
3. Open a terminal in the download directory.
4. Run the executable.

### From source

Clone the repository:

```bash
git clone https://github.com/mogrul/vault
cd vault
```

Install dependencies:

```bash
uv sync
```

## Usage

Vault provides two commands: `encrypt` and `decrypt`.

### Encrypt a folder

Using the Windows executable:

```powershell
.\vault-0.1.0-windows-x64.exe encrypt .\documents .\encrypted
```

Using Python:

```bash
uv run vault encrypt ./documents ./encrypted
```

You will be prompted to enter your encryption password.

### Decrypt a folder

Using the Windows executable:

```powershell
.\vault-0.1.0-windows-x64.exe decrypt .\encrypted .\recovered
```

Using Python:

```bash
uv run vault decrypt ./encrypted ./recovered
```

Enter the same password used during encryption.

### Get help

```bash
vault --help
```

## Security

Vault uses modern cryptographic primitives:

| Component | Algorithm |
|---|---|
| Encryption | AES-256-GCM |
| Key derivation | Argon2id |
| Key size | 256 bits |
| Salt | Random 128-bit |
| Nonce | Random 96-bit |
| Authentication tag | 128-bit |

Each encryption operation generates a new random salt and nonce.

AES-GCM provides authenticated encryption, meaning encrypted data is verified before it is decrypted.

### Security considerations

- Use a strong, unique password.
- Keep your password safe. There is no password recovery mechanism.
- Never modify encrypted data manually.
- Keep backups of important files.
- Verify that encrypted files can be successfully decrypted before deleting originals.
- Secure deletion cannot be guaranteed on SSDs and some modern filesystems.

## Development

Install development dependencies:

```bash
uv sync --group dev
```

### Build a Windows executable

Using PyInstaller:

```bash
uv run pyinstaller --onefile --name vault src/vault.py
```

The executable will be generated in the `dist` directory.

Adjust the entry-point path if your project uses a different source layout.

## License

Vault is distributed under the MIT License.

See [LICENSE](LICENSE) for more information.

## Disclaimer

Vault is provided "AS IS", without warranty of any kind.

Always maintain backups of important data. The authors are not responsible for lost files, forgotten passwords, or data corruption resulting from the use of this software.