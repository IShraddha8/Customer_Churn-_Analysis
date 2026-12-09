"""Shared paths and constants for the churn project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data" / "raw" / "Customer_Data.csv"
CLEAN_CSV = ROOT / "data" / "processed" / "churn_clean.csv"
VIS_DIR = ROOT / "visualizations"
ASSETS_DIR = ROOT / "assets"
REPORTS_DIR = ROOT / "reports"
MODELS_DIR = ROOT / "models"

RANDOM_STATE = 42
RISK_THRESHOLD = 0.50       # probability at/above which a customer is flagged
CRITICAL_THRESHOLD = 0.80   # "Critical" risk tier

# Columns that describe the outcome and must never be used as model inputs (leakage).
LEAKAGE_COLS = ["Customer_Status", "Churn_Category", "Churn_Reason", "Churned"]
ID_COL = "Customer_ID"
