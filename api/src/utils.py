import dotenv
import secrets

from pathlib import Path


ROOT_PATH = Path(__file__).parent.parent


def load_env():
	dotenv.load_dotenv(ROOT_PATH / '.env')


def generate_random_digits_sequence(length: int = 6) -> str:
	return "".join(secrets.choice("0123456789") for _ in range(length))
