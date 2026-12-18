"""Public cybersecurity dataset schemas, validation, and synthetic benchmark generator."""
from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

CANONICAL_FEATURES: List[str] = [
    "duration",
    "protocol_type",
    "src_bytes",
    "dst_bytes",
    "packet_count",
    "failed_logins",
    "syn_flag_count",
    "ack_flag_count",
    "dst_port",
    "bytes_per_packet",
    "byte_ratio",
    "packets_per_second",
]

BASE_RAW_FEATURES: List[str] = [
    "duration",
    "protocol_type",
    "src_bytes",
    "dst_bytes",
    "packet_count",
    "failed_logins",
    "syn_flag_count",
    "ack_flag_count",
    "dst_port",
]


@dataclass(frozen=True)
class DatasetSpec:
    name: str
    description: str
    license_note: str
    expected_columns: Tuple[str, ...]
    label_column: str
    column_aliases: Dict[str, str]


DATASET_SPECS: Dict[str, DatasetSpec] = {
    "CICIDS2017": DatasetSpec(
        name="CICIDS2017",
        description="Canadian Institute for Cybersecurity Intrusion Detection Evaluation Dataset",
        license_note="Public academic dataset (CIC/UNB); verify institutional terms before redistribution.",
        expected_columns=("Flow Duration", "Total Fwd Packets", "Total Length of Fwd Packets", "Destination Port", "Label"),
        label_column="Label",
        column_aliases={
            "Flow Duration": "duration",
            "Protocol": "protocol_type",
            "Total Length of Fwd Packets": "src_bytes",
            "Total Length of Bwd Packets": "dst_bytes",
            "Total Fwd Packets": "packet_count",
            "SYN Flag Count": "syn_flag_count",
            "ACK Flag Count": "ack_flag_count",
            "Destination Port": "dst_port",
            "Label": "label",
        },
    ),
    "UNSW-NB15": DatasetSpec(
        name="UNSW-NB15",
        description="UNSW Canberra Cyber Range network intrusion benchmark dataset",
        license_note="Public research dataset (UNSW Canberra); research/educational license.",
        expected_columns=("dur", "proto", "sbytes", "dbytes", "spkts", "label"),
        label_column="label",
        column_aliases={
            "dur": "duration",
            "proto": "protocol_type",
            "sbytes": "src_bytes",
            "dbytes": "dst_bytes",
            "spkts": "packet_count",
            "sttl": "syn_flag_count",
            "dttl": "ack_flag_count",
            "dsport": "dst_port",
            "label": "label",
        },
    ),
    "NSL-KDD": DatasetSpec(
        name="NSL-KDD",
        description="Refined KDD'99 benchmark dataset without redundant records",
        license_note="Public benchmark dataset (UNB CIC).",
        expected_columns=("duration", "protocol_type", "src_bytes", "dst_bytes", "num_failed_logins", "label"),
        label_column="label",
        column_aliases={
            "duration": "duration",
            "protocol_type": "protocol_type",
            "src_bytes": "src_bytes",
            "dst_bytes": "dst_bytes",
            "count": "packet_count",
            "num_failed_logins": "failed_logins",
            "serror_rate": "syn_flag_count",
            "srv_count": "ack_flag_count",
            "label": "label",
        },
    ),
    "CIC-DDoS2019": DatasetSpec(
        name="CIC-DDoS2019",
        description="CIC DDoS reflection and exploitation evaluation dataset",
        license_note="Public academic dataset (CIC/UNB).",
        expected_columns=("Flow Duration", "Total Fwd Packets", "Destination Port", "Label"),
        label_column="Label",
        column_aliases={
            "Flow Duration": "duration",
            "Protocol": "protocol_type",
            "Total Length of Fwd Packets": "src_bytes",
            "Total Length of Bwd Packets": "dst_bytes",
            "Total Fwd Packets": "packet_count",
            "SYN Flag Count": "syn_flag_count",
            "ACK Flag Count": "ack_flag_count",
            "Destination Port": "dst_port",
            "Label": "label",
        },
    ),
    "TON_IoT": DatasetSpec(
        name="TON_IoT",
        description="UNSW IoT/IIoT telemetry and network intrusion dataset",
        license_note="Public research dataset (UNSW Canberra).",
        expected_columns=("duration", "proto", "src_bytes", "dst_bytes", "src_pkts", "label"),
        label_column="label",
        column_aliases={
            "duration": "duration",
            "proto": "protocol_type",
            "src_bytes": "src_bytes",
            "dst_bytes": "dst_bytes",
            "src_pkts": "packet_count",
            "dst_port": "dst_port",
            "label": "label",
        },
    ),
}


