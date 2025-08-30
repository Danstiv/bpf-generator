import gzip
import sys
from pathlib import Path

PROFILE_CONTENT = 3
VERSION = 1
ProfileTypeRemote = 2


def _encode_string_length(length: int) -> bytes:
    result = []
    while length >= 0x80:
        result.append(length & 0xFF | 0x80)
        length >>= 7
    result.append(length)
    return bytes(result)


def _encode_string(string: str) -> bytes:
    return _encode_string_length(len(string)) + string.encode()


def _encode_int32(int32: int) -> bytes:
    return int32.to_bytes(4)


def _encode_int64(int64: int) -> bytes:
    return int64.to_bytes(8)


def _encode_bool(boolean: bool) -> bytes:
    return b"\x01" if boolean else b"\x00"


def encode_profile(
    name: str,
    config: str,
    url: str,
    auto_update: bool = True,
    auto_update_interval: int = 60,
) -> bytes:
    last_updated = 452959200000
    result = bytes([PROFILE_CONTENT, VERSION])
    container = (
        _encode_string(name)
        + _encode_int32(ProfileTypeRemote)
        + _encode_string(config)
        + _encode_string(url)
        + _encode_bool(auto_update)
        + _encode_int32(auto_update_interval)
        + _encode_int64(last_updated)
    )
    compressed_container = gzip.compress(container)
    return result + compressed_container


def main():
    print("SFA bpf generator.")
    profile_name = input("Enter profile name: ")
    profile_url = input("Enter profile url: ")
    config_path = Path(input("Enter path to sing-box configuration file: "))
    if not config_path.is_file():
        print("Config file not found")
        return 1
    config_content = config_path.read_bytes().decode()
    profile_content = encode_profile(profile_name, config_content, profile_url)
    profile_path = Path(".") / f"{profile_name}.bpf"
    print(f"bpf file will be written to {profile_path}")
    input("Press enter to continue.")
    profile_path.write_bytes(profile_content)
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
