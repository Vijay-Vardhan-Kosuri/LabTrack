import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import ProtectedRoute from './routes/ProtectedRoute'
import MainLayout from './layouts/MainLayout'

import LoginPage from './modules/auth/LoginPage'
import RegisterPage from './modules/auth/RegisterPage'
import ForgotPasswordPage from './modules/auth/ForgotPasswordPage'
import ProfilePage from './modules/auth/ProfilePage'
import UnauthorizedPage from './modules/auth/UnauthorizedPage'
import NotFoundPage from './modules/auth/NotFoundPage'

import DashboardPage from './modules/analytics/DashboardPage'
import PatientsListPage from './modules/patients/PatientsListPage'
import PatientRegisterPage from './modules/patients/PatientRegisterPage'
import PatientDetailPage from './modules/patients/PatientDetailPage'
import PatientEditPage from './modules/patients/PatientEditPage'
import AppointmentsPage from './modules/appointments/AppointmentsPage'
import TestCatalogPage from './modules/testcatalog/TestCatalogPage'
import TestOrdersPage from './modules/orders/TestOrdersPage'
import CreateOrderPage from './modules/orders/CreateOrderPage'
import TestOrderDetailPage from './modules/orders/TestOrderDetailPage'
import BillingPage from './modules/billing/BillingPage'
import InvoiceDetailPage from './modules/billing/InvoiceDetailPage'
import SampleCollectionPage from './modules/samples/SampleCollectionPage'
import SampleTrackingPage from './modules/samples/SampleTrackingPage'
import TestAllocationPage from './modules/laboratory/TestAllocationPage'
import TechnicianWorkspacePage from './modules/laboratory/TechnicianWorkspacePage'
import ReportVerificationPage from './modules/reports/ReportVerificationPage'
import ReportsPage from './modules/reports/ReportsPage'
import EquipmentPage from './modules/equipment/EquipmentPage'
import InventoryPage from './modules/inventory/InventoryPage'
import QualityControlPage from './modules/qc/QualityControlPage'
import NotificationsPage from './modules/notifications/NotificationsPage'
import UserManagementPage from './modules/admin/UserManagementPage'
import RolesPermissionsPage from './modules/admin/RolesPermissionsPage'
import AuditLogsPage from './modules/audit/AuditLogsPage'
import SettingsPage from './modules/admin/SettingsPage'

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/unauthorized" element={<UnauthorizedPage />} />

        {/* Protected routes inside MainLayout */}
        <Route
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/profile" element={<ProfilePage />} />

          {/* Patients */}
          <Route
            path="/patients"
            element={
              <ProtectedRoute
                roles={[
                  'super_admin',
                  'lab_admin',
                  'receptionist',
                  'phlebotomist',
                  'lab_technician',
                  'pathologist',
                  'accountant',
                ]}
              >
                <PatientsListPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/patients/register"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'receptionist']}>
                <PatientRegisterPage />
              </ProtectedRoute>
            }
          />
          <Route path="/patients/:id" element={<PatientDetailPage />} />
          <Route
            path="/patients/:id/edit"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'receptionist']}>
                <PatientEditPage />
              </ProtectedRoute>
            }
          />

          {/* Appointments & Catalog & Orders */}
          <Route path="/appointments" element={<AppointmentsPage />} />
          <Route path="/test-catalog" element={<TestCatalogPage />} />
          <Route path="/orders" element={<TestOrdersPage />} />
          <Route path="/orders/create" element={<CreateOrderPage />} />
          <Route path="/orders/:id" element={<TestOrderDetailPage />} />

          {/* Billing */}
          <Route
            path="/billing"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'receptionist', 'accountant']}>
                <BillingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/billing/:id"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'receptionist', 'accountant']}>
                <InvoiceDetailPage />
              </ProtectedRoute>
            }
          />

          {/* Samples & Laboratory */}
          <Route path="/samples" element={<SampleCollectionPage />} />
          <Route path="/sample-tracking" element={<SampleTrackingPage />} />
          <Route
            path="/test-allocation"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'lab_technician']}>
                <TestAllocationPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/workspace"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'lab_technician']}>
                <TechnicianWorkspacePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/report-verification"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'pathologist']}>
                <ReportVerificationPage />
              </ProtectedRoute>
            }
          />
          <Route path="/reports" element={<ReportsPage />} />

          {/* Operations */}
          <Route
            path="/equipment"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'lab_technician', 'inventory_manager']}>
                <EquipmentPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/inventory"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'inventory_manager']}>
                <InventoryPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/quality-control"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin', 'lab_technician', 'pathologist']}>
                <QualityControlPage />
              </ProtectedRoute>
            }
          />

          {/* System */}
          <Route path="/notifications" element={<NotificationsPage />} />
          <Route
            path="/users"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin']}>
                <UserManagementPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/roles"
            element={
              <ProtectedRoute roles={['super_admin']}>
                <RolesPermissionsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/audit-logs"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin']}>
                <AuditLogsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/settings"
            element={
              <ProtectedRoute roles={['super_admin', 'lab_admin']}>
                <SettingsPage />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </AuthProvider>
  )
}
