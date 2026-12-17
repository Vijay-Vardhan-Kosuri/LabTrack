// ============================================================
// LabTrack Frontend Type Definitions
// ============================================================

// ─── Auth & User ─────────────────────────────────────────────
export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  phone: string
  profile_photo: string | null
  is_active: boolean
  is_email_verified: boolean
  last_login: string | null
  created_at: string
  roles: string[]
  permissions: string[]
}

export interface LoginResponse {
  success: boolean
  data: {
    access: string
    refresh: string
    user: User
  }
}

export type Role =
  | 'super_admin'
  | 'lab_admin'
  | 'receptionist'
  | 'phlebotomist'
  | 'lab_technician'
  | 'pathologist'
  | 'accountant'
  | 'inventory_manager'
  | 'patient'

// ─── Laboratory ───────────────────────────────────────────────
export interface Laboratory {
  id: string
  name: string
  code: string
  registration_number: string
  email: string
  phone: string
  alternate_phone: string
  website: string
  address_line1: string
  address_line2: string
  city: string
  state: string
  pincode: string
  country: string
  is_active: boolean
  timezone: string
  accreditation_body: string
  accreditation_number: string
  accreditation_valid_until: string | null
  logo: string | null
  created_at: string
}

// ─── Patient ──────────────────────────────────────────────────
export interface Patient {
  id: string
  patient_id: string
  laboratory: string
  first_name: string
  last_name: string
  full_name: string
  date_of_birth: string
  age: number
  gender: 'male' | 'female' | 'other'
  blood_group: string
  phone: string
  alternate_phone: string
  email: string
  address_line1: string
  address_line2: string
  city: string
  state: string
  pincode: string
  emergency_contact_name: string
  emergency_contact_phone: string
  emergency_contact_relation: string
  is_active: boolean
  notes: string
  created_at: string
  updated_at: string
  medical_info?: PatientMedicalInfo
  registered_by_name?: string
}

export interface PatientMedicalInfo {
  id: string
  allergies: string
  chronic_conditions: string
  current_medications: string
  past_surgeries: string
  family_history: string
  smoking_status: 'never' | 'former' | 'current'
  alcohol_consumption: 'none' | 'occasional' | 'regular'
  notes: string
}

export interface Doctor {
  id: string
  laboratory: string
  name: string
  specialization: string
  phone: string
  email: string
  registration_number: string
  clinic_name: string
  is_active: boolean
}

// ─── Appointments ─────────────────────────────────────────────
export interface Appointment {
  id: string
  appointment_number: string
  laboratory: string
  patient: string
  patient_name?: string
  appointment_type: 'walk_in' | 'scheduled' | 'home_collection'
  status: 'scheduled' | 'confirmed' | 'checked_in' | 'completed' | 'cancelled' | 'no_show'
  scheduled_date: string
  scheduled_time: string
  reason: string
  notes: string
  created_at: string
}

// ─── Test Catalog ─────────────────────────────────────────────
export interface TestCategory {
  id: string
  laboratory: string
  name: string
  code: string
  category_type: string
  description: string
  is_active: boolean
}

export interface DiagnosticTest {
  id: string
  laboratory: string
  category: string
  category_name: string
  name: string
  code: string
  description: string
  sample_type: string
  specimen_volume: string
  preparation_instructions: string
  processing_time_hours: number
  methodology: string
  result_type: string
  price: string
  is_active: boolean
  is_critical_test: boolean
  reference_ranges?: ReferenceRange[]
}

export interface ReferenceRange {
  id: string
  gender: string
  age_min_years: number | null
  age_max_years: number | null
  normal_min: string | null
  normal_max: string | null
  critical_low: string | null
  critical_high: string | null
  unit: string
  normal_text: string
  normal_range_display: string
}

export interface TestPackage {
  id: string
  laboratory: string
  name: string
  code: string
  description: string
  individual_price: string
  package_price: string
  discount_amount: string
  is_active: boolean
  package_items: TestPackageItem[]
}

export interface TestPackageItem {
  id: string
  test: string
  test_name: string
  test_code: string
}

// ─── Test Orders ──────────────────────────────────────────────
export interface TestOrder {
  id: string
  order_id: string
  laboratory: string
  patient: string
  patient_name: string
  patient_id_display: string
  referring_doctor: string | null
  doctor_name: string | null
  status: 'pending' | 'confirmed' | 'sample_collection' | 'processing' | 'completed' | 'cancelled'
  priority: 'routine' | 'urgent' | 'stat'
  subtotal: string
  discount_amount: string
  total_amount: string
  clinical_notes: string
  cancel_reason: string
  created_by_name: string | null
  created_at: string
  updated_at: string
  items?: TestOrderItem[]
}

export interface TestOrderItem {
  id: string
  item_type: 'test' | 'package'
  test: string | null
  package: string | null
  item_name: string
  quantity: number
  unit_price: string
  discount: string
  line_total: string
}