def validate_dataset_schema(df: pd.DataFrame, dataset_name: str | None = None) -> Dict[str, object]:
    """Validate uploaded DataFrame against either canonical schema or named public dataset schema."""
    if df is None or df.empty:
        return {"valid": False, "errors": ["Dataset is empty."], "detected_schema": None}

    cols = set(str(c).strip() for c in df.columns)
    errors: List[str] = []

    if dataset_name and dataset_name in DATASET_SPECS:
        spec = DATASET_SPECS[dataset_name]
        # Accept either raw dataset columns OR already-normalized canonical columns
        missing_raw = [c for c in spec.expected_columns if c not in cols]
        canonical_ok = {"duration", "src_bytes", "dst_bytes"}.issubset(cols)
        if missing_raw and not canonical_ok:
            errors.append(
                f"Dataset does not match {dataset_name} required columns: missing {missing_raw}"
            )
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "detected_schema": dataset_name if not missing_raw else "CANONICAL",
            "row_count": int(len(df)),
            "column_count": int(len(df.columns)),
        }

    # Auto-detect canonical or supported schemas
    if {"duration", "src_bytes", "dst_bytes"}.issubset(cols):
        return {
            "valid": True,
            "errors": [],
            "detected_schema": "CANONICAL",
            "row_count": int(len(df)),
            "column_count": int(len(df.columns)),
        }

    for name, spec in DATASET_SPECS.items():
        if all(c in cols for c in spec.expected_columns):
            return {
                "valid": True,
                "errors": [],
                "detected_schema": name,
                "row_count": int(len(df)),
                "column_count": int(len(df.columns)),
            }

    return {
        "valid": False,
        "errors": ["Unrecognized schema. Provide canonical CyberShield columns or CICIDS2017/UNSW-NB15/NSL-KDD/CIC-DDoS2019/TON_IoT columns."],
        "detected_schema": None,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
    }


def map_to_canonical_columns(df: pd.DataFrame, dataset_name: str | None = None) -> pd.DataFrame:
    """Normalize public dataset column names into CyberShield canonical columns."""
    out = df.copy()
    out.columns = [str(c).strip() for c in out.columns]

    if dataset_name and dataset_name in DATASET_SPECS:
        aliases = DATASET_SPECS[dataset_name].column_aliases
        out = out.rename(columns={k: v for k, v in aliases.items() if k in out.columns})
    else:
        for spec in DATASET_SPECS.values():
            if all(c in out.columns for c in spec.expected_columns):
                out = out.rename(columns={k: v for k, v in spec.column_aliases.items() if k in out.columns})
                break

    for col in BASE_RAW_FEATURES:
        if col not in out.columns:
            out[col] = 0 if col != "protocol_type" else "TCP"

    if "label" not in out.columns:
        out["label"] = "NORMAL"

    return out


def generate_synthetic_network_dataset(n_samples: int = 800, seed: int = 42) -> pd.DataFrame:
    """Generate deterministic synthetic network flow records across normal and threat categories."""
    rng = np.random.default_rng(seed)
    n_normal = int(n_samples * 0.55)
    n_dos = int(n_samples * 0.15)
    n_brute = int(n_samples * 0.12)
    n_botnet = int(n_samples * 0.10)
    n_probe = n_samples - (n_normal + n_dos + n_brute + n_botnet)

    def _make_block(count: int, label: str, **kw) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "duration": np.clip(rng.normal(kw["dur_m"], kw["dur_s"], count), 0.01, 3600.0),
                "protocol_type": rng.choice(kw["protos"], size=count),
                "src_bytes": np.clip(rng.normal(kw["sb_m"], kw["sb_s"], count), 0, 5_000_000).astype(int),
                "dst_bytes": np.clip(rng.normal(kw["db_m"], kw["db_s"], count), 0, 5_000_000).astype(int),
                "packet_count": np.clip(rng.normal(kw["pkt_m"], kw["pkt_s"], count), 1, 100_000).astype(int),
                "failed_logins": np.clip(rng.poisson(kw["fail_m"], count), 0, 100),
                "syn_flag_count": np.clip(rng.poisson(kw["syn_m"], count), 0, 1000),
                "ack_flag_count": np.clip(rng.poisson(kw["ack_m"], count), 0, 1000),
                "dst_port": rng.choice(kw["ports"], size=count),
                "label": label,
            }
        )

    blocks = [
        _make_block(
            n_normal,
            "NORMAL",
            dur_m=4.5, dur_s=2.0, protos=["TCP", "UDP", "HTTPS"],
            sb_m=1400, sb_s=600, db_m=3200, db_s=1200,
            pkt_m=18, pkt_s=6, fail_m=0.05, syn_m=1.2, ack_m=8.0,
            ports=[80, 443, 53, 8080],
        ),
        _make_block(
            n_dos,
            "DOS",
            dur_m=0.4, dur_s=0.2, protos=["TCP", "UDP"],
            sb_m=64000, sb_s=18000, db_m=120, db_s=80,
            pkt_m=950, pkt_s=250, fail_m=0.1, syn_m=420, ack_m=3,
            ports=[80, 443],
        ),
        _make_block(
            n_brute,
            "BRUTE_FORCE",
            dur_m=12.0, dur_s=4.0, protos=["TCP", "SSH"],
            sb_m=900, sb_s=250, db_m=450, db_s=180,
            pkt_m=34, pkt_s=10, fail_m=14, syn_m=6, ack_m=12,
            ports=[22, 3389, 21],
        ),
        _make_block(
            n_botnet,
            "BOTNET",
            dur_m=180.0, dur_s=45.0, protos=["TCP", "HTTP"],
            sb_m=4800, sb_s=1400, db_m=18500, db_s=4500,
            pkt_m=140, pkt_s=35, fail_m=0.5, syn_m=14, ack_m=60,
            ports=[6667, 8443, 443],
        ),
        _make_block(
            n_probe,
            "SUSPICIOUS_SCAN",
            dur_m=0.15, dur_s=0.08, protos=["TCP", "ICMP"],
            sb_m=180, sb_s=60, db_m=40, db_s=30,
            pkt_m=4, pkt_s=2, fail_m=0.2, syn_m=28, ack_m=0.2,
            ports=[23, 445, 1433, 5432, 6379],
        ),
    ]
    combined = pd.concat(blocks, ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    return combined
