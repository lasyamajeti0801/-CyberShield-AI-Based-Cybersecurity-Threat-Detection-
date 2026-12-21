# CyberShield Dataset Schemas & Preprocessing Specification

## Supported Public Datasets

Sample CSV fixtures are located in `datasets/samples/` for schema verification:

| Dataset | Sample Fixture | Required Columns | License / Source Note |
|---|---|---|---|
| `CICIDS2017` | `datasets/samples/cicids2017_sample.csv` | `Flow Duration`, `Total Fwd Packets`, `Total Length of Fwd Packets`, `Destination Port`, `Label` | UNB CIC academic dataset |
| `UNSW-NB15` | `datasets/samples/unsw_nb15_sample.csv` | `dur`, `proto`, `sbytes`, `dbytes`, `spkts`, `label` | UNSW Canberra research dataset |
| `NSL-KDD` | `datasets/samples/nsl_kdd_sample.csv` | `duration`, `protocol_type`, `src_bytes`, `dst_bytes`, `num_failed_logins`, `label` | UNB CIC benchmark |
| `CIC-DDoS2019` | `datasets/samples/cic_ddos2019_sample.csv` | `Flow Duration`, `Total Fwd Packets`, `Destination Port`, `Label` | UNB CIC DDoS benchmark |
| `TON_IoT` | `datasets/samples/ton_iot_sample.csv` | `duration`, `proto`, `src_bytes`, `dst_bytes`, `src_pkts`, `label` | UNSW IoT telemetry dataset |

## Canonical Feature Vector (12 Features)

After schema mapping (`map_to_canonical_columns`), CyberShield normalizes records into:
1. `duration`
2. `protocol_type` (mapped integer code)
3. `src_bytes`
4. `dst_bytes`
5. `packet_count`
6. `failed_logins`
7. `syn_flag_count`
8. `ack_flag_count`
9. `dst_port`
10. `bytes_per_packet` (engineered)
11. `byte_ratio` (engineered)
12. `packets_per_second` (engineered)
