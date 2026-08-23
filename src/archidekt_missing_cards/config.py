from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CliConfig:
    cookie_file: Path
    cookie_format: str = "netscape"
    verbose: bool = False
    base_url: str = "https://archidekt.com"
    owner_username: str = "jhonattlima@gmail.com"
