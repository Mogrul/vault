import sys
from getpass import getpass

from vault.args import Args
from vault.encryption import Encryption

def get_password() -> str | None:
    is_interactive = sys.stdin.isatty() and sys.stderr.isatty()

    while True:
        if is_interactive:
            password = getpass("Password:")

        else:
            password = input("Password: ")

        if password == "":
            print("Password can't be empty!")
            continue

        if is_interactive:
            retry_password = getpass("Retry password:")

        else:
            retry_password = input("Retry password: ")

        if password != retry_password:
            print("Passwords don't match!")
            continue

        return password

def main():
    args = Args()
    password = get_password()

    if not password:
        return

    encryption = Encryption(password)

    if args.command == "encrypt":
        encryption.encrypt_folder(args.input_folder, args.output_output)

    elif args.command == "decrypt":
        encryption.decrypt_folder(args.input_folder, args.output_output)

if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        pass