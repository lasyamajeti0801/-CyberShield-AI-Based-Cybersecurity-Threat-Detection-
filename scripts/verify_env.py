"""Verify required Python packages and environment settings for CyberShield."""
import importlib
import sys

REQUIRED_MODULES = [
    "django",
    "rest_framework",
    "rest_framework_simplejwt",
    "sklearn",
    "xgboost",
    "pandas",
    "numpy",
    "joblib",
    "reportlab",
]


def main() -> int:
    missing = []
    for mod in REQUIRED_MODULES:
        try:
            importlib.import_module(mod)
        except ImportError:
            missing.append(mod)
    if missing:
        print(f"Missing required modules: {', '.join(missing)}", file=sys.stderr)
        return 1
    print("CyberShield environment verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
