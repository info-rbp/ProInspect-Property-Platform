// Single development environment; all application functionality is disabled until implemented.
export const applications = Object.freeze([
  {
    "id": "public-website",
    "name": "Public Website",
    "hostname": "test.proinspect.systems",
    "access": "public",
    "enabled": false
  },
  {
    "id": "admin-portal",
    "name": "Admin Portal",
    "hostname": "test-admin.proinspect.systems",
    "access": "staff",
    "enabled": false
  },
  {
    "id": "client-portal",
    "name": "Client Portal",
    "hostname": "test-clients.proinspect.systems",
    "access": "authenticated",
    "enabled": false
  },
  {
    "id": "tenant-portal",
    "name": "Tenant Portal",
    "hostname": "test-tenants.proinspect.systems",
    "access": "authenticated",
    "enabled": false
  },
  {
    "id": "contractor-portal",
    "name": "Contractor Portal",
    "hostname": "test-contractors.proinspect.systems",
    "access": "authenticated",
    "enabled": false
  },
  {
    "id": "leasing-platform",
    "name": "Leasing Platform",
    "hostname": "test-leasing.proinspect.systems",
    "access": "mixed",
    "enabled": false
  },
  {
    "id": "booking-portal",
    "name": "Booking Portal",
    "hostname": "test-bookings.proinspect.systems",
    "access": "mixed",
    "enabled": false
  },
  {
    "id": "client-onboarding",
    "name": "Client Onboarding",
    "hostname": "test-onboarding.proinspect.systems",
    "access": "mixed",
    "enabled": false
  }
].map(Object.freeze));

export const services = Object.freeze({
  "api": "test-api.proinspect.systems",
  "identity": "test-auth.proinspect.systems",
  "frappe": "test-frappe.proinspect.systems",
  "signatures": "test-sign.proinspect.systems"
});
export const developmentHosts = Object.freeze([...applications.map(a => a.hostname), ...Object.values(services)]);
