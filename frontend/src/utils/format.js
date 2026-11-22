export const roleLabels = {
  public: 'Public User', osas: 'OSAS Administrator',
  department_head: 'Department Head', studio: 'ID Studio',
}

export const statusLabels = {
  submitted: 'Submitted', department_review: 'For Department Review', department_signed: 'Signed by Department Head',
  osas_form_requested: 'Waiting for OSAS Form', student_form: 'Student Filling OSAS Form',
  under_review: 'Under Review', needs_correction: 'Needs Correction',
  approved: 'Approved', for_studio_processing: 'For Studio Processing',
  ready_for_pickup: 'Ready for Pickup', completed: 'Completed', rejected: 'Rejected',
}

export function formatDate(value) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('en-PH', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value))
}

export function getErrorMessage(error) {
  const data = error?.response?.data
  if (!data) return 'Hindi maabot ang server. Tingnan kung tumatakbo ang backend.'
  if (typeof data.detail === 'string') return data.detail
  return Object.entries(data).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(' ') : value}`).join(' · ')
}
