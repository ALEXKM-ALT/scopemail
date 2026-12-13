"""Is the server up, and is my key working?  Needs a key with the console.access scope.

    python 01_hello.py
"""

from scopemail_client import Client, ScopemailError


def main() -> None:
    api = Client.from_env()
    print('liveness:', api.health())  # no key needed
    try:
        status = api.status()  # needs the key
    except ScopemailError as exc:
        raise SystemExit(f'The key was refused: {exc}') from exc
    print(f"ok={status['ok']}  domains={status['domains']}  mailboxes={status['mailboxes']}")


if __name__ == '__main__':
    main()
