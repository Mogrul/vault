import base64
import json
import os
import secrets
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from argon2.low_level import hash_secret_raw, Type
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b"PYGCM001"
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32

TIME_COST = 3
MEMORY_COST = 65536 # 64 MB
PARALLELISM = 4

def _derive_key(password: str, salt: bytes) -> bytes:
    return hash_secret_raw(
        secret=password.encode("utf-8"),
        salt=salt,
        time_cost=TIME_COST,
        memory_cost=MEMORY_COST,
        parallelism=PARALLELISM,
        hash_len=KEY_SIZE,
        type=Type.ID
    )

def _destroy_file(input_file: Path) -> None:
    if not input_file.is_file():
        return

    file_size = input_file.stat().st_size

    with input_file.open("r+b") as f:
        f.write(b"\x00" * file_size)
        f.flush()

    input_file.unlink(missing_ok=True)

class Encryption:
    def __init__(self, password: str):
        self._password = password
        self._encrypted_strings = {}
        self._decrypted_strings = {}

    def encrypt_file(self, input_file: Path) -> bytes:
        salt = os.urandom(SALT_SIZE)
        nonce = os.urandom(NONCE_SIZE)
        key = _derive_key(self._password, salt)

        plaintext = input_file.read_bytes()

        return MAGIC + salt + nonce + AESGCM(key).encrypt(nonce, plaintext, MAGIC)

    def decrypt_file(self, input_file: Path) -> bytes:
        ciphertext = input_file.read_bytes()
        header_size = len(MAGIC) + SALT_SIZE + NONCE_SIZE

        if len(ciphertext) < header_size + 16:
            raise ValueError("Invalid or incomplete encrypted file.")

        magic = ciphertext[:len(MAGIC)]

        if magic != MAGIC:
            raise ValueError("Invalid file format.")

        offset = len(MAGIC)

        salt = ciphertext[offset:offset + SALT_SIZE]
        offset += SALT_SIZE

        nonce = ciphertext[offset:offset + NONCE_SIZE]
        offset += NONCE_SIZE

        ciphertext = ciphertext[offset:]
        key = _derive_key(self._password, salt)

        try:
            return AESGCM(key).decrypt(nonce, ciphertext, MAGIC)

        except Exception as e:
            raise ValueError(
                "Decryption failed: wrong password or corrupted file."
            ) from e

    def encrypt_string(self, string: str) -> str:
        salt = os.urandom(SALT_SIZE)
        nonce = os.urandom(NONCE_SIZE)
        key = _derive_key(self._password, salt)
        ciphertext = AESGCM(key).encrypt(nonce, string.encode("utf-8"), None)

        return base64.urlsafe_b64encode(salt + nonce + ciphertext).decode("ascii")

    def decrypt_string(self, string: str) -> str:
        ciphertext = base64.urlsafe_b64decode(string)

        if len(ciphertext) < SALT_SIZE + NONCE_SIZE + 16:
            raise ValueError("Invalid encrypted string.")

        salt = ciphertext[:SALT_SIZE]
        nonce = ciphertext[SALT_SIZE:SALT_SIZE + NONCE_SIZE]
        ciphertext = ciphertext[SALT_SIZE + NONCE_SIZE:]
        key = _derive_key(self._password, salt)

        return AESGCM(key).decrypt(nonce, ciphertext, None).decode("utf-8")

    def encrypt_folder(self, input_folder: Path, output_folder: Path) -> None:
        input_files = [
            f for f in input_folder.rglob("*")
            if f.is_file()
        ]
        mappings = {}
        encrypted = 0

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(
                    self._encrypt_file_task,
                    input_file,
                    input_folder,
                    output_folder
                ): input_file
                for input_file in input_files
            }

            for future in as_completed(futures):
                input_file = futures[future]

                try:
                    result = future.result()

                except Exception as e:
                    print(f"Error encrypting {input_file}: {e}")
                    continue

                mappings.update(result)

                encrypted += 1
                print(f"Encrypted {encrypted}/{len(input_files)} files.")

        with open(output_folder / "mappings.json", "w") as f:
            json.dump(mappings, f, indent=4)

        if len(list(input_folder.rglob("*"))) == 0:
            shutil.rmtree(input_folder)

    def decrypt_folder(self, input_folder: Path, output_folder: Path) -> None:
        input_files = [
            f for f in input_folder.rglob("*.enc")
            if f.is_file()
        ]
        mappings = json.loads(Path(input_folder / "mappings.json").read_text())
        decrypted = 0

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(
                    self._decrypt_file_task,
                    input_file,
                    input_folder,
                    output_folder,
                    mappings
                ): input_file
                for input_file in input_files
            }

            for future in as_completed(futures):
                input_file = futures[future]

                try:
                    result = future.result()

                except Exception as e:
                    print(f"Error decrypting {input_file}: {e}")
                    continue

                decrypted += 1
                print(f"Decrypted {decrypted}/{len(input_files)} files.")

    def _decrypt_file_task(
            self,
            input_file: Path,
            input_folder: Path,
            output_folder: Path,
            mappings: dict[str, str],
    ) -> None:
        plaintext_destination = Path()

        for random_parent_name in reversed(input_file.relative_to(input_folder).parents):
            if not random_parent_name.name: continue

            if random_parent_name in self._decrypted_strings:
                plaintext_parent_name = self._decrypted_strings[random_parent_name.name]

            else:
                ciphertext_parent_name = mappings[random_parent_name.name]
                plaintext_parent_name = self.decrypt_string(ciphertext_parent_name)
                self._decrypted_strings[random_parent_name.name] = plaintext_parent_name

            plaintext_destination = plaintext_destination / plaintext_parent_name

        ciphertext_name = mappings[input_file.name[:-4]]
        plaintext_name = self.decrypt_string(ciphertext_name)
        destination = output_folder / plaintext_destination / plaintext_name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(self.decrypt_file(input_file))

    def _encrypt_file_task(
            self,
            input_file: Path,
            input_folder: Path,
            output_folder: Path,
    ) -> dict[str, str]:
        mappings = {}
        encrypted_destination = Path()

        for plaintext_parent in reversed(input_file.relative_to(input_folder).parents):
            if not plaintext_parent.name: continue

            if plaintext_parent.name in self._encrypted_strings:
                random_parent_name, ciphertext_parent = self._encrypted_strings[plaintext_parent.name]

            else:
                random_parent_name = secrets.token_hex(12)
                ciphertext_parent = self.encrypt_string(plaintext_parent.name)
                self._encrypted_strings[plaintext_parent.name] = random_parent_name, ciphertext_parent

            mappings[random_parent_name] = ciphertext_parent
            encrypted_destination = encrypted_destination / random_parent_name

        random_name = secrets.token_hex(12)
        ciphertext_name = self.encrypt_string(input_file.name)
        mappings[random_name] = ciphertext_name

        destination = output_folder / encrypted_destination / (random_name + ".enc")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(self.encrypt_file(input_file))

        _destroy_file(input_file)

        return mappings