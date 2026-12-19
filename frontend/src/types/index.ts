export type UserRole =
  | 'SUPER_ADMIN'
  | 'SECURITY_ADMIN'
  | 'SECURITY_ANALYST'
  | 'INCIDENT_MANAGER'
  | 'VIEWER';

export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  role_display: string;
  department: string;
  job_title: string;
  mfa_enabled: boolean;
  last_login_ip?: string | null;
  is_active: boolean;
  is_locked: boolean;
  last_login?: string | null;
  created_at: string;
}

export interface UserSession {
  id: string;
  ip_address: string | null;
  user_agent: string;
  device_label: string;
  revoked: boolean;
  created_at: string;
  last_seen_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface DashboardSummary {
  kpis: {
    total_monitored_events: number;
    detected_threats: number;
    critical_alerts: number;
    active_incidents: number;
    resolved_incidents: number;
    network_risk_score: number;
    risk_level: string;
  };
  risk_breakdown: {
    overall_score: number;
    risk_level: string;
    components: Record<string, number>;
    weights: Record<string, number>;
  };
  threat_severity_distribution: Array<{ severity: string; count: number }>;
  detection_trends: Array<{ date: string; prediction: string; count: number }>;
  recent_activities: Array<{
    id: string;
    actor_username: string;
    category: string;
    action: string;
    status: string;
    created_at: string;
  }>;
  model_performance_metrics: MLModelVersion[];
}

export interface NetworkTrafficLog {
  id: string;
  timestamp: string;
  source_ip: string;
  destination_ip: string;
  source_port: number;
  destination_port: number;
  protocol: string;
  duration: number;
  src_bytes: number;
  dst_bytes: number;
  total_bytes: number;
  packet_count: number;
  failed_logins: number;
  syn_flag_count: number;
  ack_flag_count: number;
  status: 'NORMAL' | 'SUSPICIOUS' | 'MALICIOUS';
  threat_category: string;
  confidence_score: number;
  dataset_source: string;
}

export interface DatasetRecord {
  id: string;
  name: string;
  dataset_type: string;
  file_name: string;
  row_count: number;
  column_count: number;
  is_valid: boolean;
  validation_report: Record<string, unknown>;
  created_at: string;
}

export interface MLModelVersion {
  id: string;
  name: string;
  version: string;
  algorithm: string;
  task_type: string;
  dataset_name: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number | null;
  false_positive_rate: number;
  inference_latency_ms: number;
  confusion_matrix?: { tn: number; fp: number; fn: number; tp: number };
  is_active: boolean;
  created_at?: string;
}

export interface ThreatDetectionEvent {
  id: string;
  source_ip: string;
  destination_ip: string;
  protocol: string;
  prediction: string;
  threat_category: string;
  confidence: number;
  risk_probability: number;
  model_name: string;
  features: Record<string, number>;
  created_at: string;
}

export interface AnomalyEvent {
  id: string;
  source_ip: string;
  detector_type: string;
  anomaly_score: number;
  threshold_used: number;
  is_anomaly: boolean;
  severity: string;
  summary: string;
  features: Record<string, number>;
  created_at: string;
}

export interface ExplanationResponse {
  prediction: string;
  confidence: number;
  risk_probability: number;
  shap_attributions: Record<string, number> | null;
  lime_attributions: Record<string, number> | null;
  contributing_risk_factors: Array<{
    feature: string;
    impact: number;
    direction: string;
    raw_value: number;
  }>;
  model_limitations: string[];
  model: {
    id: string;
    name: string;
    algorithm: string;
    version: string;
  };
}

export interface PhishingAnalysis {
  id: string;
  input_type: string;
  subject_or_url: string;
  risk_score: number;
  risk_category: string;
  confidence: number;
  suspicious_indicators: string[];
  recommended_actions: string[];
  created_at: string;
}

export interface MalwareMetadataAnalysis {
  id: string;
  file_name: string;
  file_extension: string;
  file_size_bytes: number;
  entropy: number;
  imported_dlls_count: number;
  suspicious_api_count: number;
  section_count: number;
  has_signature: boolean;
  risk_score: number;
  risk_category: string;
  confidence: number;
  contributing_indicators: string[];
  created_at: string;
}

export interface UserBehaviorEvent {
  id: string;
  username: string;
  source_ip: string;
  device_fingerprint: string;
  location: string;
  login_hour: number;
  failed_attempts: number;
  uba_risk_score: number;
  is_anomalous: boolean;
  anomaly_flags: string[];
  event_time: string;
}

export interface SecurityAlert {
  id: string;
  title: string;
  description: string;
  category: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO';
  status: 'OPEN' | 'ACKNOWLEDGED' | 'RESOLVED';
  source_ip: string | null;
  target_asset: string;
  confidence_score: number;
  acknowledged_by_username: string;
  resolved_by_username: string;
  resolution_note: string;
  created_at: string;
}

export interface SecurityIncident {
  id: string;
  title: string;
  description: string;
  priority: 'P1' | 'P2' | 'P3' | 'P4';
  status: 'OPEN' | 'INVESTIGATING' | 'CONTAINED' | 'RESOLVED' | 'CLOSED';
  category: string;
  affected_asset: string;
  assigned_to: string | null;
  assigned_to_username: string;
  created_by_username: string;
  resolution_report: string;
  created_at: string;
  notes: Array<{
    id: string;
    author_username: string;
    content: string;
    created_at: string;
  }>;
  timeline: Array<{
    id: string;
    event_type: string;
    description: string;
    actor_username: string;
    created_at: string;
  }>;
}

export interface VulnerabilityItem {
  id: string;
  cve_id: string;
  title: string;
  category: string;
  cvss_score: number;
  severity: string;
  asset_name: string;
  description: string;
  remediation_recommendation: string;
  remediation_status: 'OPEN' | 'IN_PROGRESS' | 'REMEDIATED' | 'ACCEPTED_RISK';
  discovered_at: string;
}

export interface AssetItem {
  id: string;
  device_name: string;
  ip_address: string | null;
  asset_type: string;
  operating_system: string;
  owner: string;
  department: string;
  criticality: string;
  status: string;
  security_risk_level: string;
  risk_score: number;
}

export interface ThreatIndicatorItem {
  id: string;
  indicator_type: string;
  value: string;
  category: string;
  severity: string;
  confidence: number;
  source_feed: string;
  description: string;
  is_active: boolean;
  last_seen: string;
}

export interface SecurityReportItem {
  id: string;
  title: string;
  report_type: string;
  period_start: string;
  period_end: string;
  summary_metrics: Record<string, string | number>;
  generated_by_username: string;
  created_at: string;
}

export interface AuditLogItem {
  id: string;
  actor_username: string;
  category: string;
  action: string;
  target_type: string;
  target_id: string;
  ip_address: string | null;
  status: string;
  details: Record<string, unknown>;
  created_at: string;
}

export interface SystemConfig {
  id: number;
  organization_name: string;
  anomaly_threshold: number;
  intrusion_confidence_threshold: number;
  risk_weight_threat: number;
  risk_weight_anomaly: number;
  risk_weight_asset: number;
  risk_weight_vuln: number;
  data_retention_days: number;
  email_notifications: boolean;
  realtime_alerts_enabled: boolean;
  enforce_mfa_admins: boolean;
  auto_lockout_threshold: number;
  security_policy_notes: string;
  updated_at: string;
}