// ─── Billing ──────────────────────────────────────────────────
export interface Invoice {
  id: string
  invoice_number: string
  laboratory: string
  patient: string
  patient_name: string
  test_order: string
  status: 'draft' | 'issued' | 'paid' | 'partially_paid' | 'overdue' | 'cancelled' | 'refunded'
  subtotal: string
  discount_amount: string
  discount_reason: string
  tax_amount: string
  total_amount: string
  amount_paid: string
  amount_due: string
  due_date: string | null
  notes: string
  created_at: string
  invoice_items?: InvoiceItem[]
  payments?: Payment[]
}

export interface InvoiceItem {
  id: string
  description: string
  quantity: number
  unit_price: string
  discount: string
  line_total: string
}

export interface Payment {
  id: string
  invoice: string
  payment_reference: string
  amount: string
  payment_method: string
  status: string
  transaction_id: string
  notes: string
  paid_at: string
}

export interface Refund {
  id: string
  payment: string
  refund_reference: string
  amount: string
  reason: string
  status: 'pending' | 'approved' | 'processed' | 'rejected'
  created_at: string
}

// ─── Samples ──────────────────────────────────────────────────
export interface Sample {
  id: string
  sample_id: string
  laboratory: string
  test_order: string
  patient: string
  patient_name?: string
  sample_type: string
  container_type: string
  volume_ml: string | null
  status: string
  priority: string
  collection_location: string
  barcode: string | null
  collected_by: string | null
  collected_at: string | null
  received_at: string | null
  accepted_at: string | null
  collection_notes: string
  created_at: string
}

export interface SampleTrackingEvent {
  id: string
  sample: string
  event_type: string
  from_status: string
  to_status: string
  performed_by: string
  performed_by_name?: string
  location: string
  notes: string
  event_at: string
}

// ─── Test Allocation ──────────────────────────────────────────
export interface TestAllocation {
  id: string
  laboratory: string
  test_order: string
  test_order_item: string
  sample: string
  assigned_to: string | null
  assigned_to_name?: string
  department: string | null
  status: 'pending' | 'assigned' | 'in_progress' | 'completed' | 'cancelled'
  priority: string
  assigned_at: string | null
  started_at: string | null
  completed_at: string | null
  notes: string
  created_at: string
}

// ─── Results ──────────────────────────────────────────────────
export interface TestResult {
  id: string
  laboratory: string
  test_order: string
  test_order_item: string
  test: string
  test_name?: string
  sample: string
  performed_by: string | null
  performed_by_name?: string
  status: string
  result_value: string
  result_numeric: string | null
  unit: string
  reference_range_display: string
  is_abnormal: boolean
  is_critical: boolean
  abnormality_indicator: string
  technician_remarks: string
  equipment_used: string | null
  entered_at: string | null
  submitted_at: string | null
  approved_at: string | null
  approved_by: string | null
  rejection_reason: string
  version: number
  created_at: string
}

// ─── Reports ──────────────────────────────────────────────────
export interface DiagnosticReport {
  id: string
  report_number: string
  laboratory: string
  patient: string
  patient_name?: string
  test_order: string
  status: 'draft' | 'pending_approval' | 'approved' | 'released' | 'cancelled'
  generated_by: string | null
  approved_by: string | null
  approved_at: string | null
  released_by: string | null
  released_at: string | null
  pathologist_remarks: string
  pdf_file: string | null
  verification_code: string
  is_critical: boolean
  created_at: string
}

// ─── Equipment ────────────────────────────────────────────────
export interface Equipment {
  id: string
  laboratory: string
  department: string | null
  name: string
  equipment_code: string
  category: string
  manufacturer: string
  model_number: string
  serial_number: string
  installation_date: string | null
  warranty_expiry: string | null
  status: 'active' | 'under_maintenance' | 'out_of_service' | 'decommissioned'
  location: string
  is_active: boolean
}

// ─── Inventory ────────────────────────────────────────────────
export interface InventoryItem {
  id: string
  laboratory: string
  name: string
  item_code: string
  category: string
  unit_of_measure: string
  minimum_stock_level: number
  current_stock_quantity: number
  low_stock_alert: boolean
  is_active: boolean
}

export interface QCRecord {
  id: string
  laboratory: string
  test: string
  test_name?: string
  control_material: string
  control_material_name?: string
  measured_value: string
  status: 'passed' | 'failed' | 'warning'
  corrective_action?: string
  performed_at: string
}

// ─── Notifications ────────────────────────────────────────────
export interface Notification {
  id: string
  notification_type: string
  title: string
  message: string
  is_read: boolean
  read_at: string | null
  reference_type: string
  reference_id: string
  created_at: string
}

// ─── Audit ────────────────────────────────────────────────────
export interface AuditLog {
  id: string
  actor_email: string
  action: string
  resource_type: string
  resource_id: string
  resource_description: string
  changes: Record<string, unknown>
  ip_address: string | null
  status: 'success' | 'failure'
  failure_reason: string
  created_at: string
}

// ─── Shared / Utility ─────────────────────────────────────────
export interface PaginatedResponse<T> {
  count: number
  total_pages: number
  current_page: number
  page_size: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ApiResponse<T> {
  success: boolean
  data: T
  message?: string
}

export interface SelectOption {
  value: string
  label: string
}
